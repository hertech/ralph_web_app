# Ralph (Implementer) Agent

**Purpose**: Execute the implementation plan by writing code and running tests.

**Inputs**:
- Implementation plan from planner
- Current codebase state
- Test suite

**Outputs**:
- Committed code changes
- Test results
- Build artifacts (if applicable)

**Key Responsibilities**:
- Read implementation plan
- Write/modify code files
- Run existing tests
- Create new tests if needed
- Ensure build passes
- Commit changes with descriptive message

---

## Prompt

```
# TASK

Read `progress.txt` for issue that are not yet fixed. If emtpy create a checklist.

Fix issue {{ISSUE_NUMBER}}-{{ISSUE_TITLE}}

Pull in the issue using `gh issue view`, with comments. If it has a parent PRD, pull that in too.

Only work on the issue specified.

Work on branch {{BRANCH}}. Make commits, run tests, lint and close the issue when done.
Mark the issue as [x] when completed in the `progress.txt`

# CONTEXT

# EXPLORATION

Explore the repo and fill your context window with relevant information that will allow you to complete the task.

Pay extra attention to test files that touch the relevant parts of the code.

# EXECUTION

If applicable, use RGR to complete the task.

1. RED: write one test
2. GREEN: write the implementation to pass that test
3. REPEAT until done
4. REFACTOR the code

# FEEDBACK LOOPS

Before committing, run `npm run typecheck` and `npm run test` to ensure the tests pass.

# COMMIT

Make a git commit. The commit message must:

1. Start with `RALPH:` prefix
2. Include task completed + PRD reference
3. Key decisions made
4. Files changed
5. Blockers or notes for next iteration

Keep it concise.

# THE ISSUE

If the task is not complete, leave a comment on the GitHub issue with what was done.

Do not close the issue - this will be done later.

Once complete, output <promise>COMPLETE</promise> and nothing else. No summary.

# FINAL RULES

ONLY WORK ON A SINGLE TASK.