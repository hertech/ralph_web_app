#!/bin/bash

# Reviewer Agent - Reviews code on a branch
# Usage: ./reviewer.sh BRANCH ISSUE_NUMBER

set -euo pipefail

BRANCH="$1"
ISSUE_NUMBER="$2"

echo "Reviewing branch $BRANCH for issue #$ISSUE_NUMBER"
echo "AI review would go here"