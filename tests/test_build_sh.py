import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest


KIT_DIR = Path(__file__).resolve().parent.parent
BUILD_SH = KIT_DIR / "build.sh"
VERSION = (KIT_DIR / "VERSION").read_text(encoding="utf-8").strip()

PWSH_SHA256_X64 = "8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798"
PWSH_SHA256_ARM64 = "92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0"
PSSA_SHA256 = "e86c97d44bb1bc8a1de35e753b85ea1d938f6f9f881639a181507e079bca4556"
FAKE_IMAGE_ID = "sha256:" + ("a" * 64)


def make_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class TestBuildSh(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.recipe_dir = self.root / "recipes"
        self.log_file = self.root / "calls.log"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def base_env(self) -> dict[str, str]:
        env = os.environ.copy()
        for key in ("CONTAINER_HOST", "CONTAINER_CONNECTION", "DOCKER_HOST", "HULL_CORE_MACOS_MACHINE"):
            env.pop(key, None)
        env["PATH"] = f"{self.bin_dir}:{env.get('PATH', '/usr/bin:/bin')}"
        env["CALLS_LOG"] = str(self.log_file)
        return env

    def install_linux_stubs(
        self,
        *,
        arch: str = "x86_64",
        rootless: str = "true",
        selinux: str = "false",
        stub_sha256sum: bool = True,
    ) -> None:
        make_executable(
            self.bin_dir / "uname",
            f"""#!/bin/sh
case "$1" in
  -s) echo Linux ;;
  -m) echo {arch} ;;
  *) /usr/bin/uname "$@" ;;
esac
""",
        )
        make_executable(
            self.bin_dir / "curl",
            """#!/bin/sh
printf 'curl %s\\n' "$*" >> "$CALLS_LOG"
out=""
while [ "$#" -gt 0 ]; do
  if [ "$1" = "--output" ]; then
    out="$2"
    shift 2
  else
    shift
  fi
done
printf 'dummy-archive' > "$out"
""",
        )
        if stub_sha256sum:
            make_executable(
                self.bin_dir / "sha256sum",
                """#!/bin/sh
cat >> "$CALLS_LOG"
exit 0
""",
            )
        make_executable(
            self.bin_dir / "podman",
            f"""#!/bin/sh
printf 'podman %s\\n' "$*" >> "$CALLS_LOG"
if [ "$1" = "info" ]; then
  case "$*" in
    *Rootless*) echo "{rootless}"; exit 0 ;;
    *SELinuxEnabled*) echo "{selinux}"; exit 0 ;;
  esac
fi
if [ "$1" = "build" ]; then
  exit 0
fi
if [ "$1" = "image" ] && [ "$2" = "inspect" ]; then
  echo "{FAKE_IMAGE_ID}"
  exit 0
fi
exit 0
""",
        )

    def run_build(self, args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(BUILD_SH), *args],
            env=env or self.base_env(),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_linux_x86_64_success_and_recipe_schema(self) -> None:
        self.install_linux_stubs(arch="x86_64")
        ca_file = self.root / "corp-ca.pem"
        ca_file.write_text("DUMMY CA\n", encoding="utf-8")

        res = self.run_build(["--recipe-dir", str(self.recipe_dir), "--ca-bundle", str(ca_file)])
        self.assertEqual(res.returncode, 0, msg=res.stderr)

        recipe_path = self.recipe_dir / f"powershell-{VERSION}.json"
        self.assertTrue(recipe_path.is_file())
        recipe = json.loads(recipe_path.read_text(encoding="utf-8"))

        self.assertEqual(recipe["schema"], 2)
        self.assertEqual(recipe["name"], "powershell")
        self.assertEqual(recipe["version"], VERSION)
        self.assertIs(recipe["default"], False)
        self.assertEqual(
            recipe["images"],
            [{"local": FAKE_IMAGE_ID, "name": f"localhost/powershell:{VERSION}"}],
        )
        self.assertIn("--network=none", recipe["check"])
        self.assertIn("--pull=never", recipe["check"])
        self.assertIn("PSScriptAnalyzer -RequiredVersion 1.24.0", recipe["check"][-1])
        self.assertLessEqual(len(recipe["notes"]), 10)
        for note in recipe["notes"]:
            self.assertLessEqual(len(note), 300)

        calls = self.log_file.read_text(encoding="utf-8")
        self.assertIn("powershell-7.6.11-linux-x64.tar.gz", calls)
        self.assertIn(f"--cacert {ca_file}", calls)
        self.assertIn(PWSH_SHA256_X64, calls)
        self.assertIn(PSSA_SHA256, calls)
        self.assertIn("podman build --network=none", calls)
        self.assertIn("hull-core --hull-toolchain add", res.stdout)

    def test_linux_aarch64_success(self) -> None:
        self.install_linux_stubs(arch="aarch64")
        res = self.run_build(["--recipe-dir", str(self.recipe_dir)])
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        calls = self.log_file.read_text(encoding="utf-8")
        self.assertIn("powershell-7.6.11-linux-arm64.tar.gz", calls)
        self.assertIn(PWSH_SHA256_ARM64, calls)

    def test_unsupported_arch_refused(self) -> None:
        self.install_linux_stubs(arch="riscv64")
        res = self.run_build(["--recipe-dir", str(self.recipe_dir)])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unsupported architecture", res.stderr)

    def test_sha256_mismatch_rejected(self) -> None:
        self.install_linux_stubs(arch="x86_64", stub_sha256sum=False)
        res = self.run_build(["--recipe-dir", str(self.recipe_dir)])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SHA-256 mismatch", res.stderr)
        self.assertFalse((self.recipe_dir / f"powershell-{VERSION}.json").exists())

    def test_rootful_engine_refused(self) -> None:
        self.install_linux_stubs(rootless="false")
        res = self.run_build(["--recipe-dir", str(self.recipe_dir)])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("rootful", res.stderr)

    def test_remote_engine_refused(self) -> None:
        self.install_linux_stubs()
        env = self.base_env()
        env["CONTAINER_CONNECTION"] = "remote-box"
        res = self.run_build(["--recipe-dir", str(self.recipe_dir)], env=env)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("CONTAINER_CONNECTION", res.stderr)

        env2 = self.base_env()
        env2["CONTAINER_HOST"] = "ssh://user@host/run/podman.sock"
        res2 = self.run_build(["--recipe-dir", str(self.recipe_dir)], env=env2)
        self.assertNotEqual(res2.returncode, 0)
        self.assertIn("CONTAINER_HOST", res2.stderr)

    def test_unverifiable_selinux_refused(self) -> None:
        self.install_linux_stubs(selinux="unknown")
        res = self.run_build(["--recipe-dir", str(self.recipe_dir)])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SELinux", res.stderr)

    def test_machine_flag_refused_on_linux(self) -> None:
        self.install_linux_stubs()
        res = self.run_build(["--machine", "hull", "--recipe-dir", str(self.recipe_dir)])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("--machine is only supported on macOS", res.stderr)

    def test_recipe_inside_kit_refused(self) -> None:
        self.install_linux_stubs()
        res = self.run_build(["--recipe-dir", str(KIT_DIR / "nested")])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("inside the kit", res.stderr)

    def test_recipe_symlink_refused(self) -> None:
        self.install_linux_stubs()
        target = self.root / "real-recipes"
        target.mkdir()
        link = self.root / "link-recipes"
        link.symlink_to(target)
        res = self.run_build(["--recipe-dir", str(link)])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("symlink", res.stderr)

    def test_macos_lease_delegation_and_recipe_verification(self) -> None:
        # Copy kit to a temp dir so we can stub tools/machine_lease.py cleanly.
        kit_copy = self.root / "kit"
        shutil.copytree(KIT_DIR, kit_copy, ignore=shutil.ignore_patterns(".git", ".agents", ".claude", "openspec"))

        make_executable(
            self.bin_dir / "uname",
            """#!/bin/sh
case "$1" in
  -s) echo Darwin ;;
  -m) echo arm64 ;;
  *) /usr/bin/uname "$@" ;;
esac
""",
        )
        make_executable(
            self.bin_dir / "podman",
            """#!/bin/sh
exit 0
""",
        )
        recipe_path = self.recipe_dir / f"powershell-{VERSION}.json"
        self.recipe_dir.mkdir(parents=True, exist_ok=True)
        (kit_copy / "tools" / "machine_lease.py").write_text(
            f"""import json, pathlib, sys
recipe = pathlib.Path({str(recipe_path)!r})
recipe.write_text(json.dumps({{
    "schema": 2,
    "name": "powershell",
    "version": {VERSION!r},
    "default": False,
    "images": [{{"local": {FAKE_IMAGE_ID!r}, "name": "localhost/powershell:{VERSION}"}}],
    "check": ["podman", "run", "--rm", "--network=none", "--pull=never", "localhost/powershell:{VERSION}", "pwsh", "-Command", "1"],
    "notes": ["ok"],
}}), encoding="utf-8")
""",
            encoding="utf-8",
            newline="\n",
        )

        res = subprocess.run(
            ["bash", str(kit_copy / "build.sh"), "--recipe-dir", str(self.recipe_dir)],
            env=self.base_env(),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("Built localhost/powershell:", res.stdout)
        self.assertIn("hull-core --hull-toolchain add", res.stdout)


if __name__ == "__main__":
    unittest.main()
