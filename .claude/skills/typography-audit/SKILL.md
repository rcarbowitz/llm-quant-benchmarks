---
name: typography-audit
description: Full-site typography audit against Butterick's Practical Typography. Orchestrates composition, formatting, and layout checks with unified scoring. Use for comprehensive pre-launch or periodic quality reviews.
---

# Typography Audit - Full Site Review

Orchestrates a comprehensive typography review by running all three specialized Butterick audits and producing a unified report with aggregate scoring. Designed for pre-launch reviews, periodic quality checks, and style-guide compliance validation.

## When to Use

- Pre-launch site review for typographic quality
- Periodic quality audit on an existing site
- After major redesign or CSS refactoring
- When establishing baseline typographic quality for a project
- Comprehensive review requested without specifying a category

## Invocation

```
/typography-audit <root-path>
```

**Examples:**
```bash
/typography-audit src/
/typography-audit templates/nextjs-static/src/
/typography-audit .
```

## Audit Process

### Phase 1: File Discovery

Identify all files relevant to typography review:

```
CSS / Styling:     **/*.css, **/*.scss, tailwind.config.*, **/*.styled.*
Components:        **/*.tsx, **/*.jsx (scan for inline styles, className, content strings)
Content:           **/*.mdx, **/*.md, content/**/*
Layout:            **/layout.*, **/page.*, **/template.*
Configuration:     tailwind.config.*, postcss.config.*, next.config.*
```

### Phase 2: Run Three Sub-Audits

Execute each specialized audit against the discovered files:

#### 2a. Composition Audit (`/typography-composition`)
Checks character-level correctness:
- Curly vs straight quotes in content
- Proper dash usage (hyphen / en dash / em dash)
- Ellipsis characters, apostrophe direction
- Sentence spacing (single space only)
- Nonbreaking spaces for related elements
- Trademark/copyright symbol usage
- Foot/inch mark correctness

#### 2b. Formatting Audit (`/typography-formatting`)
Checks text styling and emphasis:
- Bold/italic usage (never combined)
- Underline prohibition
- All caps with required letterspacing
- Small caps authenticity (real vs fake)
- Font size ranges (15–25px web body)
- Heading hierarchy (max 3 levels)
- Kerning enablement
- Color usage (reserve for links)
- Font selection quality
- Font mixing discipline (2 max)

#### 2c. Layout Audit (`/typography-layout`)
Checks spatial relationships:
- Line height (120–145% of size)
- Line length (45–90 characters)
- Content max-width constraints
- Margin generosity and balance
- Paragraph separation method (indent XOR spacing)
- Justified text + hyphenation pairing
- Centered text limitations
- Block quotation formatting
- List and table styling
- Rules/borders restraint
- Responsive line-length compliance

### Phase 3: Aggregate Scoring

Each sub-audit produces a score out of 100. The full audit calculates:

```
Composition Score:  XX/100  (weight: 30%)
Formatting Score:   XX/100  (weight: 35%)
Layout Score:       XX/100  (weight: 35%)
─────────────────────────────
Overall Score:      XX/100
```

**Weights reflect impact:** Formatting and layout carry slightly more weight because they affect every line of text on every page, while composition issues tend to be isolated occurrences.

### Phase 4: Generate Report

## Unified Output Format

```
┌─────────────────────────────────────────────────────────┐
│ BUTTERICK TYPOGRAPHY AUDIT                              │
│ Scope: templates/nextjs-static/src/                     │
│ Files scanned: 34                                       │
│ Date: 2026-02-23                                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ COMPOSITION:  82/100  ██████████████████░░  (7 issues)  │
│ FORMATTING:   71/100  ██████████████░░░░░░  (9 issues)  │
│ LAYOUT:       88/100  █████████████████░░░  (4 issues)  │
│                                                         │
│ OVERALL:      80/100  ████████████████░░░░              │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ CRITICAL ISSUES (must fix before launch):               │
│                                                         │
│ 1. globals.css:8 — Body line-height: 1.1 (below 1.2)   │
│    → Set line-height: 1.4                               │
│                                                         │
│ 2. layout.tsx:34 — No max-width on content container    │
│    → Add max-width: 65ch to article/prose wrapper       │
│                                                         │
│ 3. Hero.tsx:24 — Straight quotes in heading             │
│    → Replace with curly quote entities                  │
│                                                         │
│ 4. globals.css:45 — Underline on .section-title         │
│    → Remove text-decoration: underline                  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ HIGH PRIORITY (should fix):                             │
│                                                         │
│ 5. globals.css:67 — uppercase without letter-spacing    │
│ 6. Blog.tsx:18 — justify without hyphens: auto          │
│ 7. globals.css:12 — font-size: 14px (below 15px min)   │
│ 8. Footer.tsx:31 — Double hyphen as em dash             │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ MEDIUM (recommended):                                   │
│                                                         │
│ 9.  globals.css:3 — Missing font-kerning: normal        │
│ 10. About.tsx:52 — Missing nonbreaking space in ©       │
│ 11. Table.tsx:12 — Full grid borders on data table      │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ ADVISORY (9 additional low-severity items)              │
│ Run individual audits for full low-priority details     │
│                                                         │
├─────────────────────────────────────────────────────────┤
│ QUICK WINS (highest impact, easiest fix):               │
│                                                         │
│ • Add to globals.css body rule:                         │
│   line-height: 1.4;                                     │
│   font-kerning: normal;                                 │
│   text-rendering: optimizeLegibility;                   │
│                                                         │
│ • Add max-width: 65ch to content container              │
│                                                         │
│ • Add letter-spacing: 0.05em alongside every            │
│   text-transform: uppercase declaration                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Pass/Fail Criteria

```
PASS:  Overall ≥ 90 AND no critical issues remaining
GOOD:  Overall ≥ 80 AND ≤ 2 critical issues
NEEDS WORK: Overall 60–79 OR 3+ critical issues
POOR:  Overall < 60
```

## The 26 Rules at a Glance

For quick reference during audits, these are Butterick's 26 key rules:

| # | Rule | Category |
|---|------|----------|
| 1 | Body text determines typographic quality | Layout |
| 2 | Point size: 10–12pt print, 15–25px web | Formatting |
| 3 | Line spacing: 120–145% of point size | Layout |
| 4 | Line length: 45–90 characters | Layout |
| 5 | Use professional fonts | Formatting |
| 6 | Avoid goofy, mono, system fonts (TNR, Arial) | Formatting |
| 7 | Curly quotes, never straight | Composition |
| 8 | Bold/italic: sparingly, never combined | Formatting |
| 9 | Never underline | Formatting |
| 10 | All caps: sub-one-line only | Formatting |
| 11 | Center text sparingly | Layout |
| 12 | Single space between sentences | Composition |
| 13 | No consecutive whitespace characters | Composition |
| 14 | Only real small caps | Formatting |
| 15 | Letterspace caps and small caps (5–12%) | Formatting |
| 16 | Always enable kerning | Formatting |
| 17 | First-line indent XOR paragraph spacing | Layout |
| 18 | Hyphenate justified text | Layout |
| 19 | Proper hyphens, en dashes, em dashes | Composition |
| 20 | Ampersands: proper names only | Composition |
| 21 | Real trademark/copyright symbols | Composition |
| 22 | Max one exclamation point per document | Composition |
| 23 | Nonbreaking spaces after marks/symbols | Composition |
| 24 | Real ellipsis character | Composition |
| 25 | Apostrophes point downward | Composition |
| 26 | Straight foot/inch marks, curly quotes | Composition |

## Detailed Rule Reference

Full compressed rules with implementation details are available at:
`.claude/skills/typography-audit/references/butterick-rules.md`

## Integration Notes

- Orchestrates `/typography-composition`, `/typography-formatting`, `/typography-layout`
- Each sub-skill can be invoked independently for targeted reviews
- Source: Butterick's Practical Typography (https://practicaltypography.com)
- Pair with `/latex-validate` for print/PDF document reviews
- Log results to `journal.md` when used as part of a pre-launch checklist

## Workflow Examples

### Pre-launch audit
```bash
/typography-audit src/
# Review report → fix critical issues → re-run
/typography-audit src/   # verify score improved
```

### Targeted follow-up
```bash
# Full audit flagged composition issues in blog content
/typography-composition src/app/blog/

# Full audit flagged layout issues in CSS
/typography-layout src/app/globals.css
```

### Component-level check
```bash
# New component created — quick formatting review
/typography-formatting src/components/sections/Pricing.tsx
```
