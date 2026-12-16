#!/usr/bin/env python3
"""Bootstrap a ready-to-use Remotion Life-Instance video project from the bundled template."""

import argparse
import json
import shutil
from pathlib import Path


API_CONFIG_EXAMPLE = {
    "openai": {
        "api_key_env": "OPENAI_API_KEY",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-image-1",
        "size": "1536x1024"
    },
    "gemini": {
        "api_key_env": "GEMINI_API_KEY",
        "model": "imagen-3.0-generate-002"
    },
    "custom": {
        "endpoint": "https://your-api-endpoint.example.com/v1/images/generations",
        "api_key_env": "CUSTOM_MEDIA_API_KEY",
        "model": "your-model-name",
        "response_url_field": "data.0.url",
        "response_b64_field": "data.0.b64_json"
    }
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a Life-Instance Remotion video project.")
    parser.add_argument("target_dir", help="Directory to create the Remotion project in.")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    template_dir = skill_root / "assets" / "template"
    target = Path(args.target_dir).expanduser().resolve()

    target.mkdir(parents=True, exist_ok=True)
    shutil.copytree(template_dir, target, dirs_exist_ok=True)

    (target / "public" / "media").mkdir(parents=True, exist_ok=True)
    (target / "public" / "audio" / "freesound").mkdir(parents=True, exist_ok=True)
    (target / "out").mkdir(parents=True, exist_ok=True)

    example_cfg = target / "api_config.example.json"
    if not example_cfg.exists():
        example_cfg.write_text(json.dumps(API_CONFIG_EXAMPLE, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Initialized life-instance project at: {target}")
    print("Next step: cd into the directory and run `pnpm install` (or `npm install`).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
