"""Proof CLI：检测仓库是否存在典型 GitHub 指纹。"""
from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path
from typing import Sequence, Tuple

import click

# (key, label, command, allowed_returncodes)
CHECKS: Sequence[Tuple[str, str, str, Tuple[int, ...]]] = (
    ("remotes", "Git remotes", "git remote -v", (0,)),
    (
        "merge-signatures",
        "Merge signatures in recent history",
        "git log --pretty='%h | %an <%ae> | %cn <%ce> | %s' | "
        "egrep -i 'github|web-flow|Merge pull request|Co-authored-by' | head -n 50",
        (0,),
    ),
    (
        "noreply-emails",
        "GitHub noreply commit emails",
        "git log --pretty=%ae%n%ce | grep -Ei '@users\\.noreply\\.github\\.com|@noreply\\.github\\.com' | sort -u",
        (0,),
    ),
    (
        "github-directory",
        ".github configuration files",
        "test -d .github && find .github -maxdepth 2 -type f -print",
        (0, 1),
    ),
    (
        "source-references",
        "Source references to github.com or GitHub Actions",
        "python: scan for 'github.com' or 'actions/' (ignore node_modules/dist, limit=50)",
        (0,),
    ),
)


def _ensure_git_repository(repo_path: Path) -> None:
    probe = subprocess.run(
        ["git", "-C", str(repo_path), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0 or probe.stdout.strip().lower() != "true":
        raise click.ClickException(f"{repo_path} 不是有效的 git 仓库")


def _run_command(repo_path: Path, command: str) -> subprocess.CompletedProcess[str]:
    quoted = shlex.quote(str(repo_path))
    return subprocess.run(
        ["bash", "-lc", f"cd {quoted} && {command}"],
        capture_output=True,
        text=True,
        env=dict(os.environ, LC_ALL="C"),
        check=False,
    )


def _search_source_references(repo_path: Path) -> tuple[str, str, int]:
    patterns = ("github.com", "actions/")
    skip_dirs = {"node_modules", "dist", ".git", ".venv"}
    lines: list[str] = []
    limit = 50

    try:
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for name in files:
                path = Path(root) / name
                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as handle:
                        for idx, text in enumerate(handle, 1):
                            if any(p in text for p in patterns):
                                rel = path.relative_to(repo_path)
                                lines.append(f"{rel}:{idx}:{text.rstrip()}")
                                if len(lines) >= limit:
                                    return "\n".join(lines), "", 0
                except OSError as exc:
                    return "", f"{path}: {exc}", 1
    except OSError as exc:
        return "", str(exc), 1

    return "\n".join(lines), "", 0


@click.group()
def cli() -> None:
    """用于审计仓库信息的工具。"""


@cli.command()
@click.argument("repo_path", type=click.Path(path_type=Path, exists=True, file_okay=False, resolve_path=True))
def audit(repo_path: Path) -> None:
    """检测 REPO_PATH 是否存在 GitHub 指纹。"""

    _ensure_git_repository(repo_path)

    suspicious = 0
    for key, label, command, allowed in CHECKS:
        click.secho(f"== {label} ==", bold=True)
        click.secho(f"$ {command}", fg="blue")

        if key == "source-references":
            raw_stdout, raw_stderr, returncode = _search_source_references(repo_path)
        else:
            result = _run_command(repo_path, command)
            raw_stdout = result.stdout
            raw_stderr = result.stderr
            returncode = result.returncode

        stdout = raw_stdout.strip()
        stderr = raw_stderr.strip()

        failed = returncode not in allowed or bool(stderr)
        if failed:
            if stdout:
                click.echo(stdout)
            if stderr:
                click.secho("[stderr]", fg="yellow")
                click.echo(stderr, err=True)
            reason = f"退出码 {returncode}" if returncode not in allowed else "stderr 非空"
            raise click.ClickException(f"检查 {key} 出错（{reason}）。")

        if stdout:
            click.echo(stdout)
            # 对于 remotes 检查，只在包含 "github" 时才计入可疑
            if key == "remotes":
                if "github" in stdout.lower():
                    suspicious += 1
            else:
                suspicious += 1
        else:
            click.echo("无结果。")

        if stderr:
            click.secho("[stderr]", fg="yellow")
            click.echo(stderr, err=True)

        click.echo()

    if suspicious:
        click.secho(f"检测到 {suspicious} 个检查项包含可疑的 GitHub 指纹。", fg="yellow")
        raise click.exceptions.Exit(2)

    click.secho("未发现 GitHub 指纹。", fg="green")
    raise click.exceptions.Exit(0)


if __name__ == "__main__":  # pragma: no cover
    cli()
