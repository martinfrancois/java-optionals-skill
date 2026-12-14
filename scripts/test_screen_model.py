import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_screen_model as model


HOSTED = "deepseek-v4.1-flash-1017"
LOCAL = "deepseek-v4.1-flash-1214"
AGENTS = f"--agent claude --model {HOSTED} (default)\n"
PRICING = f"Use <code>deepseek-flash</code> as the model name. It is now served by {LOCAL}, and the calling method remains unchanged."
UPDATES = """
<h2>Date: 2026-12-14<a>link</a></h2>
<h3>DeepSeek-V4.1-Flash-1214 Update<a>link</a></h3>
<h2>Date: 2026-10-17<a>link</a></h2>
<h3>DeepSeek-V4.1-Flash-1017 Update<a>link</a></h3>
"""


class ScreenModelTest(unittest.TestCase):
    def check(self, allow=False, agents=AGENTS, pricing=PRICING, updates=UPDATES):
        pages = {"/quick_start/pricing/": pricing, "/updates/": updates}
        with patch.object(model, "default_solver", return_value=agents), patch.object(
            model, "fetch", side_effect=pages.__getitem__
        ):
            return model.check(allow)

    def test_matching_alias(self):
        self.assertEqual(self.check(agents=AGENTS.replace(HOSTED, LOCAL))["status"], "matched")

    def test_newer_needs_approval(self):
        with self.assertRaisesRegex(ValueError, "LOCAL_SCREEN_ALLOW_NEWER"):
            self.check()
        self.assertEqual(self.check(True), {"tessl": HOSTED, "deepseek": LOCAL, "status": "approximate"})

    def test_year_rollover(self):
        dates = UPDATES.replace("2026-12-14", "2027-01-05").replace("1214", "0105")
        self.assertEqual(self.check(True, pricing=PRICING.replace("1214", "0105"), updates=dates)["status"],
                         "approximate")

    def test_reject_older_unknown_or_unrelated_revisions_even_with_approval(self):
        for kwargs in [
            {"agents": AGENTS.replace(HOSTED, LOCAL), "pricing": PRICING.replace(LOCAL, HOSTED)},
            {"agents": AGENTS.replace("-1017", "")},
            {"agents": AGENTS.replace("claude", "other")},
            {"agents": AGENTS.replace("v4.1", "v4.2")},
            {"agents": AGENTS * 2},
            {"pricing": PRICING.replace(LOCAL, f"{HOSTED} and {LOCAL}")},
            {"pricing": PRICING.replace(LOCAL, f"{HOSTED}, {LOCAL}")},
            {"pricing": ""},
            {"updates": ""},
        ]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.check(True, **kwargs)

    def test_alias_changes_during_a_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root / "scripts"
            scripts.mkdir()
            script = scripts / "local_screen.sh"
            script.write_bytes(Path("scripts/local_screen.sh").read_bytes())
            (scripts / "check_screen_model.py").write_text(
                "from pathlib import Path\n"
                "if Path('called').exists(): raise SystemExit('revision changed')\n"
                "print('{\"status\":\"matched\"}')\n"
            )
            (scripts / "local_screen_judge.py").write_text(
                "import sys\nfrom pathlib import Path\n"
                "if sys.argv[1] == '--judge-model': print('test-model')\n"
                "else: assert sys.argv[3] == 'test-model'; Path('called').touch()\n"
            )
            (root / "task.md").write_text("offline test")
            stub = root / "claude"
            stub.write_text("#!/bin/sh\necho '{}'\n")
            stub.chmod(0o700)
            out = root / "results"
            result = subprocess.run(
                ["bash", str(script), "-p", "1", "-n", "2", "."], cwd=root,
                env={"PATH": f"{root}:{os.environ['PATH']}", "HOME": tmp, "LOCAL_SCREEN_OUT": str(out),
                     "DEEPSEEK_API_KEY_FILE": str(root / "task.md")}, capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("revision changed", result.stderr)
            self.assertEqual(len(list(out.rglob("solver-model.json"))), 1)
            self.assertFalse(list(out.rglob("run-2")))

    def test_offline_summary_separates_models_and_legacy_results(self):
        with tempfile.TemporaryDirectory() as out:
            for i, pair in enumerate([self.check(True), self.check(pricing=PRICING.replace(LOCAL, HOSTED)), None]):
                path = Path(out, "baseline", "case", f"run-{i}")
                path.mkdir(parents=True)
                data = {"assessmentResults": [{"name": "case", "score": i, "max_score": 2, "reasoning": "Example."}]}
                if pair:
                    data["solverModel"] = pair
                (path / "assessment.json").write_text(json.dumps(data))
            summary = subprocess.check_output(
                ["bash", "scripts/local_screen.sh", "--summary"],
                env={**os.environ, "LOCAL_SCREEN_OUT": out}, text=True,
            )
            self.assertEqual(summary.count("runs=1"), 3)
            for label in ("approximate", "matched", "unverified"):
                self.assertIn("local " + label, summary)


if __name__ == "__main__":
    unittest.main()
