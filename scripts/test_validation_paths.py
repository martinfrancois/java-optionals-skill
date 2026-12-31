"""Run the public validators from outside the checkout."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from validate_skill import parse_frontmatter

ROOT = Path(__file__).resolve().parents[1]


class ValidationTests(unittest.TestCase):
    def test_frontmatter_quotes(self):
        for value in ['Handles "Optional"', '"Handles Optional"', "'Handles Optional'"]:
            mapping = parse_frontmatter(f"---\ndescription: {value}\n---\n")
            expected = value if value.startswith("Handles") else "Handles Optional"
            self.assertEqual(mapping["description"], expected)

    def test_outside_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            for script, args in [
                ("validate_skill.py", [ROOT / "skills/java-optionals"]),
                ("validate_openai_agent_yaml.py", []),
            ]:
                with self.subTest(script=script):
                    subprocess.run([sys.executable, ROOT / "scripts" / script, *args],
                                   cwd=directory, check=True)


if __name__ == "__main__":
    unittest.main()
