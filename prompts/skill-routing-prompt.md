# Skill Routing Prompt

Use this prompt when a user gives a short cue and expects the correct skill immediately.

## Instructions
- Interpret the cue literally.
- Map it to the canonical skill stack.
- Load the skill before answering.
- If multiple skills fit, load the full stack.
- If the user says "learn", "smarter", or "keep learning", load the continuous-learning stack.
- If the user says "seo", "keywords", or "search console", load the SEO stack.
- If the user says "github" or "repo", load the GitHub stack.
- If the user says "voice" or "mic", load the voice stack.

## Output style
- Short acknowledgement.
- Immediate action.
- Minimal explanation unless asked.
