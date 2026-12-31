"""Package validation must ignore Git worktree metadata and checkouts."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest


def test_package_validator_ignores_nested_worktree_skills():
    worktree_root = Path(__file__).resolve().parents[2]
    git_common = subprocess.check_output(
        ["git", "rev-parse", "--git-common-dir"],
        cwd=worktree_root,
        text=True,
    ).strip()
    checkout_root = (worktree_root / git_common).resolve().parent
    nested_skills = list((checkout_root / ".worktrees").rglob("SKILL.md"))
    if not nested_skills:
        pytest.skip("This checkout has no nested Git worktree skill files")

    result = subprocess.run(
        [sys.executable, "scripts/validate-package.py"],
        cwd=checkout_root,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr or result.stdout


def _validate(root):
    return subprocess.run(
        [sys.executable, "scripts/validate-package.py"],
        cwd=root,
        capture_output=True,
        text=True,
    )


def test_package_validates():
    result = _validate(Path(__file__).resolve().parents[2])
    assert result.returncode == 0, result.stderr or result.stdout


def test_package_rejects_unsorted_inventory(tmp_path):
    root = Path(__file__).resolve().parents[2]
    manifest = "PACKAGE_FILES.txt"
    lines = (root / manifest).read_text(encoding="utf-8").splitlines()
    for name in lines:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target)

    result = _validate(tmp_path)
    assert result.returncode == 0, result.stderr or result.stdout

    lines[0], lines[1] = lines[1], lines[0]
    (tmp_path / manifest).write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = _validate(tmp_path)
    assert result.returncode != 0
    assert "sorted" in result.stderr
