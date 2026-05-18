---
name: sync-context
description: Sync UFC context — read identity, project status, and coding standards from ~/Codex/context/, then update project status after work. Use at session start or when switching projects.
origin: custom
---

# Sync Context

Hydrate the current session with the UFC (Universal Framework Context) structure and optionally sync state back after work.

## When to Use

- At the start of a session to load full context
- When switching between projects mid-session
- After completing a milestone to update project status
- When the user says "Lock it in"

## Steps

### 1. Read Identity Context
Read these files to understand who the user is and how to communicate:
- `~/Codex/context/identity/me.md` — Profile, communication style, tech skills
- `~/Codex/context/identity/goals.md` — Business goals and design principles
- `~/Codex/context/UFC-SYSTEM.md` — Agent protocol and rules

### 2. Read Tool Context
Read coding standards and available tools:
- `~/Codex/context/tools/coding-standards.md` — Tech stack, patterns, rules
- `~/Codex/context/tools/mcp-configs.md` — Active MCP servers

### 3. Detect Active Project
Determine which project is active based on the current working directory:
- `/Users/openclaw/Desktop/SKOLESYSTEM` → PTB
- `/Users/openclaw/seomaster` → SEO Autopilot
- `/Users/openclaw/Codex` → UFC system itself

Read the active project's `status.md` and `architecture.md`.

### 4. Confirm Context
Report what was loaded:
> UFC synkroniseret. Identitet, kodestandarder og [PROJEKT] status indlaest.

### 5. Update on "Lock it in"
When the user says "Lock it in" after work:
1. Analyze what was accomplished in the session
2. Update `~/Codex/context/projects/[PROJECT]/status.md`
3. If a novel technical solution was found, create or update a file in `~/Codex/context/tools/`
4. If preferences changed, update `~/Codex/context/identity/me.md`
5. Confirm: "UFC synkroniseret. Opdaterede: [list of files]"

## Rules
- Never create duplicate files — update existing ones
- Keep status.md under 50 lines
- Use absolute dates, never relative ("2026-04-13", not "i dag")
- Delete outdated information rather than commenting it out
