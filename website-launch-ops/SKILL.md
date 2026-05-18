---
name: website-launch-ops
description: Run a reusable website launch and readiness workflow using the credentials stored in /Users/openclaw/Desktop/passsword/.env. Use when creating, shipping, or auditing a website and you need one place to check deploy access, domain readiness, crawl tooling, Google setup, image-generation capability, and the go-live checklist.
---

# Website Launch Ops

Use this skill as the umbrella workflow for website builds and launches.

## Quick start

1. Run `python3 scripts/check_website_stack.py`.
2. Read `references/website-launch-checklist.md`.
3. Decide whether the task is mostly deploy/domain, crawl/SEO, Google, or images.
4. If the work narrows, invoke the matching specialist skill:
   - `website-google-ops`
   - `website-image-ops`

## Guardrails

- Read credentials from `/Users/openclaw/Desktop/passsword/.env`.
- Never echo secret values.
- Treat the env file as operational state, not documentation.
- Verify readiness by checking presence/missing status, deployment state, and generated artifacts.

## Launch order

1. Confirm deployment and domain variables are present.
2. Confirm crawl and SEO tooling is present.
3. Confirm Google variables are present for analytics and indexing work.
4. Confirm image providers are present for hero, OG, or section artwork.
5. Run the site-specific build, deploy, and smoke checks.

## Reference

Read `references/website-launch-checklist.md` for the default go-live sequence and variable map.
