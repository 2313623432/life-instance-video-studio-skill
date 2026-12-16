#!/usr/bin/env python3
"""Optional helper: clone, build, and register Google Flow MCP (GTAI-1/flow-mcp) for Antigravity."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


FLOW_MCP_REPO = "https://github.com/GTAI-1/flow-mcp.git"


def run(cmd: list[str], cwd: Path | None = None):
    print(f">>> {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=True)


def register_antigravity_mcp(dist_entry: Path, dry_run: bool = False) -> Path:
    cfg_path = Path.home() / ".gemini" / "antigravity" / "mcp_config.json"
    cfg_path.parent.mkdir(parents=True, exist_ok=True)

    data: dict = {}
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:
            data = {}

    if not isinstance(data, dict):
        data = {}
    servers = data.setdefault("mcpServers", {})
    servers["flow"] = {
        "command": "node",
        "args": [str(dist_entry.resolve())],
    }

    if dry_run:
        print("\n[Dry Run] Would write to:", cfg_path)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        cfg_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Registered 'flow' MCP server in: {cfg_path}")
    return cfg_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Install and register GTAI-1/flow-mcp for Antigravity.")
    parser.add_argument(
        "--install-dir",
        default=str(Path.home() / "flow-mcp"),
        help="Target directory to clone flow-mcp (avoid OneDrive/Desktop/Documents).",
    )
    parser.add_argument("--skip-register", action="store_true", help="Do not modify ~/.gemini/antigravity/mcp_config.json.")
    parser.add_argument("--dry-run", action="store_true", help="Print MCP config instead of writing.")
    args = parser.parse_args()

    for tool in ("git", "node", "npm"):
        if not shutil.which(tool):
            print(f"ERROR: Required tool '{tool}' not found in PATH.", file=sys.stderr)
            return 1

    install_dir = Path(args.install_dir).expanduser().resolve()
    if (install_dir / ".git").exists():
        print(f"Updating existing flow-mcp at {install_dir}...")
        run(["git", "pull", "--ff-only"], cwd=install_dir)
    else:
        install_dir.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", FLOW_MCP_REPO, str(install_dir)])

    npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
    run([npm_cmd, "install"], cwd=install_dir)
    run([npm_cmd, "run", "build"], cwd=install_dir)

    dist_entry = install_dir / "dist" / "index.js"
    if not dist_entry.exists():
        print(f"ERROR: Build finished but {dist_entry} not found.", file=sys.stderr)
        return 1

    if not args.skip_register:
        register_antigravity_mcp(dist_entry, dry_run=args.dry_run)

    print("\n=== Google Flow MCP Ready ===")
    print(f"1. Sign into Google Flow once by running:\n   cd \"{install_dir}\" && npm run login")
    print("2. Restart Antigravity (or reload MCP servers) and test with: flow_status")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
