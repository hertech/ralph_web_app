#!/bin/bash

# Loop-Based Development Workflow Orchestrator

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Step 1: Planner - get issues
echo "=== PLANNER ==="
bash "$SCRIPT_DIR/planner.sh"

# Step 2-4: Process each slice (1-7)
for i in 1 2 3 4 5 6 7; do
    branch="sandcastle/issue-$i-$(echo "Slice $i" | tr ' ' '-' | tr '[:upper:]' '[:lower:]')"
    
    echo "=== RALPH (Issue #$i) ==="
    bash "$SCRIPT_DIR/ralph.sh" "$i" "$branch"
    
    echo "=== REVIEWER (Issue #$i) ==="
    bash "$SCRIPT_DIR/reviewer.sh" "$branch" "$i"
    
    echo "=== MERGER ==="
    bash "$SCRIPT_DIR/merger.sh" "$branch"
done