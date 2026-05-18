#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

ENV_FILE = Path("/Users/openclaw/Desktop/passsword/.env")
GROUPS = {
    "flux_bfl": ["BFL_API_KEY", "BFL_BASE_URL"],
    "openai": ["OPENAI_API_KEY"],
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

    ready_groups: list[str] = []
    for name, keys in GROUPS.items():
        statuses = ["present" if key in env_keys else "missing" for key in keys]
        group_ready = all(status == "present" for status in statuses)
        if group_ready:
            ready_groups.append(name)
        print(f"{name}: {'ready' if group_ready else 'incomplete'}")
        for key, status in zip(keys, statuses, strict=True):
            print(f"  {key}: {status}")

    if "flux_bfl" in ready_groups:
        print("recommended_provider: flux_bfl")
    elif "openai" in ready_groups:
        print("recommended_provider: openai")
    else:
        print("recommended_provider: none")

    return 0 if ready_groups else 1


if __name__ == "__main__":
    raise SystemExit(main())
