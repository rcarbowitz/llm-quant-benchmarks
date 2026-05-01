---
name: bug-report
description: Capture bugs from conversational QA sessions into structured YAML files organized by customer, environment, and date. Use when the user reports bugs during testing or invokes /bug-report to start a QA session.
---

# Bug Report - Conversational QA Capture

## When to Use This Skill

Use this skill when:
- User invokes `/bug-report` to start or continue a QA session
- User describes bugs they found while testing a customer's product
- User wants to add bugs to an existing day's report file
- User asks to review, edit, or finalize a bug report YAML

## Session Initialization

When invoked, determine the session parameters from arguments or by asking:

1. **Customer name** (required): lowercase folder name, e.g. `adrata`
2. **Environment** (default: `local`): `local`, `staging`, `production`
3. **Category** (optional): `ui`, `api`, `cli`, `mcp`, or omit for general
4. **Tester name** (default: `Royce`)

### Argument Parsing

The user may pass arguments in any order:

```
/bug-report adrata                     → customer=adrata, env=local, category=none
/bug-report adrata ui                  → customer=adrata, env=local, category=ui
/bug-report adrata staging api         → customer=adrata, env=staging, category=api
/bug-report adrata local ui JP         → customer=adrata, env=local, category=ui, tester=JP
```

If only `/bug-report` is invoked with no arguments, ask the user which customer this session is for.

## File Paths and Naming

### Directory Structure

```
documents/testing/{customer}/{environment}/
```

Example: `documents/testing/adrata/local/`

### File Naming

```
bugs-{category-}{date}.yml
```

Where:
- `{category-}` is included only if a category was specified (e.g., `ui-`, `api-`)
- `{date}` is today's date in `YYYY-MM-DD` format

Examples:
- `bugs-2026-03-06.yml` (general, no category)
- `bugs-ui-2026-03-06.yml` (UI category)
- `bugs-api-2026-03-06.yml` (API category)

### ID Prefix Convention

Derive the bug ID prefix from the customer name and optional category:

| Customer | Category | Prefix | Example |
|----------|----------|--------|---------|
| adrata   | (none)   | ADR-   | ADR-001 |
| adrata   | ui       | UI-    | UI-001  |
| adrata   | api      | API-   | API-001 |
| other    | (none)   | OTH-   | OTH-001 |

For new customers, use the first 3 uppercase letters unless the category itself is the more natural prefix (UI, API, CLI, MCP).

When a category is specified, use the category as the prefix. When no category is specified, use the customer abbreviation.

## Bug ID Sequencing

Before writing a new bug, check the target YAML file:

1. If the file exists, read it and find the highest existing bug ID number
2. Increment by 1 for the next bug
3. If no file exists, start at 001

Always zero-pad to 3 digits: `001`, `002`, ... `099`, `100`.

## YAML Schema

### File Header (written once when creating a new file)

```yaml
# {Customer Name} Bug Report - {Environment} Environment{" - " + Category if present}
# Date: {YYYY-MM-DD}
# Tester: {Tester Name}

metadata:
  customer_name: {Customer Display Name}
  project_name: {Customer Display Name} Platform Testing
  environment: {environment}
  dispatch_date: "{YYYY-MM-DD}"
  tester: {Tester Name}

bugs:
```

### Bug Entry

```yaml
  - id: {PREFIX}-{NNN}
    title: {concise title, max ~80 chars}
    severity: {HIGH|MEDIUM|LOW}
    component: {Component Name}
    status: open
    description: |
      {2-4 sentence description of the bug}
    steps_to_reproduce: |
      1. {Step 1}
      2. {Step 2}
      3. {Step 3}
      4. {Observe behavior}
    expected_behavior: |
      {What should happen}
    actual_behavior: |
      {What actually happens}
    root_cause: |
      {Best guess at root cause, or "Unknown - requires investigation"}
    resolution: |
      {Suggested fix or investigation steps}
    environment_details:
      platform: Web App
      browser: {browser, default Chrome}
      os: {os, default Linux}
      version: {environment}
```

### Optional Fields

Add these only when the user provides the information:

```yaml
    logs: |
      Console output:
      {paste of console logs}
```

## Conversational Bug Capture

### How to Parse User Input

The user will describe bugs in natural language. Extract structured fields from their description:

**User says:** "The save button on the profile page doesn't work. When I click it nothing happens. Console shows a 404."

**You extract:**
- title: Save button on profile page non-functional
- severity: HIGH (save functionality broken)
- component: Profile
- description: synthesized from their words
- steps: inferred from context
- actual_behavior: button click has no effect, console shows 404
- logs: the 404 mention suggests console output

### Severity Guidelines

| Severity | Criteria |
|----------|----------|
| **HIGH** | Feature broken or inaccessible, data loss, security issue, API returning errors (404/500/HTML-instead-of-JSON) |
| **MEDIUM** | Feature works but with significant UX issues, accessibility failures, inconsistent behavior across pages, dark mode contrast problems |
| **LOW** | Cosmetic issues, minor visual inconsistencies, nice-to-have improvements, alignment or color tweaks |

### After Each Bug

After capturing a bug:
1. Show the user a brief confirmation: the bug ID, title, and severity
2. Ask if they want to adjust anything
3. Prompt for the next bug: "Next bug, or done?"

### Batch Mode

If the user dumps multiple bugs at once (numbered list, or clearly separate issues), capture all of them and present a summary table before writing.

## Writing to File

### New File

If the target YAML file does not exist:
1. Create the directory structure if needed
2. Write the full file with header metadata and the first bug entry

### Appending to Existing File

If the file already exists:
1. Read the existing file to get the current bug count and last ID
2. Append new bug entries to the `bugs:` array
3. Preserve all existing content exactly as written

### YAML Formatting Rules

- Use 2-space indentation throughout
- Use `|` (literal block scalar) for multi-line text fields
- Indent block scalar content by 6 spaces (2 for list item + 4 for field nesting)
- Wrap the dispatch_date value in quotes: `"2026-03-06"`
- Keep environment_details as a nested mapping (no `|`)
- No trailing whitespace on any line

## Session Summary

When the user says "done" or finishes reporting:

1. Display a summary table:

```
| ID      | Title                              | Severity | Component      |
|---------|------------------------------------|----------|----------------|
| UI-001  | Save button non-functional         | HIGH     | Profile        |
| UI-002  | Dark mode contrast issue           | MEDIUM   | Settings       |
```

2. Show the file path where bugs were written
3. Show total count by severity: e.g., "3 HIGH, 5 MEDIUM, 2 LOW"

## IMPORTANT Rules

1. **Never invent bugs**: Only record what the user actually reports
2. **Preserve existing files**: When appending, do not modify or reformat existing entries
3. **Sequential IDs**: Always check the file for the current highest ID before assigning new ones
4. **Consistent YAML**: Follow the exact indentation and formatting of existing bug report files
5. **Ask before assuming**: If severity or component is unclear, ask the user rather than guessing
6. **One bug per entry**: If the user describes multiple issues, split them into separate entries
7. **No em dashes**: Follow project writing style (no `--` or em dashes in prose)
8. **Honest descriptions**: Do not embellish or exaggerate bug impact; describe what was observed

## Integration with SPOQ

- Bug reports live in `documents/testing/{customer}/{environment}/`
- Files follow the `bugs-{category-}{date}.yml` naming convention
- Reports are designed for bulk import into the Pinpoint platform
- Related tools: `documents/testing/adrata/yaml-to-json.py` converts YAML to JSON for API import
