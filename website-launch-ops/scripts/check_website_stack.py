#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

ENV_FILE = Path("/Users/openclaw/Desktop/passsword/.env")
GROUPS = {
    "deployment": ["VERCEL_OIDC_TOKEN", "VERCEL_ORG_ID"],
    "project_links": ["VERCEL_PROJECT_ID_MYCHF", "GITHUB_USERNAME", "GITHUB_GIT_PROTOCOL"],
    "crawl": ["FIRECRAWL_API_KEY", "FIRECRAWL_API_URL"],
    "google": ["GOOGLE_API_KEY", "GOOGLE_GOGCLI_CLIENT_ID", "GOOGLE_GOGCLI_CLIENT_SECRET"],
    "images_flux": ["BFL_API_KEY", "BFL_BASE_URL"],
    "images_openai": ["OPENAI_API_KEY"],
}


def load_env_keys(path: Path) -> set[str]:
    keys: set[str] = set()
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key = stripped.split("=", 1)[0].strip()
        if key:
            keys.add(key)
    return keys


def main() -> int:
    if not ENV_FILE.exists():
        print(f"env_file: missing ({ENV_FILE})")
        return 1

    env_keys = load_env_keys(ENV_FILE)
    print(f"env_file: present ({ENV_FILE})")

    ready_count = 0
    for group, keys in GROUPS.items():
        missing = [key for key in keys if key not in env_keys]
        ready = not missing
        if ready:
            ready_count += 1
        print(f"{group}: {'ready' if ready else 'incomplete'}")
        for key in keys:
            print(f"  {key}: {'present' if key in env_keys else 'missing'}")

    print(f"summary: {ready_count}/{len(GROUPS)} groups ready")
    return 0 if ready_count else 1


if __name__ == "__main__":
    raise SystemExit(main())
