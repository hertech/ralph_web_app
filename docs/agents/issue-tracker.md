# Issue Tracker

This repository uses a **local markdown** issue tracker. Issues are stored as markdown files under `.scratch/<feature>/` directories.

## Usage

To create a new issue:
1. Create a directory under `.scratch/<feature-name>/`
2. Add an `issue.md` file with the issue details

To create an issue from a PRD:
1. Create a directory under `.scratch/<feature-name>/`
2. Copy the PRD content to `.scratch/<feature-name>/issue.md`

The `to-issues`, `triage`, and `to-prd` skills will read from and write to this location.