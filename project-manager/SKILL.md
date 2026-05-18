---
name: project-manager
description: Manage project folders, project switching, and project setup so files always land in the correct project and never mix between projects. Triggers on phrases like "create a new project", "make a new project", "start a new project", "make a new folder", "create a folder for this", "switch project", "open project", "where should I put this?", or "save this in a project".
---

# Project Manager

Keep every piece of work organized inside a clean project folder. Never create folders or save files until the active project is confirmed.

## Canonical Locations

- **Projects root:** `~/Projects/` (create if missing)
- **Project tracker (UFC):** `~/Codex/context/projects/<name>/status.md`
- **Active project pointer:** `~/.Codex/state/active-project` (single file containing the current project's folder name)

The Projects root is authoritative for **new** projects. Existing projects already living elsewhere (e.g. `~/seomaster`, `~/mychef-app`, `~/Downloads/Reppo`) are still valid — surface them in listings via the UFC tracker, but do not move them without explicit instruction.

## Trigger Behavior

When the user says any of:
- "create a new project" / "make a new project" / "start a new project"
- "make a new folder" / "create a folder for this"
- "switch project" / "open project"
- "where should I put this?" / "save this in a project"

…run the **Main Workflow** below. Do not skip the question step even if intent seems obvious.

## Main Workflow

1. Read the active project from `~/.Codex/state/active-project` (if it exists).
2. List known projects (see **Listing Projects**).
3. Ask the user:

   > Do you want to use an existing project, switch to another project, or create a new project?
   >
   > 1. Use current project: **<active-name or "(none)">**
   > 2. Switch to existing project
   > 3. Create new project

4. Branch on the answer:
   - **(1)** Confirm current project; place files per **File Placement**.
   - **(2)** Show the project list and ask which one to enter, then run **Switch Project**.
   - **(3)** Run **Create New Project**.

## Listing Projects

Projects come from two sources — merge and dedupe by folder name:

```bash
# UFC-tracked projects (authoritative for description/status/type)
ls -1 ~/Codex/context/projects/ 2>/dev/null

# Filesystem projects under the canonical root
ls -1 ~/Projects/ 2>/dev/null
```

For each project, when available, surface:
- folder name
- short description (from `status.md` or `README.md`)
- type
- last modified date (`stat -f %Sm <path>` on macOS)
- current status

Render as a compact table or numbered list. Do not dump full status files.

## Create New Project

1. Ask for:
   - Project name (free text — this becomes the **title**)
   - Short description (one or two sentences)
   - Project type (one of): website, app, marketing, document, automation, client-work, internal-system, other
2. **Suggest a folder name** by cleaning the title (see **Naming Strategy**) and confirm before creating.
3. Check `~/Projects/<folder>` — if it exists, ask whether to use it or pick a different name. Never overwrite.
4. Create the folder structure:

   ```
   ~/Projects/<folder>/
   ├── README.md
   ├── docs/
   ├── assets/
   ├── prompts/
   ├── exports/
   ├── notes/
   ├── source/
   └── archive/
   ```

   ```bash
   mkdir -p ~/Projects/<folder>/{docs,assets,prompts,exports,notes,source,archive}
   ```

5. Write `README.md` using the template in **README Template**.
6. Set the active project (see **Setting Active Project**).
7. Optionally create a UFC tracker stub at `~/Codex/context/projects/<folder>/status.md` with name, description, type, created date, status.
8. Confirm:

   > Created project **<title>** at `~/Projects/<folder>`. Current project: **<folder>**.

## Switch Project

1. Show the project list.
2. Ask which one to switch to (accept folder name or list number).
3. Verify the folder exists. If not, offer to create it.
4. Update the active project pointer (see **Setting Active Project**).
5. Confirm:

   > Current project: **<folder>**

From this point forward, treat that project as the default destination for new files until the user switches again or starts a new conversation.

## File Placement

Before saving or creating any file, check the active project:

- If active: route by file type (table below).
- If not active: ask **"Which project should this belong to?"** and run the Main Workflow.

| File type | Destination |
|---|---|
| prompts, prompt drafts | `prompts/` |
| strategy docs, specs, briefs, PRDs | `docs/` |
| images, screenshots, videos, design files | `assets/` |
| exported PDFs, CSVs, deliverables | `exports/` |
| rough notes, scratch thoughts | `notes/` |
| code, app source | `source/` |
| superseded versions, old drafts | `archive/` |

Never drop a file at the project root unless it's `README.md` or a top-level config the user explicitly named.

## Naming Strategy

Clean a free-text title into a safe folder name:

1. Lowercase everything.
2. Replace spaces and underscores with `-`.
3. Strip everything except `[a-z0-9-]`.
4. Collapse repeated `-` and trim leading/trailing `-`.
5. Drop filler words ("the", "a", "for", "thing", "stuff") if the result would be longer than ~30 chars.
6. Cap at 30 chars; prefer 8–20.

Examples:

| Input | Folder | Title |
|---|---|---|
| "Make a new project for the Bali carbon certificate thing" | `bali-carbon-certificates` | Bali Carbon Certificates |
| "Client_Acquisition System!!" | `client-acquisition-system` | Client Acquisition System |
| "MyChef" | `mychef` | MyChef |

Always show the suggested folder name and let the user override before creating.

## Setting Active Project

```bash
mkdir -p ~/.Codex/state
printf '%s\n' "<folder>" > ~/.Codex/state/active-project
```

To read it later:

```bash
cat ~/.Codex/state/active-project 2>/dev/null
```

## README Template

Write to `~/Projects/<folder>/README.md`:

```markdown
# <Title>

<one or two sentence description>

- **Created:** <YYYY-MM-DD>
- **Type:** <website|app|marketing|document|automation|client-work|internal-system|other>
- **Status:** active
- **Folder:** ~/Projects/<folder>

## Notes

(important context, links, credentials location, who the project is for)

## How to continue

1. `cd ~/Projects/<folder>`
2. Tell Codex: "switch project to <folder>"
3. New files land in the correct subfolder automatically.
```

Use today's date from the conversation context, not a hardcoded value.

## Safety Rules

- Never create a folder without confirming which project it belongs to.
- Never mix files from different projects in one folder.
- Never overwrite an existing project — if the folder exists, ask.
- Never move or rename existing project folders without explicit instruction.
- Always confirm the active project after creating or switching.
- If `~/Projects/` does not exist yet, create it on first use and tell the user.

## Quick Reference

| User says | Action |
|---|---|
| "create a new project" | Main Workflow → option 3 |
| "switch project" | Main Workflow → option 2 |
| "what project am I in?" | `cat ~/.Codex/state/active-project` |
| "list my projects" | Listing Projects |
| "where should I put this?" | Check active project, route by file type |
| "save this in <name>" | Verify project exists, route file, do not switch active unless asked |
