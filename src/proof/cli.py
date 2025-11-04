"""Proof CLI：检测仓库是否存在典型 GitHub 指纹。"""
from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path
from typing import List, NamedTuple, Sequence, Tuple

import click

class Check(NamedTuple):
    key: str
    label: str
    command: str
    allowed_returncodes: Tuple[int, ...]
    summary: str
    display_label: str


# key, label, command, allowed_returncodes, user-friendly summary, display_label
CHECKS: Sequence[Check] = (
    Check(
        "remotes",
        "Git remotes",
        "git remote -v",
        (0,),
        "检查仓库配置的远程地址，确认是否指向 GitHub。",
        "远程仓库",
    ),
    Check(
        "merge-signatures",
        "Merge signatures in recent history",
        "git log --pretty='%h | %an <%ae> | %cn <%ce> | %s' | "
        "egrep -i 'github|web-flow|Merge pull request|Co-authored-by' | head -n 50",
        (0,),
        "查看最近的提交信息，寻找 GitHub 合并或协作痕迹。",
        "提交历史",
    ),
    Check(
        "noreply-emails",
        "GitHub noreply commit emails",
        "git log --pretty=%ae%n%ce | grep -Ei '@users\\.noreply\\.github\\.com|@noreply\\.github\\.com' | sort -u",
        (0,),
        "统计提交者邮箱中是否出现 GitHub noreply 地址。",
        "提交者邮箱",
    ),
    Check(
        "github-directory",
        ".github configuration files",
        "test -d .github && find .github -maxdepth 2 -type f -print",
        (0, 1),
        "检查仓库是否包含 `.github/` 配置文件。",
        "配置目录",
    ),
    Check(
        "source-references",
        "Source references to github.com or GitHub Actions",
        "internal-scan",
        (0,),
        "扫描代码内容中对 GitHub 或 GitHub Actions 的引用。",
        "源码引用",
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

    suspicious_checks: List[Tuple[str, str]] = []
    total_checks = len(CHECKS)
    for index, check in enumerate(CHECKS, 1):
        click.secho(f"[{index}/{total_checks}] {check.summary}", fg="cyan")
        if check.key == "source-references":
            click.secho("执行方式：内部扫描（无需额外命令）", fg="blue")
            raw_stdout, raw_stderr, returncode = _search_source_references(repo_path)
        else:
            click.secho(f"执行命令：{check.command}", fg="blue")
            result = _run_command(repo_path, check.command)
            raw_stdout = result.stdout
            raw_stderr = result.stderr
            returncode = result.returncode

        stdout = raw_stdout.strip()
        stderr = raw_stderr.strip()

        failed = returncode not in check.allowed_returncodes or bool(stderr)
        if failed:
            if stdout:
                click.echo(stdout)
            if stderr:
                click.secho("[stderr]", fg="yellow")
                click.echo(stderr, err=True)
            reason = (
                f"退出码 {returncode}"
                if returncode not in check.allowed_returncodes
                else "命令输出了错误信息"
            )
            raise click.ClickException(f"检查「{check.label}」未完成：{reason}。")

        if stdout:
            click.echo(stdout)
            # 对于 remotes 检查，只在包含 "github" 时才计入可疑
            if check.key == "remotes":
                if "github" in stdout.lower():
                    suspicious_checks.append((check.display_label, check.summary))
            else:
                suspicious_checks.append((check.display_label, check.summary))
        else:
            click.echo("未发现相关信息。")

        if stderr:
            click.secho("[stderr]", fg="yellow")
            click.echo(stderr, err=True)

        click.echo()

    click.secho("=== 检测总结 ===", bold=True)
    if suspicious_checks:
        click.secho(
            f"检测结果：发现 {len(suspicious_checks)} 个可能来自 GitHub 的线索。",
            fg="yellow",
        )
        click.echo("可疑检查列表：")
        for label, summary in suspicious_checks:
            click.echo(f"- [{label}] {summary}")
        click.secho("建议：请进一步核查仓库来源，并确认遵循原项目许可证。", fg="yellow")
        raise click.exceptions.Exit(2)

    click.secho("检测结果：未发现 GitHub 指纹。", fg="green")
    click.secho("建议：无需额外操作，可继续安心使用该仓库。", fg="green")
    raise click.exceptions.Exit(0)


if __name__ == "__main__":  # pragma: no cover
    cli()
