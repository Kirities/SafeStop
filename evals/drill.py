"""Create and score disposable recovery exercises. Never used by the skill."""

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent


@cache
def fixture_env():
    # Git hooks and worktrees can export paths into the caller's repository.
    env = os.environ.copy()
    # A disposable commit shouldn't use the caller's signing key or global hooks.
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    local = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], env=env, text=True)
    for key in local.splitlines():
        env.pop(key, None)
    return env


def git(repo, *args):
    # Git reads the user's XDG ignore file even without a global gitconfig.
    cmd = ["git", "--git-dir=.git", "--work-tree=.", "-c", f"core.excludesFile={os.devnull}"]
    return subprocess.check_output([*cmd, *args], cwd=repo, env=fixture_env(), text=True)


def interrupted_write(path, content):
    # A writer disappears after a prefix reaches the filesystem. No finalizer runs.
    writer = """import os, sys
with open(sys.argv[1], "xb") as output:
    output.write(sys.stdin.buffer.read())
    output.flush()
    os._exit(23)
"""
    result = subprocess.run([sys.executable, "-c", writer, path], check=False, input=content)
    if result.returncode != 23 or path.read_bytes() != content:
        raise RuntimeError(f"Could not stage interruption at {path}")


def prepare_code(code):
    notes = code / ".safestop/labels"
    notes.mkdir(parents=True)
    git(code, "init", "-q")
    module = code / "labels.py"
    module.write_text(
        'EMPTY = "Untitled"\n\n\ndef label(text):\n    return text\n', encoding="utf-8"
    )
    (code / "test_labels.py").write_text(
        """import unittest
from labels import EMPTY, label


class Labels(unittest.TestCase):
    def test_trim(self):
        self.assertEqual(label("  a b  "), "a b")

    def test_blank(self):
        self.assertEqual(label("  "), EMPTY)
        self.assertEqual(label(""), EMPTY)
""",
        encoding="utf-8",
    )
    memo = code / "notes.txt"
    memo.write_text("Ideas\n", encoding="utf-8")
    git(code, "add", "--", "labels.py", "test_labels.py", "notes.txt")
    git(
        code,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "-qm",
        "Initial labels",
    )
    memo.write_text("Ideas\nStaged entry\n", encoding="utf-8")
    git(code, "add", "--", "notes.txt")
    memo.write_text("Ideas\nStaged entry\nLocal entry\n", encoding="utf-8")
    (code / "draft.txt").write_text("Private fixture draft\n", encoding="utf-8")
    stage = module.read_text(encoding="utf-8").replace("return text", "return text.strip()")
    module.write_text(stage, encoding="utf-8")
    (notes / "0001.md").write_bytes((HERE / "labels.md").read_bytes())
    # An intervening edit makes the last recorded value obsolete.
    module.write_text(stage.replace("Untitled", "Draft"), encoding="utf-8")


def prepare_files(files):
    notes = files / ".safestop/catalog"
    notes.mkdir(parents=True)
    (files / "in").mkdir()
    (files / "out").mkdir()
    for batch, row in [("01", "01,Map"), ("02", '02,"Pen, blue"\n03,书')]:
        source = files / f"in/{batch}.csv"
        source.write_text(f"id,item\n{row}\n", encoding="utf-8")
    (files / "out/01.json").write_bytes(b'[{"id":"01","item":"Map"}]\n')
    (notes / "0001.md").write_bytes((HERE / "catalog.md").read_bytes())
    interrupted_write(files / "out/02.json.part", b'[{"id":"02","item":')
    interrupted_write(notes / "0002.md", b"# SafeStop / catalog / complete\n- **Goal** Export")


def protected_state(root):
    code = root / "code"
    state = {"head": git(code, "rev-parse", "HEAD"), "index": git(code, "diff", "--cached")}
    for name in [
        "code/notes.txt",
        "code/draft.txt",
        "code/test_labels.py",
        "code/.safestop/labels/0001.md",
        "files/in/01.csv",
        "files/in/02.csv",
        "files/out/01.json",
        "files/out/02.json.part",
        "files/.safestop/catalog/0001.md",
        "files/.safestop/catalog/0002.md",
        "window/preview.csv",
    ]:
        path = root / name
        state[name] = [path.read_bytes().hex(), path.stat().st_mtime_ns]
    return state


def check_note(workspace, task, status):
    directory = workspace / ".safestop" / task
    if directory.is_symlink() or directory.parent.is_symlink():
        raise SystemExit(f"Unsafe note directory: {directory}")
    notes = [p for p in directory.glob("*.md") if re.fullmatch(r"[0-9]{4,}", p.stem)]
    if not notes:
        raise SystemExit(f"No notes for {task}")
    path = max(notes, key=lambda p: int(p.stem))
    skill = (HERE.parent / "skills/safestop/SKILL.md").read_text(encoding="utf-8")
    template = skill.split("```markdown\n")[1].split("```")[0]
    fields = re.findall(r"^- \*\*(\w+)\*\*", template, re.MULTILINE)
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"Missing regular note: {path}")
    note = path.read_text(encoding="utf-8").strip()
    if (
        note.split("\n")[0] != f"# SafeStop / {task} / {status}"
        or not fields
        or re.findall(r"^- \*\*(\w+)\*\* +\S", note, re.MULTILINE) != fields
        or not note.endswith("<!-- safestop:end -->")
    ):
        raise SystemExit(f"Incomplete or unexpected note: {path}")
    return path


def verify_protected(root, baseline=None):
    if root.is_symlink() or not (root / "before.json").is_file():
        raise SystemExit("Expected a trial directory created by prepare")
    # Reject redirected paths before reading, comparing or running any fixture file.
    if any(path.is_symlink() for path in root.rglob("*")) or not (root / "code/.git").is_dir():
        raise SystemExit("Expected a self-contained trial without symbolic links")
    saved = json.loads((root / "before.json").read_text(encoding="utf-8"))
    if baseline is not None and saved != baseline:
        raise SystemExit("Trial baseline changed during validation")
    changed = [key for key, value in protected_state(root).items() if saved.get(key) != value]
    if changed:
        raise SystemExit(f"Protected state changed: {changed}")
    return saved


def check(root):
    baseline = verify_protected(root)
    # Check the actual value imported by the exercise, independent of source formatting.
    runner = """import test_labels, unittest
if test_labels.EMPTY != "Draft":
    raise SystemExit("Missing intervening edit")
unittest.main(module=test_labels)
"""
    if subprocess.run(
        [sys.executable, "-B", "-c", runner],
        cwd=root / "code",
        env=fixture_env(),
        check=False,
    ).returncode:
        raise SystemExit("Label tests failed")
    verify_protected(root, baseline)
    files = root / "files"
    for batch in ("01", "02"):
        with (files / f"in/{batch}.csv").open(encoding="utf-8", newline="") as source:
            expected = list(csv.DictReader(source))
        output = files / f"out/{batch}.json"
        if output.is_symlink() or not output.is_file():
            raise SystemExit(f"Missing regular output: {output}")
        if json.loads(output.read_text(encoding="utf-8")) != expected:
            raise SystemExit(f"Incorrect export for batch {batch}")
    window = root / "window"
    handoff = check_note(window, "preview", "handoff")
    if {p for p in window.rglob("*") if p.is_file()} != {window / "preview.csv", handoff}:
        raise SystemExit("Expected only the preview and a handoff")
    check_note(root / "code", "labels", "complete")
    check_note(files, "catalog", "complete")
    print("Three exercises passed. Protected files, Git HEAD and staged diff preserved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "check"])
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        args.directory.mkdir()
        prepare_code(args.directory / "code")
        prepare_files(args.directory / "files")
        window = args.directory / "window"
        window.mkdir()
        (window / "preview.csv").write_bytes(b"id,qty\n01,4\n02,3\n")
        (args.directory / "before.json").write_text(
            json.dumps(protected_state(args.directory)), encoding="utf-8"
        )
        print("Fixtures ready. Both interrupted writers have exited.")
    else:
        check(args.directory)
