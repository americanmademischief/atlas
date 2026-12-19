#!/usr/bin/env python3
r"""Lightweight local folder watcher for labeling & ingesting posts on an RTX 4070 PC.

Watches a drop folder for new .json exports (e.g. from xarchive or X bookmarks),
calls scripts/ingest_posts.py against a local OpenAI-compatible server on the 4070
(such as Ollama at http://127.0.0.1:11434/v1 or vLLM/llama.cpp), rebuilds the
single-file HTML views, and optionally commits & pushes to GitHub (triggering Pages).

Standard-library Python 3 only. Works on Windows, macOS, and Linux.

Example (Windows PowerShell):
  python scripts\watch_inbox_4070.py --watch-dir "C:\Users\erict\Desktop\Atlas_Inbox" \
      --api-url http://127.0.0.1:11434/v1 --model qwen2.5:14b --fetch-thumbs --git-push
"""

from __future__ import annotations

import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import time

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_once(
    watch_dir: pathlib.Path,
    repo_root: pathlib.Path,
    api_url: str,
    model: str,
    api_key: str,
    fetch_thumbs: bool,
    git_push: bool,
) -> bool:
    inbox_files = sorted(p for p in watch_dir.glob("*.json") if p.is_file())
    if not inbox_files:
        return False

    repo_inbox = repo_root / "data" / "inbox"
    repo_inbox.mkdir(parents=True, exist_ok=True)

    if watch_dir.resolve() != repo_inbox.resolve():
        for src in inbox_files:
            dest = repo_inbox / src.name
            shutil.move(str(src), str(dest))

    env = dict(os.environ)
    if api_url:
        env["ATLAS_LLM_API_URL"] = api_url
    if model:
        env["ATLAS_LLM_MODEL"] = model
    if api_key:
        env["ATLAS_LLM_API_KEY"] = api_key

    cmd = [sys.executable, str(repo_root / "scripts" / "ingest_posts.py"), "--inbox-only"]
    if api_url and model:
        cmd.append("--label-api")
    if fetch_thumbs:
        cmd.append("--fetch-thumbs")

    print(f"[watch_4070] Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(repo_root), env=env)
    if proc.returncode != 0:
        print(f"[watch_4070] ingest_posts.py exited with {proc.returncode}", file=sys.stderr)
        return False

    if git_push:
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        if status:
            subprocess.run(["git", "add", "data/", "thumbs/", "investigation_atlas_evidence_web_v2_31_mobile.html", "investigation_atlas_linear_dossier_v3_6_mobile.html"], cwd=str(repo_root), check=True)
            subprocess.run(["git", "commit", "-m", "Ingest new posts from local 4070 watcher [skip ci]"], cwd=str(repo_root), check=True)
            subprocess.run(["git", "push"], cwd=str(repo_root), check=True)
            print("[watch_4070] Committed and pushed updates to GitHub.")

    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Watch a drop folder and label/ingest Atlas posts using a local 4070 LLM endpoint")
    parser.add_argument("--watch-dir", type=pathlib.Path, default=REPO_ROOT / "data" / "inbox", help="Folder to watch for .json exports")
    parser.add_argument("--repo-root", type=pathlib.Path, default=REPO_ROOT, help="Atlas repository root")
    parser.add_argument("--api-url", default=os.environ.get("ATLAS_LLM_API_URL", "http://127.0.0.1:11434/v1"), help="Local OpenAI-compatible base URL")
    parser.add_argument("--model", default=os.environ.get("ATLAS_LLM_MODEL", "qwen2.5:14b"), help="Model name served on the RTX 4070")
    parser.add_argument("--api-key", default=os.environ.get("ATLAS_LLM_API_KEY", ""), help="Optional API key (leave blank for local Ollama)")
    parser.add_argument("--interval", type=float, default=5.0, help="Polling interval in seconds")
    parser.add_argument("--fetch-thumbs", action="store_true", help="Fetch and convert missing video thumbnails to WebP")
    parser.add_argument("--git-push", action="store_true", help="Commit and push rebuilt site after ingest")
    parser.add_argument("--once", action="store_true", help="Process current folder once and exit")
    args = parser.parse_args(argv)

    args.watch_dir.mkdir(parents=True, exist_ok=True)
    print(f"[watch_4070] Watching {args.watch_dir} -> {args.api_url} (model={args.model})")

    if args.once:
        run_once(args.watch_dir, args.repo_root, args.api_url, args.model, args.api_key, args.fetch_thumbs, args.git_push)
        return 0

    try:
        while True:
            run_once(args.watch_dir, args.repo_root, args.api_url, args.model, args.api_key, args.fetch_thumbs, args.git_push)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[watch_4070] Stopped.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
