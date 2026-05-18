#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

ENV_FILE = Path("/Users/openclaw/Desktop/passsword/.env")

PROFILES = {
    "web": [
        "GOOGLE_API_KEY",
        "GOOGLE_GOGCLI_CLIENT_ID",
        "GOOGLE_GOGCLI_CLIENT_SECRET",
    ],
    "trusty": [
        "GOOGLE_TRUSTY_CLIENT_ID",
        "GOOGLE_TRUSTY_CLIENT_SECRET",
        "GOOGLE_TRUSTY_PROJECT_ID",
    ],
    "youtube": [
        "GOOGLE_YT_MM_CLIENT_ID",
        "GOOGLE_YT_MM_CLIENT_SECRET",
        "GOOGLE_YT_MM_PROJECT_ID",
    ],
}
PROFILES["all"] = sorted({key for keys in PROFILES.values() for key in keys})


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
    parser = argparse.ArgumentParser(
        description="Check website-related Google env vars without printing secret values."
    )
    parser.add_argument(
        "--profile",
        choices=sorted(PROFILES),
        default="web",
        help="Credential group to validate.",
    )
    parser.add_argument(
        "--env-file",
        default=str(ENV_FILE),
        help="Path to the .env file. Defaults to the shared password env file.",
    )
    args = parser.parse_args()

    env_path = Path(args.env_file)
    if not env_path.exists():
        print(f"env_file: missing ({env_path})")
        return 1

    env_keys = load_env_keys(env_path)
    required = PROFILES[args.profile]
    missing = [key for key in required if key not in env_keys]

    print(f"profile: {args.profile}")
    print(f"env_file: present ({env_path})")
    for key in required:
        status = "present" if key in env_keys else "missing"
        print(f"{key}: {status}")

    print(
        "result: ready"
        if not missing
        else f"result: missing {len(missing)} required variable(s)"
    )
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
