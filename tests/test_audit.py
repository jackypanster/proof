"""Integration tests for the Proof CLI using real git repositories."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner

from proof.cli import cli

GITHUB_REPO = "https://github.com/jackypanster/tetris-web.git"


@pytest.mark.integration
def test_audit_flags_github_repository(tmp_path: Path) -> None:
    """Cloning一个实际的 GitHub 仓库，期望返回退出码 2。"""

    clone_dir = tmp_path / "tetris-web"
    subprocess.run(
        ["git", "clone", "--depth", "1", GITHUB_REPO, str(clone_dir)],
        check=True,
        capture_output=True,
        text=True,
    )

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", str(clone_dir)], catch_exceptions=False)

    assert result.exit_code == 2, result.output
    assert "github.com" in result.output.lower()
    assert "建议：请进一步核查仓库来源" in result.output


@pytest.mark.integration
def test_audit_cleans_local_repository(tmp_path: Path) -> None:
    """构建一个无 GitHub 远程的真实仓库，期望返回退出码 0。"""

    repo_dir = tmp_path / "clean"
    repo_dir.mkdir()

    def run_git(*args: str) -> None:
        subprocess.run(["git", "-C", str(repo_dir), *args], check=True, capture_output=True, text=True)

    run_git("init")
    run_git("config", "user.email", "ci@example.com")
    run_git("config", "user.name", "CI")

    readme = repo_dir / "README.md"
    readme.write_text("hello\n", encoding="utf-8")
    run_git("add", "README.md")
    run_git("commit", "-m", "initial commit")

    runner = CliRunner()
    result = runner.invoke(cli, ["audit", str(repo_dir)], catch_exceptions=False)

    assert result.exit_code == 0, result.output
    assert "未发现 GitHub 指纹" in result.output
    assert "建议：无需额外操作" in result.output
