#!/bin/bash

# Ralph Agent - Implements code for an issue
# Usage: ./ralph.sh ISSUE_NUMBER BRANCH

set -euo pipefail

# ISSUE_NUMBER="$1"
# BRANCH="$2"

# # Create branch if needed
# git checkout -b "$BRANCH" 2>/dev/null || git checkout "$BRANCH"

# echo "Implementing issue #$ISSUE_NUMBER on branch $BRANCH"

# Copied from https://www.aihero.dev/tips-for-ai-coding-with-ralph-wiggum
# ralph.sh
# Usage: ./ralph.sh <iterations>

set -e

if [ -z "$1" ]; then
  echo "Usage: $0 <iterations>"
  exit 1
fi

# For each iteration, run Claude Code with the following prompt.
# This prompt is basic, we'll expand it later.
for ((i=1; i<=$1; i++)); do
  result=$(cline \
"@some-plan-file.md @progress.txt \
1. Decide which task to work on next. \
This should be the one YOU decide has the highest priority, \
- not necessarily the first in the list. \
2. Check any feedback loops, such as types and tests. \
3. Append your progress to the progress.txt file. \
4. Make a git commit of that feature. \
ONLY WORK ON A SINGLE FEATURE. \
If, while implementing the feature, you notice that all work \
is complete, output <promise>COMPLETE</promise>. \
")

  echo "$result"

  if [[ "$result" == *"<promise>COMPLETE</promise>"* ]]; then
    echo "PRD complete, exiting."
    exit 0
  fi
done
