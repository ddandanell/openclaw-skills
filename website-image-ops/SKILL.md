---
name: website-image-ops
description: Generate and place website images using the picture providers configured in /Users/openclaw/Desktop/passsword/.env. Use when creating hero images, section images, card images, Open Graph images, or prompt packs for a website launch, preferring BFL/Flux and falling back to OpenAI when needed.
---

# Website Image Ops

Use this skill when a website needs visual assets that can be generated or refreshed quickly.

## Quick start

1. Run `python3 scripts/check_image_env.py`.
2. Read `references/prompt-recipes.md`.
3. Choose the first ready provider before generating anything.

## Guardrails

- Read credentials from `/Users/openclaw/Desktop/passsword/.env`.
- Never print API key values.
- Save assets with clear filenames and predictable sizes.
- Pair every generated asset with alt text and intended placement.

## Workflow

1. Confirm whether the site needs a hero, section, card, or OG image.
2. Prefer Flux/BFL when `BFL_API_KEY` is present.
3. Fall back to OpenAI when BFL is unavailable.
4. Create a primary asset and, when useful, a 1200x630 OG variant from the same concept.
5. Save public-facing assets with kebab-case filenames.
6. Wire the final asset into metadata, sections, and social tags.

## Reference

Read `references/prompt-recipes.md` for prompt structures, size defaults, and naming patterns.
