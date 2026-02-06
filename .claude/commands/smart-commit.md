---
description: Analyze changes and create focused commits grouped by context
---

# Smart Commit

Analyze all staged and unstaged changes, then create logically grouped commits with proper conventional commit messages.

## Process

1. **Analyze Changes**: Run `git status` and `git diff` to understand all modifications
2. **Group by Context**: Cluster related files by:
   - Feature/module they belong to
   - Type of change (new feature, bugfix, refactor, docs, tests, config)
   - Logical dependency (files that work together)
3. **Create Commits**: For each group:
   - Stage only the related files
   - Write a conventional commit message following this format:
     ```
     <type>(<scope>): <short description>

     <optional body explaining what and why>
     ```
   - Types: feat, fix, refactor, docs, test, chore, style, perf
   - Scope: the module/feature affected

## Rules

- Never mix unrelated changes in a single commit
- Each commit should be atomic and independently meaningful
- Prefer smaller, focused commits over large bundled ones
- If a single file contains multiple unrelated changes, note this to the user
- Always show the proposed groupings before committing
- Ask for confirmation before creating commits

## Example Groupings

- `src/auth/login.ts` + `src/auth/session.ts` → feat(auth): implement session management
- `README.md` + `docs/setup.md` → docs: update installation instructions
- `tests/api.test.ts` + `src/api/handler.ts` → fix(api): handle null response edge case

Begin by running git status to see what changes exist.
