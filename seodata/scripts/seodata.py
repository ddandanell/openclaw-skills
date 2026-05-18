#!/usr/bin/env python3
"""
SEOdata.app API client — single-file CLI for the seodata skill.

Reads the bearer token from (in order):
  1. $SEODATA_TOKEN env var
  2. ~/.config/seodata/token

Subcommands:
  balance                       Show remaining credits
  properties                    List connected GSC web properties + their site_ids
  analyses [--limit N]          List past analyses
  show <analysis_id>            Show analysis status + metadata
  start <site_id> [opts]        Launch a new analysis
  poll <analysis_id> [--every N]  Poll an analysis until it finishes (or fails)
  download <analysis_id> [--out FILE]   Get the presigned URL and download the report
  delete <analysis_id>          Delete an analysis
  whoami                        Sanity check — shows token shape + balance

Examples:
  seodata.py balance
  seodata.py properties
  seodata.py start 42 --query-brand "myCHEF" --giorni 90 --min-imp 10
  seodata.py poll 12345
  seodata.py download 12345 --out ~/Desktop/report.zip
"""

from __future__ import annotations
import argparse
import json
import os
import sys
import time
import ssl
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any, Optional


def make_ssl_context() -> ssl.SSLContext:
    """
    Build an SSL context that works on macOS where the system Python lacks
    a CA bundle by default. Tries certifi if installed; falls back to the
    OS trust store; finally to default.
    """
    try:
        import certifi  # type: ignore
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        pass
    # macOS system trust
    for path in ("/etc/ssl/cert.pem", "/private/etc/ssl/cert.pem"):
        if os.path.exists(path):
            try:
                return ssl.create_default_context(cafile=path)
            except Exception:
                continue
    return ssl.create_default_context()


_SSL_CTX = make_ssl_context()

API_BASE = os.environ.get("SEODATA_API_BASE", "https://seodata.app").rstrip("/")
TOKEN_PATH = Path.home() / ".config" / "seodata" / "token"


# ---------- token loading ----------

def load_token() -> str:
    tok = os.environ.get("SEODATA_TOKEN")
    if tok:
        return tok.strip()
    if TOKEN_PATH.exists():
        return TOKEN_PATH.read_text().strip()
    sys.exit(
        f"ERROR: no SEODATA token. Set $SEODATA_TOKEN or write your JWT to {TOKEN_PATH}"
    )


# ---------- HTTP helpers ----------

def request(method: str, path: str, *, body: Optional[dict] = None, query: Optional[dict] = None) -> Any:
    url = API_BASE + path
    if query:
        # filter Nones
        clean = {k: v for k, v in query.items() if v is not None}
        if clean:
            url += "?" + urllib.parse.urlencode(clean)
    data = None
    headers = {
        "Authorization": f"Bearer {load_token()}",
        "Accept": "application/json",
        "User-Agent": "seodata-skill/1.0",
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60, context=_SSL_CTX) as resp:
            text = resp.read().decode("utf-8")
            ctype = resp.headers.get("content-type", "")
            if "json" in ctype:
                return json.loads(text) if text else None
            return text
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8", errors="replace")
        sys.stderr.write(f"HTTP {e.code} {method} {url}\n  {body_text[:500]}\n")
        # Be helpful about the most common failure mode for this API
        if "non valido" in body_text or "Not enough segments" in body_text or e.code == 403:
            sys.stderr.write(
                "\nThe token was rejected as not a valid JWT. The seodata API expects a\n"
                "real JWT (3 dot-separated segments). 'pi_*' format is Stripe Payment Intent,\n"
                "not a SEOdata API token. Get the right token from your dashboard:\n"
                "  https://seodata.app  -> Settings / Account / API\n"
            )
        sys.exit(2)
    except urllib.error.URLError as e:
        sys.exit(f"network error: {e}")


# ---------- pretty printing ----------

def pp(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def table(rows: list[dict], cols: list[str]) -> None:
    if not rows:
        print("(empty)")
        return
    widths = {c: max(len(c), max((len(str(r.get(c, ""))) for r in rows), default=0)) for c in cols}
    sep = "  "
    print(sep.join(c.ljust(widths[c]) for c in cols))
    print(sep.join("-" * widths[c] for c in cols))
    for r in rows:
        print(sep.join(str(r.get(c, "")).ljust(widths[c]) for c in cols))


# ---------- subcommands ----------

def cmd_balance(args: argparse.Namespace) -> None:
    data = request("GET", "/api/balance/")
    if isinstance(data, dict) and "balance" in data:
        print(f"Balance: {data['balance']} credits")
    else:
        pp(data)


def cmd_properties(args: argparse.Namespace) -> None:
    data = request("GET", "/api/webproperties/")
    rows = data if isinstance(data, list) else data.get("results", [])
    if args.json:
        pp(rows); return
    table(rows, ["id", "url", "permission_level", "property_id", "urls"])


def cmd_analyses(args: argparse.Namespace) -> None:
    data = request("GET", "/api/analyses/")
    rows = data if isinstance(data, list) else data.get("results", [])
    if args.limit:
        rows = rows[: args.limit]
    if args.json:
        pp(rows); return
    table(rows, ["id", "status", "site", "created_at", "expiry", "cancelled"])


def cmd_show(args: argparse.Namespace) -> None:
    data = request("GET", f"/api/analyses/{args.analysis_id}/")
    pp(data)


def cmd_start(args: argparse.Namespace) -> None:
    body: dict[str, Any] = {"site_id": args.site_id}
    optional = {
        "query_brand": args.query_brand,
        "language": args.language,
        "giorni": args.giorni,
        "contains_gsc": args.contains_gsc,
        "country_call": args.country_call,
        "distro_100": args.distro_100,
        "min_stem_size": args.min_stem_size,
        "counter_max": args.counter_max,
        "attesa": args.attesa,
        "folder_to_check": args.folder_to_check,
        "user_agent_option": args.user_agent_option,
        "include": args.include,
        "exclude": args.exclude,
        "keyword_traffic": args.keyword_traffic,
        "min_imp": args.min_imp,
        "max_pos": args.max_pos,
        "bulk_export": args.bulk_export,
        "browser_option": args.browser_option,
        "google_ads_limit": args.google_ads_limit,
        "min_url_trending": args.min_url_trending,
        "llm_provider": args.llm_provider,
    }
    body.update({k: v for k, v in optional.items() if v is not None})
    data = request("POST", "/api/analyses/start/", body=body)
    pp(data)


def cmd_poll(args: argparse.Namespace) -> None:
    interval = max(args.every, 5)
    last_status = None
    while True:
        data = request("GET", f"/api/analyses/{args.analysis_id}/")
        status = data.get("status") if isinstance(data, dict) else None
        if status != last_status:
            ts = time.strftime("%H:%M:%S")
            print(f"[{ts}] status={status} cancelled={data.get('cancelled')}")
            last_status = status
        # Treat anything completed-looking as terminal
        terminal = {"completed", "complete", "done", "finished", "success", "failed", "error", "cancelled"}
        if (status or "").lower() in terminal:
            print()
            pp(data)
            return
        time.sleep(interval)


def cmd_download(args: argparse.Namespace) -> None:
    data = request("GET", f"/api/analyses/{args.analysis_id}/presigned-url/")
    url = data.get("url") if isinstance(data, dict) else None
    if not url:
        sys.exit(f"no presigned url in response: {data}")
    print(f"Presigned URL: {url}")
    if args.out:
        out = Path(args.out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        # urlretrieve doesn't accept ctx — use opener with our SSL context
        opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=_SSL_CTX))
        with opener.open(url, timeout=120) as src, open(out, "wb") as dst:
            while True:
                chunk = src.read(64 * 1024)
                if not chunk: break
                dst.write(chunk)
        print(f"Downloaded -> {out}  ({out.stat().st_size:,} bytes)")


def cmd_delete(args: argparse.Namespace) -> None:
    request("DELETE", f"/api/analyses/{args.analysis_id}/")
    print(f"deleted analysis {args.analysis_id}")


def cmd_whoami(args: argparse.Namespace) -> None:
    tok = load_token()
    parts = tok.split(".")
    print(f"Token source: {'$SEODATA_TOKEN' if os.environ.get('SEODATA_TOKEN') else TOKEN_PATH}")
    print(f"Token shape: {len(parts)} dot-separated segments  (JWTs have exactly 3)")
    print(f"Token preview: {tok[:8]}...{tok[-4:]} ({len(tok)} chars)")
    if len(parts) != 3:
        print("WARNING: this does not look like a JWT — the seodata API will reject it.")
    print()
    print("Calling /api/balance/ to verify auth...")
    cmd_balance(args)


# ---------- argparse ----------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="seodata", description="SEOdata.app API CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("balance", help="show remaining credits").set_defaults(func=cmd_balance)

    pp_ = sub.add_parser("properties", help="list connected GSC web properties")
    pp_.add_argument("--json", action="store_true")
    pp_.set_defaults(func=cmd_properties)

    pa = sub.add_parser("analyses", help="list past analyses")
    pa.add_argument("--limit", type=int, default=None)
    pa.add_argument("--json", action="store_true")
    pa.set_defaults(func=cmd_analyses)

    ps = sub.add_parser("show", help="show one analysis by id")
    ps.add_argument("analysis_id", type=int)
    ps.set_defaults(func=cmd_show)

    st = sub.add_parser("start", help="launch a new analysis (site_id is required)")
    st.add_argument("site_id", type=int)
    st.add_argument("--query-brand", help="brand keyword for brand visibility analysis")
    st.add_argument("--language", help="primary language code, e.g. en, id, it")
    st.add_argument("--giorni", type=int, help="window in days (e.g. 30, 90, 180)")
    st.add_argument("--contains-gsc")
    st.add_argument("--country-call")
    st.add_argument("--distro-100")
    st.add_argument("--min-stem-size", type=int)
    st.add_argument("--counter-max", type=int)
    st.add_argument("--attesa", type=int)
    st.add_argument("--folder-to-check", type=int)
    st.add_argument("--user-agent-option")
    st.add_argument("--include")
    st.add_argument("--exclude")
    st.add_argument("--keyword-traffic")
    st.add_argument("--min-imp", type=int, help="minimum impressions per query")
    st.add_argument("--max-pos", type=int, help="maximum position to consider")
    st.add_argument("--bulk-export")
    st.add_argument("--browser-option")
    st.add_argument("--google-ads-limit", type=int)
    st.add_argument("--min-url-trending", type=int)
    st.add_argument("--llm-provider", help="LLM used for the AI agent step")
    st.set_defaults(func=cmd_start)

    po = sub.add_parser("poll", help="poll an analysis until terminal status")
    po.add_argument("analysis_id", type=int)
    po.add_argument("--every", type=int, default=15, help="seconds between polls (>=5)")
    po.set_defaults(func=cmd_poll)

    dl = sub.add_parser("download", help="get presigned URL and download the report")
    dl.add_argument("analysis_id", type=int)
    dl.add_argument("--out", help="local path to save (omit to just print the URL)")
    dl.set_defaults(func=cmd_download)

    de = sub.add_parser("delete", help="delete an analysis by id")
    de.add_argument("analysis_id", type=int)
    de.set_defaults(func=cmd_delete)

    sub.add_parser("whoami", help="sanity check token + balance").set_defaults(func=cmd_whoami)

    return p


def main(argv: Optional[list[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
