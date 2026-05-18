# Website Launch Checklist

## Table of contents

1. Env groups
2. Launch order
3. Default deliverables

## Env groups

- Deployment: `VERCEL_OIDC_TOKEN`, `VERCEL_ORG_ID`
- Project wiring: `VERCEL_PROJECT_ID_MYCHF`, `GITHUB_USERNAME`, `GITHUB_GIT_PROTOCOL`
- Crawl/SEO: `FIRECRAWL_API_KEY`, `FIRECRAWL_API_URL`
- Google: `GOOGLE_API_KEY`, `GOOGLE_GOGCLI_CLIENT_ID`, `GOOGLE_GOGCLI_CLIENT_SECRET`
- Images: `BFL_*` and `OPENAI_API_KEY`

Read only names and presence/missing state.

## Launch order

1. Confirm deployment access.
2. Confirm domain and canonical target.
3. Confirm sitemap, robots, metadata, and structured data.
4. Confirm Google analytics and verification path.
5. Confirm image generation provider and missing art slots.
6. Run build/deploy checks.
7. Smoke-test the live site.

## Default deliverables

For a normal website launch, aim to leave behind:

- working production deploy
- canonical and social metadata on the correct domain
- sitemap and robots
- Google analytics wiring
- image provider readiness
- clear next blockers if a credential is missing
