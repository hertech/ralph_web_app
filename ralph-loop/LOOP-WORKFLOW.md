# Loop-Based Development Workflow

A loop-based workflow for autonomous development, implemented as bash or Python scripting. The workflow orchestrates a continuous cycle of planning, implementation, review, and merging.

## Overview

```
┌──────────────────────────────────────────────────────────────┐
│                  ORCHESTRATOR (Loop)                         │
├──────────────────────────────────────────────────────────────┤
│ 1. PLANNER  → Analyze issues, build plan                     │
│ 2. RALPH    → Implement code, run tests, commit              │
│ 3. REVIEWER → Review code, add tests, approve                │
│ 4. MERGER   → Merge branches, close issues                   │
│                                                              │
│ Repeat from step 1...                                        │
└──────────────────────────────────────────────────────────────┘
```

## Agent Roles

| Role | File | Purpose |
|------|------|---------|
| **Planner** | [`agents/planner.md`](./agents/planner.md) | Analyzes issues, builds dependency graph, creates plan |
| **Ralph** | [`agents/ralph.md`](./agents/ralph.md) | Implements code using RGR, runs tests, commits |
| **Reviewer** | [`agents/reviewer.md`](./agents/reviewer.md) | Reviews code, stress-tests edge cases, approves |
| **Merger** | [`agents/merger.md`](./agents/merger.md) | Merges branches, resolves conflicts, closes issues |

## Implementation Options

### Bash Script (`loop-workflow.sh`)
- Uses `curl` for API interactions
- Uses `jq` for JSON parsing
- Chains shell commands for each phase
- Uses `git` for version control

### Python Script (`loop_workflow.py`)
- Uses `requests` for API interactions
- Built-in `json` module
- `subprocess` for git commands
- Better error handling and data structures

## Configuration

```bash
# Repository settings
REPO_TYPE=github          # github, azure-devops, gitlab
ISSUE_SOURCE=markdown     # markdown, api

# API tokens (for production)
GITHUB_TOKEN=your_token
AZURE_DEVOPS_TOKEN=your_token
GITLAB_TOKEN=your_token

# Workflow settings
WORKFLOW_INTERVAL=300     # seconds between loops
MAX_ISSUES_PER_LOOP=1
DEBUG=false
```

## Issue Handling

| Environment | Source |
|-------------|--------|
| Development | Markdown files in repository |
| Production (GitHub) | GitHub REST API |
| Production (Azure DevOps) | Azure DevOps REST API |
| Production (GitLab) | GitLab REST API |

## Loop Workflow

```
begin loop:
    1. PLANNER: Read issues, build dependency graph, assign branches
    2. RALPH: Implement issue, write tests, commit with RALPH: prefix
    3. REVIEWER: Review code, stress-test, approve or request changes
    4. MERGER: Merge branch, resolve conflicts if needed, close issue
end loop
```

## Integration with Existing Tools

- **Ralph agent** (`agents/ralph.md`) - Can be used as the implementer
- **Sandcastle** (`.sandcastle/main.ts`) - TypeScript alternative with parallel execution
- **GitHub Actions** - Can trigger the loop on events
- **Project boards** - Uses issues for task tracking

## Safety Considerations

1. **Dry run mode**: Implementer should have a dry-run option
2. **Code review**: Require at least one human review before merge
3. **Tests**: All changes must pass tests before merging
4. **Backup**: Ensure backup before destructive operations
5. **Rate limiting**: Respect API rate limits
6. **Logging**: Comprehensive logging for debugging