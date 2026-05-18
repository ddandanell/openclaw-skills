# Contributing to OpenClaw Skills

Thank you for your interest in contributing to the OpenClaw Skills collection!

## Adding a New Skill

1. **Create a directory** with a descriptive kebab-case name:
   ```bash
   mkdir -p your-skill-name
   ```

2. **Add SKILL.md** following this template:
   ```markdown
   # Your Skill Name
   
   Brief description of what this skill does and when to use it.
   
   ## When to Activate
   
   - Trigger condition 1
   - Trigger condition 2
   - User says "keyword"
   
   ## Implementation
   
   Detailed instructions, examples, best practices...
   
   ## Related Skills
   
   - skill-name-1
   - skill-name-2
   ```

3. **Update INDEX.md** by adding your skill under the appropriate category

4. **Test** the skill with an AI agent to ensure it works as expected

## Skill Quality Standards

✅ **Good skills:**
- Are focused on one clear purpose
- Include specific triggers/activation conditions
- Provide concrete examples
- Reference related skills
- Are well-documented

❌ **Avoid:**
- Generic advice without actionable steps
- Overly broad scope (split into multiple skills)
- Missing examples
- Unclear activation triggers

## Directory Structure

```
openclaw-skills/
├── README.md                 # Main overview
├── INDEX.md                  # Categorized listing
├── CONTRIBUTING.md          # This file
├── skill-name-1/
│   └── SKILL.md             # Skill definition
├── skill-name-2/
│   └── SKILL.md
...
```

## Categories

When adding to INDEX.md, use these categories:
- SEO & Content
- Development Patterns
- Testing & Quality
- Agent & Automation
- Operations
- Security
- AI & Media
- Business Operations
- Other Skills

## Questions?

Open an issue or reach out to @ddandanell
