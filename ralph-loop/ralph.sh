#!/bin/bash

# Ralph Agent - Implements code for an issue
# Usage: ./ralph.sh ISSUE_NUMBER BRANCH

set -euo pipefail

SCRIPT_DIR="$(dirname -- "${BASH_SOURCE[0]:-$0}")"
FULL_PATH="$(cd -- ${SCRIPT_DIR} && pwd)"
PARENT_DIR="$(dirname -- "${FULL_PATH}")"
PROJECT_ROOT="$(cd -- "${PARENT_DIR}" && pwd)"

# ISSUE_NUMBER="$1"
# BRANCH="$2"

# # Create branch if needed
# git checkout -b "$BRANCH" 2>/dev/null || git checkout "$BRANCH"

# echo "Implementing issue #$ISSUE_NUMBER on branch $BRANCH"

# Copied from https://www.aihero.dev/tips-for-ai-coding-with-ralph-wiggum
# ralph.sh
# Usage: ./ralph.sh <iterations>

set -e

if [[ $# -lt 1 ]] || [[ -z "$1" ]]; then
  echo "Usage: $0 <iterations>"
  exit 1
fi
echo "Working dir: ${PROJECT_ROOT}"
echo "Starting loop. Max. iterations: $1"

# For each iteration, run Claude Code with the following prompt.
# This prompt is basic, we'll expand it later.
for ((i=1; i<=$1; i++)); do
echo "Start loop $i..."
result=$(cline -v -c "${PROJECT_ROOT}" \
"@ralph-loop/ralph.md")

  echo "$result"
  if [[ "$result" == *"<task>COMPLETE</task>"* ]]; then
    echo "Task complete. Next agent."
    continue
  fi

  if [[ "$result" == *"<promise>COMPLETE</promise>"* ]]; then
    echo "PRD complete, exiting."
    exit 0
  fi
done
