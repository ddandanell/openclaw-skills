# Safe Terminal Execution Skill
Purpose:
Run terminal commands in a controlled way.
Rules:
1. Understand the goal before executing.
2. Prefer read-only commands first.
3. Never delete, overwrite, or move large folders without explicit confirmation.
4. Never expose API keys, tokens, passwords, or private files.
5. Use git status before changing code.
6. Use backups before risky file edits.
7. After changes, verify with tests, lint, build, or manual checks.
Default command flow:
1. pwd
2. ls
3. git status
4. inspect files
5. make small changes
6. test
7. commit
