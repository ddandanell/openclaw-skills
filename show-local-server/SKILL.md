---
name: show-local-server
description: Start, verify, and surface working local dev servers (detect port, probe, resolve conflicts, serve URL)
---

# Show Local Server

When the user asks to see a local server, you own the entire flow: detect → free → start → verify → surface a working URL. Do not hand the user a link you have not tested. Do not say "it's running" without an HTTP probe.

## Trigger phrases

Activate this skill on any of:
- "show a local server", "show me the local server", "show me localhost"
- "open the dev server", "spin up dev", "start the dev server"
- "is the site running", "is localhost up", "check :PORT"
- any explicit `localhost:PORT` or `127.0.0.1:PORT` mention
- a request to view UI changes you just made

## The contract

You MUST, in order:
1. **Detect** the project's intended port from config, not memory.
2. **Probe** that port to see if something is already serving the right project.
3. **Identify** any conflicting process before killing or rerouting.
4. **Resolve** conflicts safely — prefer fallback to a new port over killing unknown processes.
5. **Start or restart** the dev server with the right command for this project.
6. **Verify** with `curl` that the URL returns a successful response and the expected content.
7. **Return** the exact working URL. If you opened a browser, say so. If not, give the user a clickable URL.

You MUST NOT:
- Claim "server is running on http://localhost:X" without a successful `curl` probe in the same turn.
- Kill a process you cannot identify as belonging to this project.
- Reuse a port the session has already marked as broken.
- Loop forever — cap fallback attempts at 5 ports.

## Step 1 — Detect the intended port

Check in this order, stopping at the first hit:

| Source | Where to look |
|---|---|
| Explicit user request | "open :5173" → use 5173 first |
| `package.json` dev script | `"dev": "next dev -p 3001"`, `"dev": "vite --port 5174"` |
| `vite.config.*` | `server.port` |
| `next.config.*` + `PORT` in `.env*` | `PORT=3001` |
| `vercel.json` / `netlify.toml` | `dev.port` |
| Framework default | Next 3000, Vite 5173, Astro 4321, Nuxt 3000, Remix 3000, Expo 8081, Storybook 6006, SvelteKit 5173, Rails 3000, Django 8000, FastAPI 8000, Flask 5000 |
| Recent dev logs | `git grep -n "PORT\\|--port" -- '.env*' '*.json' '*.config.*'` |

Run lookup commands directly:
```bash
# In the project root
grep -E '"dev"\s*:' package.json 2>/dev/null
grep -RnE '\b(PORT|port)\b' .env .env.local .env.development next.config.* vite.config.* astro.config.* 2>/dev/null | head -20
```

If multiple apps live in the repo (monorepo / workspaces), ask the user which app — but only if it is genuinely ambiguous after reading `pnpm-workspace.yaml`, `turbo.json`, or top-level `apps/*`. The `mychef-app/` and `seomaster/` projects are common targets in this user's workspace; use the directory the user is asking about.

## Step 2 — Probe before doing anything destructive

```bash
PORT=3000  # from Step 1
URL="http://localhost:$PORT"

# Is anything listening?
lsof -nP -iTCP:$PORT -sTCP:LISTEN

# Does it respond?
curl -sS -o /tmp/probe.html -w "HTTP %{http_code} in %{time_total}s\n" --max-time 5 "$URL/"
```

Three outcomes:
- **HTTP 200/3xx and content matches the project** → Done. Skip to Step 6 (verify) and Step 7 (surface URL).
- **Listening but wrong project** (e.g. some other Next app, a default page, an unrelated service) → Step 4.
- **Nothing listening** → Step 5.

To recognize "right project": grep the response for an obvious project marker (a known route, brand string, or `<title>`). For example, mychef-app responses contain `mychef` or specific route content; PTB contains "Private Tutoring Bali"; seomaster has its own brand.

## Step 3 — Identify the conflicting process

Never kill blindly. Always identify first:

```bash
lsof -nP -iTCP:$PORT -sTCP:LISTEN -F pcn
# or
ps -p "$(lsof -ti tcp:$PORT -sTCP:LISTEN | head -1)" -o pid,command
```

Decision matrix:

| Process owner | Action |
|---|---|
| `node`/`next-server`/`vite` and CWD matches the project | Restart it — almost certainly a stale dev server from this project |
| `node`/`next`/`vite` from a *different* project path | Do **not** kill. Fall back to next port. |
| Anything else (Docker, system service, unknown) | Do **not** kill. Fall back to next port. |
| User explicitly told you to free the port | Kill with `kill <pid>` (SIGTERM), wait 1s, then `kill -9` if still listening |

## Step 4 — Conflict resolution

If the conflict belongs to this project, restart it:

```bash
# Find it
PID=$(lsof -ti tcp:$PORT -sTCP:LISTEN | head -1)
# Graceful, then forceful
kill "$PID" 2>/dev/null; sleep 1
lsof -ti tcp:$PORT -sTCP:LISTEN | head -1 | xargs -r kill -9 2>/dev/null
```

Otherwise, increment to the next safe port (skip any port already marked broken this session — see Step 8). Default fallback ladder per framework family:

- Next.js: 3000 → 3001 → 3002 → 3003 → 3010
- Vite: 5173 → 5174 → 5175 → 5176 → 5180
- Generic: requested → +1 → +2 → +3 → +10

For Next.js you can pass `-p $PORT`. For Vite, `--port $PORT --strictPort=false` (without strictPort it will also self-walk, but pass an explicit port so the surfaced URL is predictable).

## Step 5 — Start (or restart) the server

Pick the right command from `package.json` scripts. Detect the package manager from lockfile:

```bash
[ -f pnpm-lock.yaml ] && PM=pnpm
[ -f yarn.lock ] && PM=yarn
[ -f bun.lockb ] && PM=bun
[ -f package-lock.json ] && PM=npm
PM=${PM:-npm}
```

Launch in the background so you keep control of the conversation. Capture logs to a deterministic path so you can re-read them on failure:

```bash
LOG=/tmp/devserver-$(basename "$PWD")-$PORT.log
PORT=$PORT $PM run dev > "$LOG" 2>&1 &
DEV_PID=$!
echo "started pid=$DEV_PID port=$PORT log=$LOG"
```

Use `Bash` with `run_in_background: true`. **Do not** sleep in long fixed waits — instead poll the port with the until-loop pattern:

```bash
until curl -sf -o /dev/null --max-time 2 "http://localhost:$PORT/"; do sleep 1; done
```

Cap polling at ~30s. If it hasn't come up by then, tail the log:

```bash
tail -n 80 "$LOG"
```

Common failure signatures and what to do:

| Log says | Action |
|---|---|
| `EADDRINUSE` | Port grabbed in race; mark broken, fall back |
| `Module not found` / `Cannot find module` | Dependencies not installed — run `$PM install`, retry once |
| `next: command not found` | Run `$PM install`, retry once |
| TypeScript / build error | Surface the error to the user verbatim. Do not pretend the server works. |
| Hangs with no output for >20s | Kill, fall back to next port |

## Step 6 — Verify it really works

A 200 from `/` is necessary but not sufficient. Also check:

```bash
curl -sS -o /tmp/probe.html -w "HTTP %{http_code}\n" --max-time 5 "http://localhost:$PORT/"
# Did it actually render the project?
grep -ciE "<title>|<!DOCTYPE html" /tmp/probe.html
# Project-specific marker (pick one that reliably appears on the home route)
grep -ciE "mychef|aegean|private tutoring bali|reppo|seomaster" /tmp/probe.html
```

If the probe returns a Next.js error overlay or a 500, the server is up but the app is broken — report the error, do **not** claim success.

When the user just changed UI, also verify the route they care about:

```bash
curl -sS -o /dev/null -w "%{http_code} %{url_effective}\n" --max-time 5 \
  "http://localhost:$PORT/" \
  "http://localhost:$PORT/book" \
  "http://localhost:$PORT/api/health"
```

## Step 7 — Surface the working URL

Always return the exact URL, not a vague "it's running":

> Dev server is up: **http://localhost:3001** (verified HTTP 200, mychef-app marker found in response).

If the project has a primary route (e.g. `/admin`, `/book`), include that too. If the user asked to "open" it and a browser tool is available (e.g. `mcp__claude-in-chrome__navigate`), open it AFTER the curl probe passes — never before.

Do not output URLs the user can't click. Use plain `http://localhost:PORT/path` form.

## Step 8 — Session memory of broken ports

Track ports you've already tried this session in a small in-memory list (in your reasoning, no file needed unless the session is long-lived). When falling back, skip any port you marked broken in this session.

If the same port has failed twice in one session for the same project, do not try it a third time without explaining why — likely a config issue (e.g. another app hardcodes the same port) and the user should know.

For longer-running work, a file at `/tmp/show-local-server-$USER.json` is acceptable:

```json
{
  "/Users/openclaw/mychef-app": { "last_good_port": 3001, "broken": [3000] }
}
```

Read it at the start of Step 1 to bias toward the last known good port for this project.

## Step 9 — Reporting

When done, your message to the user should contain:
1. The working URL (clickable form).
2. The verification evidence in one short line — HTTP code, time-to-first-byte, and the project marker you found.
3. The PID and log path, so the user can stop it or tail logs.
4. Any ports you skipped and why (one line each, max).

Example success message:

> Dev server live at **http://localhost:3001** — HTTP 200 in 0.18s, response contains `mychef`. PID 48213, logs at `/tmp/devserver-mychef-app-3001.log`. Skipped 3000 (occupied by an unrelated `node` process at `/Users/openclaw/other-project`).

Example failure message:

> Could not bring up a working dev server after 5 attempts (3000, 3001, 3002, 3010, 5173). Last error from log: `Error: Cannot find module 'next/dist/server/...`. Likely fix: `pnpm install` in `mychef-app`. Want me to run it?

## Anti-patterns — do not do these

- ❌ "Server should be running on http://localhost:3000" without curl evidence.
- ❌ `kill -9 $(lsof -ti tcp:3000)` without identifying the process.
- ❌ Looping past 5 fallback ports.
- ❌ `sleep 30` before checking — poll with `until curl -sf ...; do sleep 1; done` instead.
- ❌ Opening a browser tab before verifying HTTP 200.
- ❌ Reporting success when the response is a Next.js error overlay or a framework default page from a different project.
- ❌ Re-trying a port that just failed in this session.

## Tooling cheatsheet

```bash
# Listening on a port?
lsof -nP -iTCP:$PORT -sTCP:LISTEN

# What process and from where?
ps -p "$(lsof -ti tcp:$PORT -sTCP:LISTEN | head -1)" -o pid,command,lstart

# All Node dev servers on this machine
lsof -nP -iTCP -sTCP:LISTEN | grep -E 'node|next|vite|bun'

# Quick health probe
curl -sS -o /dev/null -w "HTTP %{http_code} %{time_total}s\n" --max-time 5 "http://localhost:$PORT/"

# Free a port you own
PID=$(lsof -ti tcp:$PORT -sTCP:LISTEN); kill "$PID" 2>/dev/null; sleep 1; kill -9 "$PID" 2>/dev/null
```

## Integration with other skills

- If the user wants a polished demo recording, hand off to `ui-demo` after the URL is verified.
- If verification fails because of a build error, hand off to the `build-error-resolver` agent with the captured log.
- For Vercel-linked projects, `vercel:bootstrap` and `vercel:env` may be needed first — check for `.vercel/project.json` and missing env vars in the log.
