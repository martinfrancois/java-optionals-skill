"""Tests for scripts/run_eval_suite.sh using a temporary git repo and stub tessl."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "run_eval_suite.sh"
BASH = "/bin/bash" if Path("/bin/bash").is_file() else (shutil.which("bash") or "bash")
REAL_MV = shutil.which("mv") or "/bin/mv"


def _write_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    path.chmod(0o755)


def _create_scenario(base: Path, name: str, marker: str) -> Path:
    scenario_dir = base / name
    scenario_dir.mkdir(parents=True, exist_ok=True)
    (scenario_dir / "task.md").write_text(f"{marker}\n", encoding="utf-8")
    return scenario_dir


class RunEvalSuiteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name)

        self.repo = self.root / "repo"
        self.repo.mkdir()
        subprocess.run(
            ["git", "init", "-q"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )
        self.lock_dir = self.repo / ".git" / "run_eval_suite.lock"

        self.evals = self.repo / "evals"
        self.reference = self.repo / "evals-reference"
        self.regression = self.repo / "evals-regression"

        _create_scenario(self.evals, "01-main-a", "main-a")
        _create_scenario(self.evals, "02-main-b", "main-b")
        _create_scenario(self.reference, "01-ref-a", "ref-a")
        _create_scenario(self.reference, "02-ref-b", "ref-b")
        _create_scenario(self.regression, "01-reg-a", "reg-a")
        _create_scenario(self.regression, "02-reg-b", "reg-b")

        self.outside = _create_scenario(self.root, "outside-scenario", "outside")

        self.stub_bin = self.root / "stub-bin"
        self.stub_bin.mkdir()
        self.log_file = self.root / "tessl-log.jsonl"

        stub_tessl = f"""#!{sys.executable}
import json
import os
from pathlib import Path
import sys

args = sys.argv[1:]
mode = os.environ.get("STUB_TESSL_MODE", "variant")

if args == ["eval", "run", "--help"]:
    if mode == "variant":
        print("Usage: tessl eval run [options]")
        print("  --variant <name>       Select evaluation variant")
        print("  --variant-json <json>  Select evaluation variant JSON")
    elif mode == "skip-baseline":
        print("Usage: tessl eval run [options]")
        print("  --skip-baseline        Skip baseline variant")
        print("  --variant-json <json>  Select evaluation variant JSON")
    else:
        print(f"unknown mode: {{mode}}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)

if args[:2] == ["eval", "run"]:
    staged = sorted(
        entry.name for entry in (Path.cwd() / "evals").iterdir() if entry.is_dir()
    )
    record = {{"args": args[2:], "staged": staged}}
    log_path = Path(os.environ["STUB_TESSL_LOG"])
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\\n")
    if os.environ.get("STUB_TESSL_FAIL") == "1":
        sys.exit(42)
    sys.exit(0)

print(f"unexpected tessl invocation: {{args}}", file=sys.stderr)
sys.exit(99)
"""
        _write_executable(self.stub_bin / "tessl", stub_tessl)
        self.original_evals = self.snapshot_evals()

    def snapshot_evals(self) -> dict[str, bytes]:
        result: dict[str, bytes] = {}
        for path in sorted(self.evals.rglob("*")):
            rel = str(path.relative_to(self.evals))
            if path.is_symlink():
                result[rel] = os.readlink(path).encode("utf-8")
            elif path.is_file():
                result[rel] = path.read_bytes()
        return result

    def run_script(
        self,
        *args: str,
        mode: str = "variant",
        fail: bool = False,
        path_prefix: Path | None = None,
    ) -> tuple[subprocess.CompletedProcess[str], list[dict[str, object]]]:
        if self.log_file.exists():
            self.log_file.unlink()
        env = os.environ.copy()
        path_parts = [str(self.stub_bin), env.get("PATH", "")]
        if path_prefix is not None:
            path_parts.insert(0, str(path_prefix))
        env["PATH"] = os.pathsep.join(part for part in path_parts if part)
        env["STUB_TESSL_MODE"] = mode
        env["STUB_TESSL_LOG"] = str(self.log_file)
        env["STUB_TESSL_FAIL"] = "1" if fail else "0"

        proc = subprocess.run(
            [BASH, str(SCRIPT), *args],
            cwd=self.repo,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        records: list[dict[str, object]] = []
        if self.log_file.exists():
            for line in self.log_file.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    records.append(json.loads(line))
        return proc, records

    def test_help_mentions_variant_json(self) -> None:
        proc, records = self.run_script("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--variant-json", proc.stdout)
        self.assertEqual(records, [])

    def test_rejects_disallowed_flags_before_and_after_double_dash(self) -> None:
        flags = [
            "--variant",
            "--variant=with-context",
            "--variant-json",
            "--variant-json={}",
            "--skip-baseline",
            "--skip-baseline=true",
        ]
        for flag in flags:
            for position, argv in [
                ("before", ("main", flag)),
                ("after", ("main", "--", flag)),
            ]:
                with self.subTest(flag=flag, position=position):
                    proc, records = self.run_script(*argv)
                    self.assertEqual(proc.returncode, 2, proc.stderr)
                    self.assertIn("--variant-json", proc.stderr)
                    self.assertEqual(records, [])
                    self.assertEqual(self.snapshot_evals(), self.original_evals)
                    self.assertFalse(self.lock_dir.exists())

    def test_rejects_out_of_suite_paths(self) -> None:
        nested = self.evals / "01-main-a" / "nested"
        nested.mkdir()
        self.addCleanup(shutil.rmtree, nested, ignore_errors=True)

        symlink_outside = self.evals / "symlink-outside"
        symlink_outside.symlink_to(self.outside)
        self.addCleanup(lambda: symlink_outside.unlink(missing_ok=True))

        symlink_cross = self.evals / "symlink-cross"
        symlink_cross.symlink_to("../evals-reference/01-ref-a")
        self.addCleanup(lambda: symlink_cross.unlink(missing_ok=True))

        expected_evals = self.snapshot_evals()
        cases = [
            ("cross-suite main", ("main", "evals-reference/01-ref-a")),
            ("cross-suite reference", ("reference", "evals/01-main-a")),
            ("parent traversal main", ("main", "../evals-reference/01-ref-a")),
            ("parent traversal regression", ("regression", "../evals/01-main-a")),
            ("external directory", ("main", str(self.outside))),
            ("symlink outside", ("main", "symlink-outside")),
            ("symlink cross-suite", ("main", "symlink-cross")),
            ("nested child directory", ("main", "01-main-a/nested")),
        ]
        for label, argv in cases:
            with self.subTest(label=label):
                proc, records = self.run_script(*argv)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertEqual(records, [])
                self.assertEqual(self.snapshot_evals(), expected_evals)
                self.assertFalse(self.lock_dir.exists())

    def test_unknown_and_made_up_parent_paths_exit_1(self) -> None:
        cases = [
            ("unknown bare name", ("main", "does-not-exist")),
            ("unknown reference", ("reference", "does-not-exist")),
            ("fake parent main", ("main", "fake-parent/01-main-a")),
            ("fake parent reference", ("reference", "fake-parent/01-ref-a")),
        ]
        for label, argv in cases:
            with self.subTest(label=label):
                proc, records = self.run_script(*argv)
                self.assertEqual(proc.returncode, 1, proc.stderr)
                self.assertEqual(records, [])
                self.assertEqual(self.snapshot_evals(), self.original_evals)
                self.assertFalse(self.lock_dir.exists())

    def test_bare_name_and_valid_path_stage_only_requested_scenario(self) -> None:
        cases = [
            ("main bare", ("main", "01-main-a"), ["01-main-a"]),
            ("main relative path", ("main", "evals/02-main-b"), ["02-main-b"]),
            ("main trailing slash", ("main", "evals/01-main-a/"), ["01-main-a"]),
            ("main absolute path", ("main", str(self.evals / "01-main-a")), ["01-main-a"]),
            ("reference bare", ("reference", "01-ref-a"), ["01-ref-a"]),
            ("reference path", ("reference", "evals-reference/02-ref-b"), ["02-ref-b"]),
            ("regression bare", ("regression", "01-reg-a"), ["01-reg-a"]),
            ("regression path", ("regression", "evals-regression/02-reg-b"), ["02-reg-b"]),
        ]
        for label, argv, expected_staged in cases:
            with self.subTest(label=label):
                proc, records = self.run_script(*argv)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(len(records), 1)
                self.assertEqual(records[0]["staged"], expected_staged)
                self.assertEqual(self.snapshot_evals(), self.original_evals)
                self.assertFalse(self.lock_dir.exists())

    def test_all_scenarios_each_suite_variant_args(self) -> None:
        expected_variants = {
            "variant": {
                "main": ["--variant", "without-context", "--variant", "with-context"],
                "reference": ["--variant", "without-context", "--variant", "with-context"],
                "regression": ["--variant", "with-context"],
            },
            "skip-baseline": {
                "main": [],
                "reference": [],
                "regression": ["--skip-baseline"],
            },
        }
        expected_staged = {
            "main": ["01-main-a", "02-main-b"],
            "reference": ["01-ref-a", "02-ref-b"],
            "regression": ["01-reg-a", "02-reg-b"],
        }
        for mode, suites in expected_variants.items():
            for suite, variant_args in suites.items():
                with self.subTest(mode=mode, suite=suite):
                    proc, records = self.run_script(suite, mode=mode)
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    self.assertEqual(len(records), 1)
                    self.assertEqual(
                        records[0]["args"],
                        [*variant_args, "--skill", "java-optionals", "--force", "."],
                    )
                    self.assertEqual(records[0]["staged"], expected_staged[suite])
                    self.assertEqual(self.snapshot_evals(), self.original_evals)
                    self.assertFalse(self.lock_dir.exists())

    def test_existing_lock_refuses_run_and_preserves_lock(self) -> None:
        self.lock_dir.mkdir()
        self.addCleanup(lambda: self.lock_dir.rmdir() if self.lock_dir.exists() else None)
        for argv in [
            ("main",),
            ("main", "01-main-a"),
            ("reference",),
            ("regression", "01-reg-a"),
        ]:
            with self.subTest(argv=argv):
                proc, records = self.run_script(*argv)
                self.assertEqual(proc.returncode, 1, proc.stderr)
                self.assertEqual(records, [])
                self.assertTrue(self.lock_dir.exists())
                self.assertEqual(self.snapshot_evals(), self.original_evals)

    def test_tessl_failure_restores_evals_and_removes_lock(self) -> None:
        for argv in [
            ("main",),
            ("main", "01-main-a"),
            ("reference", "01-ref-a"),
            ("regression",),
        ]:
            with self.subTest(argv=argv):
                proc, records = self.run_script(*argv, fail=True)
                self.assertEqual(proc.returncode, 42, proc.stderr)
                self.assertEqual(len(records), 1)
                self.assertEqual(self.snapshot_evals(), self.original_evals)
                self.assertFalse(self.lock_dir.exists())

    def test_restore_failure_exits_nonzero_keeps_backup_and_prints_path(self) -> None:
        mv_stub_bin = self.root / "mv-stub-bin"
        mv_stub_bin.mkdir()
        _write_executable(
            mv_stub_bin / "mv",
            f"""#!/bin/sh
case "$1" in
  *evals-original*)
    exit 1
    ;;
esac
exec "{REAL_MV}" "$@"
""",
        )

        proc, records = self.run_script("reference", "01-ref-a", path_prefix=mv_stub_bin)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(len(records), 1)
        self.assertFalse(self.lock_dir.exists())
        match = re.search(
            r"Could not restore evals/\. The original is still in (\S+)",
            proc.stderr,
        )
        self.assertIsNotNone(match, f"unexpected stderr: {proc.stderr!r}")
        backup_path = Path(match.group(1))
        self.addCleanup(shutil.rmtree, backup_path.parent, ignore_errors=True)
        self.assertTrue(backup_path.is_dir(), f"backup missing: {backup_path}")
        self.assertEqual(
            (backup_path / "01-main-a" / "task.md").read_text(encoding="utf-8"),
            "main-a\n",
        )
        self.assertEqual(
            (backup_path / "02-main-b" / "task.md").read_text(encoding="utf-8"),
            "main-b\n",
        )


if __name__ == "__main__":
    unittest.main()
