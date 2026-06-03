from __future__ import annotations

import argparse
import subprocess
from datetime import datetime
from pathlib import Path


def run_git(args: list[str], cwd: Path) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if result.returncode != 0:
        return ""

    return result.stdout.strip()


def get_repo_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if result.returncode != 0:
        raise RuntimeError("当前目录不是 Git 仓库，请先执行 git init")

    return Path(result.stdout.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description="自动生成项目开发日志")
    parser.add_argument(
        "--note",
        default="",
        help="本次开发的简短说明",
    )
    args = parser.parse_args()

    repo_root = get_repo_root()

    now = datetime.now()
    date_text = now.strftime("%Y-%m-%d")
    time_text = now.strftime("%H:%M:%S")

    branch = run_git(["branch", "--show-current"], repo_root)
    last_commit = run_git(["log", "-1", "--oneline"], repo_root)
    status = run_git(["status", "--short"], repo_root)
    diff_stat = run_git(["diff", "--stat"], repo_root)

    log_dir = repo_root / "docs" / "dev-log"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / f"{date_text}.md"

    content = f"""
## {time_text}

### 本次说明
{args.note or "未填写"}

### 当前分支
```text
{branch or "unknown"}
