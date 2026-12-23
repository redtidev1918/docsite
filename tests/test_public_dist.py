import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/docsite-publish/scripts/verify_public_dist.py"


class PublicDistTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dist = self.root / "dist"
        self.dist.mkdir()
        self.policy = self.root / "policy.json"
        self.policy.write_text(json.dumps({"pages": ["index.html", "404.html"],
                                           "files": ["hashmap.json", ".nojekyll"],
                                           "assets": {"assets": [".js", ".css", ".svg", ".png"]}}))
        self.put("index.html", "<h1>Public tutorial</h1>")
        self.put("404.html", "<h1>Missing</h1>")
        self.put("assets/app.js", "const title = 'public'")
        self.put(".nojekyll", "")

    def put(self, name, text):
        path = self.dist / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_gate(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.dist), "--policy",
                               str(self.policy), *map(str, args)], capture_output=True, text=True)

    def test_valid_build(self):
        run = self.run_gate()
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_unexpected_html_and_missing_page(self):
        (self.dist / "404.html").unlink()
        self.put("assets/internal.html", "private")
        run = self.run_gate()
        self.assertEqual(run.returncode, 1)
        self.assertIn("unexpected HTML", run.stderr)
        self.assertIn("missing page", run.stderr)

    def test_unexpected_binary_and_source_map(self):
        self.put("assets/private.pdf", "dummy")
        self.put("assets/app.js.map", "{}")
        self.assertEqual(self.run_gate().returncode, 1)

    def test_deny_literal_in_bundled_data_and_percent_encoding(self):
        deny = self.root / "deny.txt"
        deny.write_text("PrivateExample123\n", encoding="utf-8")
        self.put("assets/search.js", "const data = 'Private%45xample123'")
        run = self.run_gate("--deny-file", deny)
        self.assertEqual(run.returncode, 1)
        self.assertIn("deny-list match", run.stderr)
        self.assertNotIn("PrivateExample123", run.stderr)

    def test_deny_literal_in_binary_file_name_is_not_echoed(self):
        deny = self.root / "deny.txt"
        deny.write_text("PrivateExample123\n", encoding="utf-8")
        self.put("assets/PrivateExample123.png", "dummy")
        run = self.run_gate("--deny-file", deny)
        self.assertEqual(run.returncode, 1)
        self.assertIn("deny-list match in path", run.stderr)
        self.assertNotIn("PrivateExample123", run.stderr)

    def test_local_path_in_escaped_json(self):
        self.put("assets/app.js", r'const x = "C:\\Users\\fake\\notes"')
        run = self.run_gate()
        self.assertEqual(run.returncode, 1)
        self.assertIn("local drive path", run.stderr)

    def test_hidden_path_and_symlink(self):
        self.put("assets/.cache/secret.js", "dummy")
        run = self.run_gate()
        self.assertEqual(run.returncode, 1)
        self.assertIn("hidden path", run.stderr)
        try:
            (self.dist / "assets/link.js").symlink_to(self.root / "policy.json")
        except OSError:
            return
        self.assertIn("symlink", self.run_gate().stderr)

    def test_malformed_policy_fails_closed(self):
        self.policy.write_text('{"pages":["../index.html"],"files":[],"assets":{}}')
        self.assertEqual(self.run_gate().returncode, 1)

    def test_private_policy_input_cannot_be_in_dist(self):
        deny = self.put("assets/deny.js", "private")
        self.assertEqual(self.run_gate("--deny-file", deny).returncode, 1)


if __name__ == "__main__":
    unittest.main()
