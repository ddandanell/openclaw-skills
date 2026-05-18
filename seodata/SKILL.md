---
name: seodata
description: SEOdata.app API client for deep Google Search Console analysis and rank tracking reports. Use when the user asks for SEO rank tracking, deep SEO reporting, GSC data export, brand visibility analysis, or mentions seodata.app. Wraps the full /api/* surface (balance, webproperties, analyses CRUD, presigned-url download). Auth via JWT Bearer token at ~/.config/seodata/token.
version: 1.0.0
source: hand-built
---

# SEOdata.app skill

Wraps the [seodata.app](https://seodata.app) REST API. SEOdata is a Swiss-built "Enterprise SEO Data Analyzer" that ingests Google Search Console data and runs deep analyses (organic visibility, brand awareness, content performance, AI-generated metadata recommendations).

## When to invoke

**Use this skill when the user says:**
- "rank tracking" / "rank track" / "track ranks" / "track rankings"
- "deep SEO report" / "GSC report" / "search console export" / "deep reporting"
- "brand visibility" / "organic share" / "impression share"
- "seodata" / "seodata.app"
- "save SEO data" / "pull SEO data"

**Don't use this skill when the user wants:**
- A live single-page audit (use `seo-page` skill)
- Sitemap analysis (use `seo-sitemap` skill)
- Schema markup work (use `seo-schema` skill)
- Backlink data (use `seo-backlinks` skill — different data source)

This skill is specifically for **batch analyses on connected GSC properties** that take minutes to run and produce downloadable reports.

## Setup — two auth paths

SEOdata supports **two auth schemes** simultaneously:

### Path A — Session cookie via the user's browser (proven to work, fastest)

When the user is already logged into seodata.app in Chrome, every `/api/*` endpoint (and the undocumented `/results/{id}/get_csv/` + `/results/{id}/export_charts/` bundle endpoints) works directly because the API also accepts the Django `sessionid` cookie. Use the Codex in Chrome MCP tools (`mcp__claude-in-chrome__*`) to call:

```js
fetch('/api/balance/', {credentials:'include', headers:{'Accept':'application/json'}})
fetch('/api/webproperties/', {credentials:'include'})
fetch('/api/analyses/', {credentials:'include'})
fetch('/api/analyses/{id}/', {credentials:'include'})
fetch('/results/{id}/get_csv/', {credentials:'include'})    // ZIP of all CSVs
fetch('/results/{id}/export_charts/', {credentials:'include'})  // Bundled charts
```

The `Download All (CSV + Charts)` button on `/results/{id}/` produces a single ZIP at `~/Downloads/analysis_{id}_full_export.zip` — easiest path to a complete report.

### Path B — JWT bearer token (for headless automation)

API token at `~/.config/seodata/token` (mode 0600) or `$SEODATA_TOKEN`. Format: real JWT (3 dot-separated segments, looks like `eyJhbGc...`).

**Status: as of 2026-05-10, no UI to mint a JWT** is visible on the Free plan. Endpoints `/api/auth/token/`, `/api/jwt/`, `/api/token/` all return 404. To get a JWT either:
- Email Giovanni Sacheli at `infoseodata.app` and request an API JWT
- Upgrade to a paid plan (may unlock the UI)
- Use Path A above for now

If `seodata.py whoami` says "this does not look like a JWT", the token in the file isn't actually a JWT (e.g. `pi_*` prefix is a Stripe Payment Intent, not a SEOdata token).

## CLI

The CLI is at `~/.Codex/skills/seodata/scripts/seodata.py`. Invoke it directly via Bash; no install needed (stdlib only).

```bash
SEODATA=~/.Codex/skills/seodata/scripts/seodata.py

$SEODATA whoami                  # sanity check token + balance
$SEODATA balance                 # remaining credits
$SEODATA properties              # list GSC web properties (gives you site_id)
$SEODATA analyses --limit 20     # past analyses
$SEODATA show 12345              # one analysis (status, metadata)
$SEODATA start 42 --query-brand "myCHEF" --giorni 90 --min-imp 10
$SEODATA poll 12345              # poll until terminal status (keeps cache warm)
$SEODATA download 12345 --out ~/Desktop/report.zip
$SEODATA delete 12345
```

## Standard workflow A — pull existing analysis (fastest, no credits)

If a recent analysis already exists for the site (check `/api/analyses/`), use the browser session to grab the bundled report — no need to spend credits running a new one.

```js
// In a tab where the user is logged into seodata.app:
const a = document.createElement('a');
a.href = '/results/{ANALYSIS_ID}/get_csv/';
a.download = '';
document.body.appendChild(a); a.click(); a.remove();
// Saves to ~/Downloads/analysis_{ID}_full_export.zip (9 CSVs + 9 PNG charts)
```

Then move/unzip to the project folder.

## Standard workflow B — fresh deep report

1. **Verify auth + credits**
   ```bash
   $SEODATA whoami
   ```
2. **List the GSC properties to find a `site_id`**
   ```bash
   $SEODATA properties
   ```
   Note the `id` column for the property you want to analyze.
3. **Launch an analysis**
   Required: `site_id`. Most common useful flags:
   - `--giorni 90` window in days (30 / 90 / 180 are typical)
   - `--query-brand "BrandName"` for brand-vs-non-brand split
   - `--language en` (or `id`, `it`, etc.)
   - `--min-imp 10` minimum impressions per query (filter long tail)
   - `--max-pos 30` only consider queries ranking <= position 30
   - `--llm-provider openai` (or whatever the SEOdata UI shows)
   ```bash
   ANALYSIS=$($SEODATA start 42 --giorni 90 --query-brand "myCHEF" --min-imp 10 --max-pos 30 | python3 -c "import json,sys;print(json.load(sys.stdin)['id'])")
   ```
4. **Poll until ready** (analyses take minutes)
   ```bash
   $SEODATA poll $ANALYSIS --every 30
   ```
5. **Download the report**
   ```bash
   $SEODATA download $ANALYSIS --out ~/Desktop/seodata-$ANALYSIS.zip
   ```

## API surface (covered)

### Documented (`/api/*`) — wrapped by the CLI

| Endpoint | CLI command |
|---|---|
| `GET /api/balance/` | `balance` |
| `GET /api/webproperties/` | `properties` |
| `GET /api/analyses/` | `analyses` |
| `GET /api/analyses/{id}/` | `show <id>` / `poll <id>` |
| `POST /api/analyses/start/` | `start <site_id> [opts]` |
| `GET /api/analyses/{id}/presigned-url/?table=<name>` | `download <id> --table <name>` (per-table) |
| `DELETE /api/analyses/{id}/` | `delete <id>` |

### Undocumented but useful (used by the SEOdata web UI)

| Endpoint | What it returns |
|---|---|
| `GET /results/{id}/get_csv/` | application/zip — bundle of CSV files |
| `GET /results/{id}/export_charts/` | bundled chart export (Download All button) |

Trigger the `Download All` button via JS to get a single combined ZIP saved to `~/Downloads/analysis_{id}_full_export.zip` — contains 9 CSVs + 9 PNG charts.

### Tables available per analysis (24 total)

The web UI exposes these at `/results/{id}/p/{slug}/`. The CSV bundle contains a subset.

```
main, url-data, titles, nobrand, rank-imp, rank-query,
trending-folders, trending-lemmas, trending-stems,
brand-table, brand-pie, brand-pie-counts, brand-plot,
variations-table, variations-top20, variations-flop20, variations-trend,
query-ranking-changes, cannibal, improve,
clicks-country, clicks-device,
ctr-position-top-10, ctr-position-top-100
```

Subscription endpoints (`/api/subscriptions/*`) intentionally NOT wrapped — billing actions are dashboard-only by design.

## Auth troubleshooting

If you see `{"detail":"token non valido: Not enough segments"}` and HTTP 403:

- The token isn't a JWT. The error comes from the JWT library on the server side rejecting a non-JWT string.
- Format `pi_*` is a **Stripe Payment Intent ID**, not a SEOdata token — easy to confuse since both appear in the same dashboard.
- Get the right token from `https://seodata.app` → Settings / Account / API. It will look like `eyJ...` (3 dot-separated base64 segments).

## File layout

```
~/.Codex/skills/seodata/
├── SKILL.md                  # this file
└── scripts/
    └── seodata.py            # CLI (stdlib only, no deps)
~/.config/seodata/
└── token                     # JWT (chmod 600)
```

## Things to keep in mind

- Reports are **async** (status: pending → running → completed). Always `poll` instead of busy-waiting.
- Each analysis costs credits — check `balance` first if you're running multiple in a row.
- Presigned URLs expire (typically 1 hour). Generate one when you actually want the download.
- The API base is configurable via `$SEODATA_API_BASE` if SEOdata ever moves domain.
- Responses are sometimes Italian ("token non valido") — this is the upstream API, not a bug.
