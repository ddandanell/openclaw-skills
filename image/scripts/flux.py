#!/usr/bin/env python3
"""
flux.py — Black Forest Labs FLUX.2 [klein] image generator + SEO optimizer.

Cheapest BFL model (klein-9b: $0.015 + $0.002/MP ≈ $0.017 per 1024² image).
One command: generate, poll, download, optimize (WebP), SEO-rename, return JSON.

Usage:
  flux.py --prompt "private chef plating sashimi at bali villa terrace"
  flux.py --prompt "..." --style food-photo --aspect 3:2 --out ./public/images/
  flux.py --prompt "..." --width 1536 --height 1024 --seed 42 --alt "Custom alt text"

Output: prints JSON to stdout with file path, dimensions, alt, seed, cost, prompt.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

import requests

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
ENV_FILE = SKILL_DIR / ".env"

# ---- API config ----------------------------------------------------------
def load_env() -> dict[str, str]:
    env = dict(os.environ)
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env.setdefault(k.strip(), v.strip())
    return env

ENV = load_env()
API_KEY = ENV.get("BFL_API_KEY", "").strip()
ENDPOINT = ENV.get("BFL_ENDPOINT", "https://api.bfl.ai/v1/flux-2-klein-9b").strip()

# ---- Style presets -------------------------------------------------------
# Each preset appends a fixed visual-direction suffix so a batch of images
# from one project shares a coherent look. Keep tight, opinionated, no fluff.
STYLES: dict[str, str] = {
    "food-photo":
        "shot on a 50mm lens at f/2.0, soft natural daylight from a side window, "
        "shallow depth of field, slight motion blur on steam, restaurant-grade plating, "
        "muted natural color palette, editorial food photography composition",
    "villa-interior":
        "golden hour, warm low-angle sunlight, lifestyle architecture photography, "
        "wide 35mm lens, balanced exposure on interior and outdoor view, "
        "tropical material palette (stone, teak, linen), Bali villa aesthetic",
    "lifestyle":
        "candid editorial photography, natural light, 35mm lens, real human moments, "
        "muted color grade, in-context environmental setting, slight film grain, "
        "no posed expressions, real people doing real things",
    "editorial":
        "fine-art editorial composition, muted desaturated palette, generous negative space, "
        "asymmetric framing, soft directional light, magazine cover quality, no props clutter",
    "product":
        "studio product photography, clean off-white seamless background, "
        "soft top-lit key with subtle fill, hard sharp focus across product, "
        "minimal shadow, e-commerce ready, no props",
    "hero":
        "cinematic wide aspect, dramatic directional light, anamorphic lens character, "
        "rich color grade, atmospheric depth, magazine-quality composition, "
        "the kind of image you'd put above the fold on a premium brand site",
    "real-estate":
        "interior architectural photography, perfectly leveled horizon and verticals, "
        "wide 16-24mm lens, balanced HDR window-light exposure, hyper-clean styling, "
        "magazine real-estate listing quality",
    "documentary":
        "documentary photojournalism style, natural mixed light, 35mm prime lens, "
        "real candid moments not posed, slight grain, honest non-stylized color, "
        "the kind of image that builds trust through authenticity",
}

# ---- Aspect ratio presets ------------------------------------------------
# Targets ~1 megapixel total (cheapest at $0.017/image on klein-9b).
ASPECTS: dict[str, tuple[int, int]] = {
    "1:1":  (1024, 1024),     # square — Instagram, OG fallback
    "4:5":  (912, 1136),      # portrait — IG portrait
    "3:4":  (896, 1184),      # portrait — Pinterest
    "9:16": (768, 1344),      # vertical — story / Reels / TikTok
    "3:2":  (1216, 832),      # landscape — editorial, card photo
    "16:9": (1344, 768),      # widescreen — hero, OG, YouTube
    "21:9": (1536, 640),      # ultrawide — cinematic banner
    "1.91:1": (1216, 640),    # OpenGraph spec (Facebook/LinkedIn)
}

# ---- Pricing -------------------------------------------------------------
# klein-9b: $0.015 base + $0.002 per megapixel. Source: docs.bfl.ai/flux_2/flux2_overview.
def estimate_cost_usd(width: int, height: int) -> float:
    megapixels = (width * height) / 1_000_000
    return round(0.015 + 0.002 * megapixels, 4)


# ---- BFL API client ------------------------------------------------------
class BFLError(RuntimeError):
    pass


def submit_generation(prompt: str, width: int, height: int, seed: int | None,
                      prompt_upsampling: bool, safety_tolerance: int,
                      output_format: str) -> dict:
    if not API_KEY:
        raise BFLError("BFL_API_KEY missing. Set it in ~/.claude/skills/image/.env")
    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "prompt_upsampling": prompt_upsampling,
        "safety_tolerance": safety_tolerance,
        "output_format": output_format,
    }
    if seed is not None:
        payload["seed"] = seed
    headers = {
        "x-key": API_KEY,
        "Content-Type": "application/json",
        "accept": "application/json",
    }
    r = requests.post(ENDPOINT, headers=headers, json=payload, timeout=60)
    if not r.ok:
        raise BFLError(f"submit failed {r.status_code}: {r.text[:500]}")
    return r.json()


def poll_until_ready(polling_url: str, timeout_s: int = 180) -> dict:
    headers = {"x-key": API_KEY, "accept": "application/json"}
    start = time.time()
    delay = 1.0
    while time.time() - start < timeout_s:
        r = requests.get(polling_url, headers=headers, timeout=30)
        if not r.ok:
            raise BFLError(f"poll failed {r.status_code}: {r.text[:300]}")
        data = r.json()
        status = data.get("status", "")
        if status == "Ready":
            return data
        if status in ("Error", "Failed", "Content Moderated", "Request Moderated"):
            raise BFLError(f"generation {status}: {json.dumps(data)[:500]}")
        time.sleep(delay)
        delay = min(delay * 1.4, 5.0)
    raise BFLError(f"polling timed out after {timeout_s}s")


def download_signed_url(url: str, dest_raw: Path) -> None:
    r = requests.get(url, timeout=120)
    if not r.ok:
        raise BFLError(f"signed-URL download failed {r.status_code}")
    dest_raw.write_bytes(r.content)


# ---- SEO helpers ---------------------------------------------------------
def slugify(text: str, max_words: int = 8) -> str:
    """SEO-friendly kebab-case slug from prompt or alt text."""
    text = re.sub(r"[^a-zA-Z0-9\s-]", " ", text.lower())
    words = [w for w in text.split() if w and w not in {
        "a", "an", "the", "of", "in", "on", "at", "to", "for", "with", "and",
        "is", "are", "be", "this", "that"
    }]
    return "-".join(words[:max_words])[:80] or "image"


def derive_alt(prompt: str) -> str:
    """Compact alt text — drop style-suffix noise, keep the subject."""
    # If a style preset was appended via " — STYLE: ..." pattern, strip it.
    base = prompt.split(" — STYLE:")[0].strip()
    # Trim trailing redundancy commonly added by callers.
    base = re.sub(r"\s+", " ", base).rstrip(".")
    # Capitalise first letter; keep the rest natural.
    return (base[:1].upper() + base[1:])[:140]


# ---- Image optimization (Pillow) -----------------------------------------
def optimize_to_webp(src: Path, dst: Path, quality: int = 82) -> tuple[int, int, int]:
    """Convert source PNG/JPEG to WebP. Returns (width, height, size_bytes)."""
    try:
        from PIL import Image
    except ImportError:
        # Pillow not installed: keep original file, copy if extension differs.
        dst.write_bytes(src.read_bytes())
        return (0, 0, dst.stat().st_size)
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.save(dst, "WEBP", quality=quality, method=6)
        return (*im.size, dst.stat().st_size)


# ---- Main entry ----------------------------------------------------------
def main() -> int:
    p = argparse.ArgumentParser(description="Generate + optimize an image via BFL FLUX.2 klein-9b.")
    p.add_argument("--prompt", required=True, help="What to draw.")
    p.add_argument("--style", default=None, choices=sorted(STYLES.keys()),
                   help="Visual-direction preset appended to prompt for batch consistency.")
    p.add_argument("--aspect", default=None, choices=sorted(ASPECTS.keys()),
                   help="Aspect-ratio preset; overrides --width/--height.")
    p.add_argument("--width", type=int, default=1216,
                   help="Width px (default 1216, 3:2 landscape).")
    p.add_argument("--height", type=int, default=832,
                   help="Height px (default 832, 3:2 landscape).")
    p.add_argument("--seed", type=int, default=None,
                   help="Lock seed for reproducibility / batch consistency.")
    p.add_argument("--upsampling", action="store_true",
                   help="Enable prompt upsampling (auto-expansion of short prompts).")
    p.add_argument("--safety", type=int, default=2,
                   help="safety_tolerance 0-6 (default 2; higher = looser filter).")
    p.add_argument("--format", default="png", choices=("png", "jpeg"),
                   help="BFL output_format (we re-encode to WebP after).")
    p.add_argument("--out", default="./public/images/",
                   help="Output directory or full file path. .webp ext is added if missing.")
    p.add_argument("--alt", default=None,
                   help="Explicit alt text. If omitted, derived from prompt.")
    p.add_argument("--name", default=None,
                   help="Explicit filename (no extension). If omitted, slugified from prompt.")
    p.add_argument("--quality", type=int, default=82, help="WebP quality (default 82).")
    p.add_argument("--keep-raw", action="store_true",
                   help="Keep the raw PNG alongside the WebP (default deletes it).")
    p.add_argument("--dry-run", action="store_true",
                   help="Print the resolved payload + cost estimate, don't call the API.")
    args = p.parse_args()

    # ---- Resolve final prompt + dimensions
    full_prompt = args.prompt.strip()
    if args.style:
        full_prompt = f"{full_prompt} — STYLE: {STYLES[args.style]}"
    if args.aspect:
        width, height = ASPECTS[args.aspect]
    else:
        width, height = args.width, args.height

    # ---- Resolve output paths
    out_arg = Path(args.out).expanduser()
    if out_arg.suffix:
        # Caller passed a full file path.
        out_dir = out_arg.parent
        base_name = out_arg.stem
    else:
        out_dir = out_arg
        base_name = args.name or slugify(args.prompt)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / f"{base_name}.{args.format}"
    webp_path = out_dir / f"{base_name}.webp"

    cost = estimate_cost_usd(width, height)
    alt = args.alt or derive_alt(args.prompt)

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "endpoint": ENDPOINT,
            "prompt": full_prompt,
            "width": width, "height": height,
            "seed": args.seed,
            "estimated_cost_usd": cost,
            "out_webp": str(webp_path),
            "alt": alt,
        }, indent=2))
        return 0

    # ---- Submit
    submission = submit_generation(
        prompt=full_prompt, width=width, height=height,
        seed=args.seed, prompt_upsampling=args.upsampling,
        safety_tolerance=args.safety, output_format=args.format,
    )
    polling_url = submission.get("polling_url")
    if not polling_url:
        raise BFLError(f"no polling_url in submission: {submission}")

    # ---- Poll
    result = poll_until_ready(polling_url)
    sample_url = (result.get("result") or {}).get("sample")
    if not sample_url:
        raise BFLError(f"no result.sample in: {result}")
    seed_used = (result.get("result") or {}).get("seed", args.seed)

    # ---- Download + optimize
    download_signed_url(sample_url, raw_path)
    w_out, h_out, size_bytes = optimize_to_webp(raw_path, webp_path, quality=args.quality)
    if not args.keep_raw and raw_path.exists() and raw_path != webp_path:
        raw_path.unlink()

    # ---- Report
    print(json.dumps({
        "file": str(webp_path),
        "width": w_out or width,
        "height": h_out or height,
        "size_bytes": size_bytes,
        "format": "webp",
        "alt": alt,
        "filename": webp_path.name,
        "seed": seed_used,
        "cost_usd": cost,
        "prompt": full_prompt,
        "model": ENDPOINT.rsplit("/", 1)[-1],
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BFLError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(2)
