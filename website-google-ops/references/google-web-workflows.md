# Google Web Workflows

## Table of contents

1. Credential map
2. Analytics workflow
3. Search Console workflow
4. Verification workflow
5. Structured data checks

## Credential map

- `GOOGLE_API_KEY` - generic website-facing Google API work
- `GOOGLE_GOGCLI_CLIENT_ID` / `GOOGLE_GOGCLI_CLIENT_SECRET` - reusable OAuth pair for website Google tasks
- `GOOGLE_TRUSTY_*` - separate Google project credentials
- `GOOGLE_YT_MM_*` - YouTube/media project credentials

Read only the variable names. Never print values.

## Analytics workflow

1. Confirm the target site and live domain.
2. Check whether the site uses `gtag.js` or Google Tag Manager.
3. Verify the measurement ID appears in the base HTML or layout.
4. Verify outbound CTA links carry stable UTM parameters.
5. Add event suggestions only after the conversion targets are clear.

## Search Console workflow

1. Confirm canonical URLs and sitemap domain match the preferred live domain.
2. Confirm `robots.txt` references the live sitemap.
3. Add verification by meta tag or DNS, depending on what the task allows.
4. Keep `www` and apex handling consistent with Vercel/domain config.

## Verification workflow

Prefer this order:

1. HTML/meta verification for fast deployment-driven changes
2. DNS verification for long-term ownership

After verification, confirm:

- sitemap exists
- canonical exists
- indexing is not blocked
- structured data URLs use the same live domain

## Structured data checks

For content-heavy websites, prefer:

- `Organization`
- `WebSite`
- `Article`
- `FAQPage`
- `BreadcrumbList`
- `AboutPage`

Match schema URLs to the live canonical domain exactly.
