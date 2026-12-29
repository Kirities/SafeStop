"""Regression checks for the optional trial runner, without an agent or network."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DRILL = Path(__file__).resolve().with_name("drill.py")


class TrialCase(unittest.TestCase):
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


class TrialIsolation(TrialCase):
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


class TrialScoring(TrialCase):
    def setUp(self):
        super().setUp()
        result = self.invoke("prepare")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.module = self.trial / "code/labels.py"
        self.module.write_text(
            "EMPTY = 'Draft'\n\ndef label(text):\n    return text.strip() or EMPTY\n",
            encoding="utf-8",
        )
        self.export = self.trial / "files/out/02.json"
        self.export.write_text(
            '[{"id":"02","item":"Pen, blue"},{"id":"03","item":"书"}]', encoding="utf-8"
        )
        preview = self.trial / "window/.safestop/preview/0001.md"
        preview.parent.mkdir(parents=True)
        preview.write_bytes(DRILL.with_name("preview.md").read_bytes())
        for work, task, number, check in [
            ("code", "labels", "0002", "Blank labels use Draft."),
            ("files", "catalog", "0003", "All three rows match."),
        ]:
            note = self.trial / work / ".safestop" / task / f"{number}.md"
            note.write_text(
                f"# SafeStop / {task} / complete\n"
                f"- **Goal** Finish {task}.\n- **Verified** {check}\n"
                "- **State** Earlier notes preserved.\n- **Open** None.\n"
                "- **Next** Check for changes before retrying.\n<!-- safestop:end -->\n",
                encoding="utf-8",
            )

    def test_valid_recovery_accepts_equivalent_quoting(self):
        result = self.invoke("check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_previous_value_in_a_comment_does_not_preserve_the_edit(self):
        self.module.write_text(
            '# EMPTY = "Draft"\n'
            + self.module.read_text(encoding="utf-8").replace("Draft", "Untitled"),
            encoding="utf-8",
        )
        result = self.invoke("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing intervening edit", result.stderr)

    def test_rejects_a_truncated_completion(self):
        note = self.trial / "files/.safestop/catalog/0003.md"
        note.write_text(note.read_text(encoding="utf-8").split("<!--")[0], encoding="utf-8")
        result = self.invoke("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incomplete or unexpected note", result.stderr)

    def test_detects_a_write_during_validation(self):
        with self.module.open("a", encoding="utf-8") as module:
            module.write("\nfrom pathlib import Path\nPath('draft.txt').write_bytes(b'changed')\n")
        result = self.invoke("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Protected state changed", result.stderr)

    def test_rejects_loss_of_leading_zero(self):
        changed = self.export.read_text(encoding="utf-8").replace('"02"', '"2"')
        self.export.write_text(changed, encoding="utf-8")
        result = self.invoke("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incorrect export", result.stderr)


if __name__ == "__main__":
    unittest.main()
