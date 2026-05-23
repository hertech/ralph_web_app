# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## Command Safety Rules

**CRITICAL: Never execute destructive commands like `rm -rf`, `rm -f`, or `rm -r`.**

### Why This Rule Exists
- Accidental deletion of critical files or directories
- Permanent data loss with no recovery
- Unintended deletion when paths are misconfigured

### Safe File Removal Methods

Files must be removed by:

1. **Not committing in the first place** - Use `.gitignore` to exclude unwanted files
2. **Resetting** - `git reset` to revert files to previous committed state
3. **Reverting** - `git revert <commit>` to safely undo a commit

### Python/Pip Rules

- **Never install Python packages globally** - Always use a virtual environment (`python -m venv venv`)
- **Prefer sandboxed/containerized execution** - Use Docker, Poetry, or venv for isolation

See `docs/COMMAND_RULES.md` for full details.

---


## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## Session State & Context

**First thing to check when opening this project:** `.scratch/STATE.md`

This file tracks:
- Current issue being worked on
- Progress within that issue
- Verification status (tests passing, committed, PR created)

When resuming work, always:
1. Read `.scratch/STATE.md` for current context
2. Read the current issue file (`.scratch/<feature>/issue.md`)
3. Continue from the last incomplete task

### Issue tracker

This repository uses a local markdown issue tracker. Issues are stored as markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The skills use these five triage labels: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

This is a single-context repository with `CONTEXT.md` and `docs/adr/` at the root. See `docs/agents/domain.md`.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

# Implementation Workflow

## Issue-Driven Development

Implementation follows a strict issue-driven workflow:

1. **Pick the next issue** from the issue tracker (`.scratch/<feature>/`)
2. **Implement in TDD mode** - red/green/refactor loop
3. **Commit when passing** - issue implementation must be committed
4. **Create PR** - if a repository exists, create a pull request
5. **Only then move to next issue** - never skip ahead

## TDD Implementation

Keep unit tests in `app/tests`. Use unittest for Python.
Create tests in their own file instead of multiple classes in one file.

### Vertical Slices Only
- Write ONE test → implement just enough to pass → commit
- Write ONE test → implement just enough to pass → commit
- Repeat until feature is complete

DO NOT write all tests first, then all implementation (horizontal slicing).

### Success Criteria
- Test fails (RED) → implement → test passes (GREEN) → commit
- If test doesn't fail initially, investigate before proceeding
- If implementation breaks other tests, fix implementation, don't modify tests

### Verification Checklist
- [ ] Test written and fails as expected
- [ ] Implementation makes test pass
- [ ] All existing tests still pass
- [ ] Code committed with descriptive message
- [ ] PR created (if repo exists) and linked to issue
- [ ] Issue closed before moving to next one
