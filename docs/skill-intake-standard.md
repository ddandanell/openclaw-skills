# Skill Intake Standard

This is the canonical standard for routing short user cues into the right skill or agent fast.

## Goal
When the user writes a keyword, shorthand phrase, or domain cue, load the matching skill stack immediately instead of asking for clarification.

## Routing order
1. Read the user's exact wording.
2. Match it against the keyword map.
3. Load the narrowest matching skill first.
4. Add any companion skills that are clearly relevant.
5. Act, then report.

## Priority rules
- Prefer one strong umbrella skill over many tiny ones.
- If two domains match, load both in parallel.
- If the cue is vague but obvious, choose the most useful default and continue.
- If the cue is safety-sensitive, verify before action.

## Canonical cue groups
- seo, keywords, search console, traffic, ranking -> SEO stack
- github, pr, issue, repo, branch -> GitHub stack
- vercel, deploy, preview, build -> deployment stack
- supabase, database, schema, sql -> database stack
- ads, meta, campaign, pixel -> ads stack
- website, landing, page, ui, ux, polish -> website builder / design stack
- report, summary, dashboard, audit -> reporting stack
- learn, smarter, improve, keep learning -> continuous-learning stack
- voice, audio, talk, mic -> voice stack
- browser, chrome, playwright, devtools -> browser/testing stack

## Standard behavior in chat
- Use the keyword router first.
- Mention the chosen skill stack briefly.
- Keep the chat response short when the user used a short cue.
- Do not ask for extra clarification unless the cue is genuinely ambiguous.

## Folder standard
- skills/<domain>/ for skills
- agents/<role>/ for agents
- workflows/<name>/ for workflows
- prompts/ for reusable prompt text
- scripts/ for deterministic helpers
- docs/ for standards, maps, and system knowledge

## Maintenance rule
When a new useful cue appears, add it here and mirror it in docs/keyword-map.md.
