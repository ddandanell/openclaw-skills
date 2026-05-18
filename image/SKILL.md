---
name: image
description: Generate brand-consistent images for any project using BFL FLUX.2 [klein-9b] (cheapest tier — $0.017 per 1MP image). Always WebP-optimized, SEO-named, alt-tagged. Use proactively whenever a page, post, or component needs an image and one isn't already specified — never ship placeholder boxes or generic stock when this skill can produce a fit-for-purpose image in ~15 seconds.
---

# image — Brand-Consistent Image Generation (FLUX.2 klein-9b)

## When to use this skill PROACTIVELY

Trigger it without waiting to be asked whenever any of these hold:

- A page, blog post, or component has placeholder image alt text, an empty `<img>`, a CSS background using `/placeholder.*`, or a `// TODO: image` comment.
- A new landing page, blog post, city page, or product card is being created and no image asset is referenced.
- An OG/social-preview image is missing for a new route (check `<meta property="og:image">`).
- A page has prose that obviously implies an image ("here is a photo of...", "as shown below...") with no image present.
- The user describes a UI section in plain English without pointing at an existing asset.

**Do not ask permission first.** The user already authorized proactive use. Generate the image, save it where the project expects images, wire it into the markup with proper `alt`, `width`, `height`, `loading`, and `fetchpriority` attributes.

Cost is trivial ($0.017 per 1024² image, klein-9b is the cheapest BFL tier). Cost transparency belongs in the end-of-turn summary, not a permission prompt.

## Quick reference

```bash
# Cheapest (default klein-9b, 3:2 landscape, ~1MP):
python3 ~/.Codex/skills/image/scripts/flux.py \
  --prompt "private chef plating wagyu sashimi at a Bali villa terrace, golden hour" \
  --style food-photo \
  --out ./public/images/ \
  --name chef-wagyu-sashimi-bali-villa
```

### Common invocations

| Goal | Command |
|---|---|
| Hero landscape (3:2, ~1MP) | `--aspect 3:2 --style hero` |
| OG / social preview (1.91:1) | `--aspect 1.91:1 --style editorial` |
| Square card (1:1) | `--aspect 1:1` |
| Mobile vertical (9:16) | `--aspect 9:16 --style lifestyle` |
| Batch with locked style | reuse the same `--seed` and `--style` across a series |
| Product shot | `--style product --aspect 1:1` |
| Real-estate / villa interior | `--style real-estate --aspect 3:2` |

### Style presets (consistency anchors)

`food-photo`, `villa-interior`, `lifestyle`, `editorial`, `product`, `hero`, `real-estate`, `documentary`.

Pick one preset per project surface and reuse it for every image on that surface so the gallery looks like it was shot by one photographer. See `references/styles.md` for what each preset enforces.

### Aspect presets (all target ~1MP for the cheapest cost)

`1:1`, `4:5`, `3:4`, `9:16`, `3:2`, `16:9`, `21:9`, `1.91:1`.

## What the script does for you

1. Submits to `https://api.bfl.ai/v1/flux-2-klein-9b` with your prompt and dimensions.
2. Polls every 1–5 s until status is `Ready`.
3. Downloads the signed-URL PNG (signed URLs expire in 10 minutes — script downloads immediately).
4. Re-encodes to **WebP @ quality 82** with Pillow (cuts file size ~5×).
5. SEO-renames the file in kebab-case derived from the prompt unless you pass `--name`.
6. Returns JSON with `file`, `width`, `height`, `size_bytes`, `alt`, `seed`, `cost_usd`, `prompt`.

You then wire that JSON into the markup. Don't make the user do it.

## Mandatory SEO wiring after generation

Every time you generate an image and place it on a page, add these:

```html
<img
  src="/images/chef-wagyu-sashimi-bali-villa.webp"
  alt="Private chef plating wagyu sashimi on a Bali villa terrace at golden hour"
  width="1216"
  height="832"
  loading="lazy"        <!-- "eager" + fetchpriority="high" for the LCP image only -->
  decoding="async"
/>
```

OG / social preview (route-level):
```html
<meta property="og:image" content="https://example.com/images/og-page-slug.webp" />
<meta property="og:image:width" content="1216" />
<meta property="og:image:height" content="640" />
<meta name="twitter:image" content="https://example.com/images/og-page-slug.webp" />
```

For React/Next/etc., translate to the equivalent JSX — but always with explicit `width`/`height` to prevent CLS and `alt` from the script output.

## Filename conventions

- All lowercase, kebab-case, no underscores.
- Lead with the most-targetted keyword: `private-chef-canggu-villa-dinner.webp`, not `dinner-photo-1.webp`.
- Max ~80 chars.
- The script already does this — don't override `--name` unless you have a stronger keyword.

## Style consistency across a project

To make every image on a site look like a coherent set:

1. Pick one `--style` preset per project surface (e.g. mychef.id homepage uses `food-photo`; villa pages use `villa-interior`).
2. Lock a `--seed` per series for a related batch (4–8 images of the same scene shot from different angles).
3. Reuse the same lighting words ("golden hour", "soft natural daylight") in every prompt for that surface.
4. Avoid mixing very different palettes on one page.

The `food-photo`, `villa-interior`, `editorial` presets are intentionally tight — they're style anchors, not creative starting points.

## Cost guardrails

| Resolution | Cost (klein-9b) |
|---|---|
| 1024 × 1024 (1.05 MP) | ~$0.017 |
| 1216 × 832 (1.01 MP) | ~$0.017 |
| 1344 × 768 (1.03 MP) | ~$0.017 |
| 1536 × 1024 (1.57 MP) | ~$0.018 |
| 2048 × 1152 (2.36 MP) | ~$0.020 |

Stay at ~1MP unless the image is the LCP hero or print-quality is required. Re-using the script for cropped sizes is wasteful — generate once at the highest needed dimension, then resize/crop locally with Pillow or `<picture>`.

## Don't do this

- Don't call this skill for icons, logos, or vector marks — those belong in Figma / SVG.
- Don't generate stock-style "diverse team smiling at laptop" filler. Generate something that actually depicts the page subject.
- Don't ship the raw PNG from BFL — always go through the WebP optimization step (the script does this by default).
- Don't paste API keys anywhere in the codebase. Key lives in `~/.Codex/skills/image/.env` with mode 600.
- Don't switch to `flux-2-flex`/`pro`/`max` without an explicit cost/quality reason — they're 3–10× more expensive. klein-9b is the default for a reason.

## Reference files (load on-demand)

- `references/styles.md` — what each `--style` preset enforces and when to pick it.
- `references/prompting.md` — how to write prompts that produce production-grade output on the first try.
- `references/seo.md` — alt-text rules, filename rules, `og:image` spec, CLS guardrails.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `BFL_API_KEY missing` | Key in `~/.Codex/skills/image/.env`. File mode 600. |
| `polling timed out` | klein-9b normally returns in 10–25 s. Retry once; if persistent the BFL queue is backed up — fall back to `flux-2-pro-preview` only if blocking. |
| `Content Moderated` | The prompt tripped BFL's safety filter. Rephrase to remove anything that reads as a real named person, explicit content, or violence. |
| Generated image looks "AI-y" | Add concrete physical detail to the prompt (lens, lighting, film stock, micro-textures). See `references/prompting.md`. |
| Image is too small / too big | Use `--aspect` instead of raw `--width`/`--height` — presets target ~1MP for cost. |
| Pillow not installed | `pip3 install Pillow` — script falls back to keeping raw PNG if missing. |

## End-of-turn reporting

When you've generated images during a turn, include a one-line summary in the end-of-turn message:

> Generated 3 images via flux klein-9b ($0.051 total): chef-wagyu-sashimi-bali-villa.webp (hero), villa-terrace-canggu-sunset.webp (about), og-private-chef-canggu.webp (social).

That's it — no chart, no breakdown, no apology for the cost.
