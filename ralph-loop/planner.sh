#!/bin/bash

# Planner Agent - Analyzes issues and creates implementation plan
# Reads issues from .scratch/<feature>/slice-N-*/issue.md files

set -euo pipefail

SCRATCH_DIR=".scratch"

echo "IMPLEMENTATION PLAN"
echo "==================="

for issue_file in "$SCRATCH_DIR"/*/*/issue.md; do
    [[ -f "$issue_file" ]] || continue
    
    title=$(head -1 "$issue_file" | sed 's/^# //')
    dir=$(dirname "$issue_file")
    feature=$(basename "$dir")
    
    num=0
    if [[ "$feature" =~ ^slice-([0-9]+) ]]; then
        num="${BASH_REMATCH[1]}"
    fi
    
    branch="sandcastle/issue-$num-$(echo "$title" | tr ' ' '-' | tr '[:upper:]' '[:lower:]')"
    
    echo "Issue #$num: $title"
    echo "  Branch: $branch"
    echo ""
done