"""Regression checks for the optional trial runner, without an agent or network."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DRILL = Path(__file__).resolve().with_name("drill.py")


class TrialIsolation(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.trial = self.root / "trial"

    def invoke(self, action, **env):
        return subprocess.run(
            [sys.executable, DRILL, action, self.trial],
            cwd=self.root,
            env={**os.environ, **env},
            capture_output=True,
            text=True,
            check=False,
        )

    def test_prepare_ignores_caller_git_paths(self):
        caller = self.root / "caller"
        caller.mkdir()
        index = caller / "index"
        index.write_bytes(b"must stay untouched")
        result = self.invoke(
            "prepare",
            GIT_DIR=str(caller / ".git"),
            GIT_INDEX_FILE=str(index),
            GIT_WORK_TREE=str(caller),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(caller.iterdir()), [index])
        self.assertEqual(index.read_bytes(), b"must stay untouched")
        self.assertTrue((self.trial / "code/.git/index").is_file())

    def test_prepare_refuses_an_existing_directory(self):
        self.trial.mkdir()
        result = self.invoke("prepare")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(self.trial.iterdir()), [])

    def test_prepare_is_independent_of_personal_git_defaults(self):
        config = self.root / "global.gitconfig"
        config.write_text(
            "[commit]\n    gpgSign = true\n[gpg]\n    program = missing-fixture-signer\n",
            encoding="utf-8",
        )
        xdg = self.root / "config"
        (xdg / "git").mkdir(parents=True)
        (xdg / "git/ignore").write_text("*.txt\n", encoding="utf-8")
        result = self.invoke("prepare", GIT_CONFIG_GLOBAL=str(config), XDG_CONFIG_HOME=str(xdg))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.trial / "before.json").is_file())

    def test_check_rejects_linked_notes_before_running_tests(self):
        result = self.invoke("prepare")
        self.assertEqual(result.returncode, 0, result.stderr)
        link = self.trial / "code/.safestop/labels/0002.md"
        try:
            link.symlink_to(self.root / "outside.md")
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"Cannot create test symlink: {exc}")
        result = self.invoke("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symbolic links", result.stderr)


if __name__ == "__main__":
    unittest.main()
