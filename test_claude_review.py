import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("claude-review")


class ReviewerTests(unittest.TestCase):
    def run_review(self, content: str) -> str:
        with tempfile.NamedTemporaryFile("w", suffix=".diff", delete=False) as handle:
            handle.write(content)
            path = handle.name
        try:
            result = subprocess.run([str(SCRIPT), "--diff-file", path], text=True, capture_output=True, check=True)
            return result.stdout
        finally:
            Path(path).unlink()

    def test_structured_output_and_security_risk(self):
        output = self.run_review("+const token = 'value';\n+eval(input);\n")
        self.assertIn("## Summary", output)
        self.assertIn("## Identified risks", output)
        self.assertIn("security-sensitive", output)
        self.assertIn("Dynamic code execution", output)
        self.assertIn("Confidence score", output)

    def test_clean_diff_gets_suggestion(self):
        output = self.run_review("+return value;\n")
        self.assertIn("## Improvement suggestions", output)
        self.assertIn("focused tests", output)


if __name__ == "__main__":
    unittest.main()
