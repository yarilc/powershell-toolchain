import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


KIT_DIR = Path(__file__).resolve().parent.parent
BUILD_SH = KIT_DIR / "build.sh"
VERSION = (KIT_DIR / "VERSION").read_text(encoding="utf-8").strip()
WRAPPERS = "hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate"

PWSH_SHA256_X64 = "8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798"
PWSH_SHA256_ARM64 = "92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0"
PSSA_SHA256 = "14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60"
FAKE_IMAGE_ID = "sha256:" + ("a" * 64)


def configured_tmpdir():
    """POWERSHELL_TOOLCHAIN_TEST_TMPDIR, else HULL_TEST_TMPDIR, else None for the default directory."""
    for name in TMPDIR_VARIABLES:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return None


def make_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class TestBuildSh(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(dir=configured_tmpdir())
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
        self.assertIn(f"Register the toolchain with any sandbox wrapper ({WRAPPERS})", res.stdout)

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
        self.assertIn("PSScriptAnalyzer -RequiredVersion 1.25.0", recipe["check"][-1])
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


    def test_kit_in_home_without_tests_directory_is_refused(self) -> None:
        self.install_linux_stubs(arch="x86_64")
        home = self.root / "home"
        kit_copy = home / f"powershell-toolchain-v{VERSION}"
        kit_copy.mkdir(parents=True)
        for name in ("build.sh", "Containerfile", "VERSION"):
            shutil.copy2(KIT_DIR / name, kit_copy / name)
        env = self.base_env()
        env["HOME"] = str(home)
        env.pop("XDG_CONFIG_HOME", None)
        res = subprocess.run(
            ["bash", str(kit_copy / "build.sh")], env=env, capture_output=True, text=True, check=False
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn(
            f"the kit has no tests directory ({kit_copy / 'tests'}); move the kit into a subdirectory such as ~/kits/ "
            "and run the build again",
            res.stderr,
        )
        self.assertEqual(sorted(path.name for path in home.iterdir()), [kit_copy.name])
        self.assertFalse(self.log_file.exists() and "podman build" in self.log_file.read_text(encoding="utf-8"))


TMPDIR_VARIABLES = ("POWERSHELL_TOOLCHAIN_TEST_TMPDIR", "HULL_TEST_TMPDIR")


class TestTempDirectoryVariables(unittest.TestCase):
    def setUp(self) -> None:
        self.parent = tempfile.TemporaryDirectory()
        self.addCleanup(self.parent.cleanup)
        self.kit_dir = Path(self.parent.name) / "kit"
        self.hull_dir = Path(self.parent.name) / "hull"
        self.al2023_dir = Path(self.parent.name) / "al2023"
        for directory in (self.kit_dir, self.hull_dir, self.al2023_dir):
            directory.mkdir(mode=0o700)

    def case_root(self, **variables: str) -> Path:
        """The temporary directory that a TestBuildSh case creates with only these variables set."""
        env = {key: value for key, value in os.environ.items() if key not in TMPDIR_VARIABLES}
        env.update(variables)
        case = TestBuildSh("test_linux_aarch64_success")
        with mock.patch.dict(os.environ, env, clear=True):
            case.setUp()
        root = case.root
        case.tearDown()
        return root

    def test_kit_variable_comes_before_hull_test_tmpdir(self) -> None:
        root = self.case_root(
            POWERSHELL_TOOLCHAIN_TEST_TMPDIR=str(self.kit_dir), HULL_TEST_TMPDIR=str(self.hull_dir)
        )
        self.assertEqual(root.parent, self.kit_dir)

    def test_hull_test_tmpdir_is_the_fallback(self) -> None:
        for kit_value in (None, "", "  "):
            with self.subTest(kit_value=kit_value):
                variables = {"HULL_TEST_TMPDIR": str(self.hull_dir)}
                if kit_value is not None:
                    variables["POWERSHELL_TOOLCHAIN_TEST_TMPDIR"] = kit_value
                self.assertEqual(self.case_root(**variables).parent, self.hull_dir)

    def test_the_al2023_kit_variable_is_ignored(self) -> None:
        root = self.case_root(AL2023_TOOLCHAIN_TEST_TMPDIR=str(self.al2023_dir))
        self.assertNotEqual(root.parent, self.al2023_dir)


FAKE_SMOKE_PODMAN = """#!/usr/bin/env python3
import json
import os
import sys

args = sys.argv[1:]
if args[:2] == ["image", "inspect"]:
    print(os.environ["FAKE_LABELS"])
    sys.exit(0)
if args[:1] == ["run"]:
    with open(os.environ["FAKE_RUN_LOG"], "w", encoding="utf-8") as handle:
        json.dump(args, handle)
    sys.exit(0)
sys.exit(1)
"""


class TestSmokeScript(unittest.TestCase):
    """tests/smoke.sh checks the versions set at its top, in the labels and in the container."""

    PWSH = "9.9.9"
    PSSA = "8.8.8"

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(dir=configured_tmpdir())
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        kit = root / "kit"
        (kit / "tests").mkdir(parents=True)
        (kit / "VERSION").write_text(f"{VERSION}\n", encoding="utf-8")
        script = (KIT_DIR / "tests" / "smoke.sh").read_text(encoding="utf-8")
        for name, value in (("EXPECTED_PWSH_VERSION", self.PWSH), ("EXPECTED_PSSA_VERSION", self.PSSA)):
            script, count = re.subn(rf'(?m)^{name}="[^"]*"$', f'{name}="{value}"', script)
            self.assertEqual(count, 1, name)
        self.digest = re.search(r'(?m)^EXPECTED_BASE_DIGEST="([^"]*)"$', script).group(1)
        self.smoke = kit / "tests" / "smoke.sh"
        make_executable(self.smoke, script)
        self.bin_dir = root / "bin"
        self.bin_dir.mkdir()
        make_executable(self.bin_dir / "podman", FAKE_SMOKE_PODMAN)
        self.run_log = root / "run.json"

    def run_smoke(self) -> subprocess.CompletedProcess:
        labels = {
            "org.opencontainers.image.title": "powershell",
            "org.opencontainers.image.version": VERSION,
            "org.opencontainers.image.base.name": "mcr.microsoft.com/dotnet/runtime-deps:10.0-noble",
            "org.opencontainers.image.base.digest": self.digest,
            "io.github.yarilc.powershell-toolchain.powershell-version": self.PWSH,
            "io.github.yarilc.powershell-toolchain.pssa-version": self.PSSA,
        }
        env = os.environ.copy()
        env["PATH"] = f"{self.bin_dir}:{env.get('PATH', '/usr/bin:/bin')}"
        env["FAKE_LABELS"] = json.dumps(labels)
        env["FAKE_RUN_LOG"] = str(self.run_log)
        return subprocess.run(
            ["bash", str(self.smoke)], env=env, capture_output=True, text=True, timeout=60, check=False
        )

    def test_container_script_checks_the_versions_set_at_the_top(self) -> None:
        result = self.run_smoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        run_args = json.loads(self.run_log.read_text(encoding="utf-8"))
        for name, value in (("EXPECTED_PWSH_VERSION", self.PWSH), ("EXPECTED_PSSA_VERSION", self.PSSA)):
            with self.subTest(variable=name):
                self.assertIn(["--env", f"{name}={value}"], [run_args[i : i + 2] for i in range(len(run_args))])
                self.assertIn(f"$env:{name}", run_args[-1])
        for stale in ("7.6.11", "1.25.0"):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, run_args[-1])


class TestReadme(unittest.TestCase):
    def test_readme_names_the_hull_machine_and_no_mirror_smoke_tests(self) -> None:
        readme = (KIT_DIR / "README.md").read_text(encoding="utf-8")
        build_ps1_help = (KIT_DIR / "build.ps1").read_text(encoding="utf-8").split("#>", 1)[0]
        for command in (
            "podman machine stop hull",
            "podman machine set hull --import-native-ca",
            "podman machine start hull",
        ):
            with self.subTest(command=command):
                self.assertIn(command, readme)
        self.assertNotRegex(readme, r"podman machine (?:stop|start|set)(?! hull\b)")
        self.assertNotIn("Mirror smoke tests", readme)
        self.assertIn("podman machine set hull --import-native-ca", build_ps1_help)
        self.assertNotRegex(build_ps1_help, r"podman machine (?:stop|start|set)(?! hull\b)")

    def test_readme_installs_the_release_of_version(self) -> None:
        kit = "powershell-toolchain"
        text = (KIT_DIR / "README.md").read_text(encoding="utf-8")
        operator, heading, maintainers = text.partition("\n## Maintainers: working from a clone\n")
        self.assertTrue(heading, "missing maintainer section")
        for repo_only in ("git clone", "git pull", "tests/", "tests\\", "unittest", "this checkout"):
            with self.subTest(repo_only=repo_only):
                self.assertNotIn(repo_only, operator)
        self.assertIn(f"git clone https://github.com/yarilc/{kit}.git", maintainers)
        self.assertIn("./tests/smoke.sh", maintainers)
        download = f"https://github.com/yarilc/{kit}/releases/download/v{VERSION}/"
        attestation = f"--signer-workflow yarilc/{kit}/.github/workflows/release.yml"
        sections = {
            "### Linux and WSL2": (f"{download}{kit}-v{VERSION}.tar.gz", "| sha256sum -c -", f"cd ~/kits/{kit}-v{VERSION}"),
            "### macOS (Apple Silicon)": (f"{download}{kit}-v{VERSION}.tar.gz", "| shasum -a 256 -c -",
                                          f"cd ~/kits/{kit}-v{VERSION}"),
            "### Windows (PowerShell 5.1 and PowerShell 7)": (
                f"{download}{kit}-v{VERSION}.zip", "Get-FileHash", "Unblock-File",
                f"Set-Location -LiteralPath C:\\Kits\\{kit}-v{VERSION}"),
        }
        starts = {title: operator.index(title) for title in sections}
        for title, start in starts.items():
            end = min([operator.index("\n## ", start)] + [other for other in starts.values() if other > start])
            section = operator[start:end]
            for expected in ("#### Install from a release", f"{download}SHA256SUMS", "gh attestation verify",
                             attestation, *sections[title]):
                with self.subTest(section=title, expected=expected):
                    self.assertIn(expected, section)
        for expected in (f"cd /home/me/kits/{kit}-v{VERSION} && hull-core --hull-toolchain add",
                         f"Set-Location -LiteralPath 'C:\\Kits\\{kit}-v{VERSION}'",
                         "does not prove where the archive came from", "## Upgrading and rolling back",
                         "hull-core --hull-toolchain verify powershell"):
            with self.subTest(expected=expected):
                self.assertIn(expected, operator)


if __name__ == "__main__":
    unittest.main()
