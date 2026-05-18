---
name: website-google-ops
description: Configure and verify Google services for website launches and SEO. Use when setting up or auditing GA4, Google Search Console, verification tags, sitemap submission, indexing, Google API credentials, or other website-related Google work that should use the credentials stored in /Users/openclaw/Desktop/passsword/.env.
---

# Website Google Ops

Use this skill to make website-related Google work repeatable and safe.

## Quick start

1. Run `python3 scripts/check_google_env.py --profile web`.
2. Read `references/google-web-workflows.md`.
3. Follow the workflow that matches the task.

## Guardrails

- Read credentials from `/Users/openclaw/Desktop/passsword/.env`.
- Never print secret values in chat, logs, or commits.
- Echo only variable names and present/missing status.
- Verify by checking rendered HTML, deployed files, or Google-facing tags.

## Workflows

### Analytics

1. Confirm the live domain and measurement target.
2. Verify the tag appears in the base HTML or shared layout.
3. Verify UTM parameters on outbound CTAs before creating events.
4. Keep event names stable and purpose-driven.

### Search Console

1. Confirm canonical URLs, sitemap, and robots use the preferred live domain.
2. Prefer meta-tag verification when deploy control is available.
3. Prefer DNS verification when ownership should survive rebuilds.
4. Keep `www` and apex handling aligned with the verified property.

### Indexing and schema

1. Confirm structured data URLs match canonical URLs.
2. Confirm sitemap entries match deployed routes.
3. Add or fix `Organization`, `WebSite`, `Article`, `FAQPage`, `BreadcrumbList`, or `AboutPage` when relevant.

## Reference

Read `references/google-web-workflows.md` for credential mapping and workflow details.
