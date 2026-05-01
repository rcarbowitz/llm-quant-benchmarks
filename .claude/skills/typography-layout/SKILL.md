---
name: typography-layout
description: Audit page layout for Butterick's typography rules - line spacing, line length, margins, paragraph formatting, lists, tables, alignment, and whitespace. Use when reviewing layout CSS or document structure.
---

# Typography Layout Audit

Reviews page-level layout and spacing against Butterick's Practical Typography rules. Focuses on the spatial relationships between text elements: line height, measure, margins, paragraph separation, alignment, and structural components.

## When to Use

- Reviewing layout CSS for reading comfort and professionalism
- Auditing responsive design breakpoints for line-length compliance
- Checking paragraph formatting, list styling, and table presentation
- Evaluating whitespace balance and content hierarchy

## Invocation

```
/typography-layout <file-or-directory-path>
```

**Examples:**
```bash
/typography-layout src/app/globals.css
/typography-layout src/components/layout/
/typography-layout tailwind.config.ts
```

## Audit Checklist

### 1. Line Spacing / Leading (Critical)
**Rule:** 120–145% of point size for body text.

**Check for:**
- `line-height` below 1.2 or above 1.45 on body text
- `line-height` with units (`line-height: 24px`) instead of unitless values (`line-height: 1.4`)
- Browser default `line-height: normal` (~1.15) left unchanged on body text
- Tailwind `leading-tight` (1.25) may be acceptable; `leading-none` (1.0) never is

**Recommended:**
```css
body { line-height: 1.4; }     /* 140% — comfortable middle ground */
h1, h2, h3 { line-height: 1.2; } /* tighter for headings is acceptable */
```

### 2. Line Length / Measure (Critical)
**Rule:** 45–90 characters per line. Test with 2–3 lowercase alphabets.

**Check for:**
- Content containers wider than ~750px without max-width constraint
- Full-viewport-width text blocks (`width: 100%` without `max-width`)
- Missing `max-width` on article/prose/content containers
- Containers below 45 characters at minimum viewport (narrow mobile)

**Recommended:**
```css
.prose, article, .content {
  max-width: 65ch;  /* ~65 characters — ideal middle ground */
  /* Alternative: max-width: 680px for 16px body text */
}
```

**Tailwind equivalent:**
```html
<article class="max-w-prose"> <!-- 65ch default -->
```

### 3. Page Margins / Content Padding (High)
**Rule:** Generous margins serve line length. Work inward from text, not outward from edges.

**Check for:**
- Body/content padding below 1rem on mobile
- Content touching viewport edges at any breakpoint
- Equal or missing bottom padding (bottom should exceed top by ~15%)
- Asymmetric layouts without sufficient difference (needs 1"+ variance to look intentional)

**Recommended:**
```css
.page-content {
  padding: 2rem 1.5rem 2.5rem;  /* top, sides, bottom (bottom > top) */
}

@media (min-width: 768px) {
  .page-content {
    padding: 3rem 2rem 3.5rem;
  }
}
```

### 4. Paragraph Separation (High)
**Rule:** Use first-line indents OR space between paragraphs — never both.

**Check for:**
- `text-indent` combined with `margin-bottom` on the same paragraph style
- Paragraph spacing achieved via double `<br>` tags or empty `<p>` elements
- Paragraph spacing below 50% of body text size (too subtle)
- Paragraph spacing above 100% of body text size (paragraphs feel disconnected)
- First-line indent on the opening paragraph of a section (unnecessary)

**Recommended — space between (most common for web):**
```css
p { margin-bottom: 1em; }     /* 100% of text size */
p + p { margin-top: 0; }      /* prevent double spacing from collapsing quirks */
```

**Recommended — first-line indent (traditional/literary):**
```css
p + p { text-indent: 1.5em; } /* 1–4x point size; skip first paragraph */
p { margin-bottom: 0; }       /* no spacing when using indents */
```

### 5. Justified Text & Hyphenation (Medium)
**Rule:** Justified text demands hyphenation. Left-align is safer for web.

**Check for:**
- `text-align: justify` without `hyphens: auto` (creates ugly word-spacing gaps)
- Justified text in narrow containers (exacerbates spacing problems)
- Hyphenation enabled on headings (should be suppressed)

**If using justified text:**
```css
.prose {
  text-align: justify;
  hyphens: auto;
  -webkit-hyphens: auto;
}

h1, h2, h3, h4 {
  text-align: left;  /* override justify */
  hyphens: none;     /* suppress heading hyphenation */
}
```

### 6. Centered Text (Medium)
**Rule:** Only for short phrases — titles, labels, single-line headings.

**Check for:**
- `text-align: center` on paragraph text or multi-line content
- Centered text blocks longer than one visual line
- Centered text without hard line-break control (wraps unpredictably on resize)

**Acceptable uses:**
```css
/* These are fine */
.hero-title { text-align: center; }     /* short headline */
.card-label { text-align: center; }     /* single-line label */
footer .copyright { text-align: center; } /* short footer line */

/* This is problematic */
.article-body { text-align: center; }   /* never center prose */
```

### 7. Block Quotations (Medium)
**Rule:** Reduce size slightly, indent left, omit quotation marks.

**Check for:**
- `<blockquote>` without left indentation or padding
- Block quotes at the same font size as body text (should be slightly smaller)
- Quotation marks wrapping block-quoted content (redundant with indent)
- Insufficient visual distinction from surrounding body text

**Recommended:**
```css
blockquote {
  font-size: 0.95em;
  line-height: 1.35;
  padding-left: 1.5em;
  border-left: 3px solid #ddd;  /* optional visual cue */
  margin: 1.5em 0;
  color: #444;
}
```

### 8. Lists (Medium)
**Rule:** Use semantic list elements. Bullets should be noticeable but not oversized.

**Check for:**
- Manual list formatting (hyphens or asterisks instead of `<ul>/<ol>`)
- Custom bullet styles that are too large or too ornate
- Asterisks (*) used as bullets (too small, too high)
- Missing indentation distinguishing list items from body text
- Inconsistent spacing between list items

**Recommended:**
```css
ul, ol {
  padding-left: 1.5em;
  margin: 1em 0;
}

li {
  margin-bottom: 0.35em;
}

/* Subtle hollow bullet */
ul { list-style-type: circle; }
```

### 9. Tables (Medium)
**Rule:** Remove default borders; increase cell padding for legibility.

**Check for:**
- Full grid borders on every cell (cluttered, especially with many small cells)
- Default/tight cell padding (word-processor defaults are too small)
- Missing horizontal rules separating header from body
- No `font-variant-numeric: tabular-nums` on numeric columns

**Recommended:**
```css
table {
  border-collapse: collapse;
  width: 100%;
}

th, td {
  padding: 0.6em 0.8em;  /* generous internal spacing */
  text-align: left;
}

thead th {
  border-bottom: 2px solid #333;
}

tbody tr {
  border-bottom: 1px solid #eee;  /* subtle row separation */
}

/* Numeric columns */
td.numeric {
  font-variant-numeric: tabular-nums;
  text-align: right;
}
```

### 10. Rules & Borders (Low)
**Rule:** Use sparingly. 0.5–1 pt thickness. Single solid lines only.

**Check for:**
- Decorative borders thicker than 2px
- Patterned borders (dotted, dashed, double) used decoratively
- Borders constructed from repeated characters (`---`, `===`, `***`)
- Horizontal rules (`<hr>`) positioned below headings (should go above, separating sections)

**Recommended:**
```css
hr {
  border: none;
  border-top: 1px solid #ddd;
  margin: 2em 0;
}
```

### 11. Whitespace Balance (Low)
**Rule:** Don't fear white space. Work outward from content.

**Check for:**
- Cramped layouts with insufficient breathing room between sections
- Content pushed to fill every available pixel
- Section spacing inconsistency (some gaps large, others tight)
- Decorative elements filling white space unnecessarily

**Guidance:** Consistent, generous spacing between sections is more professional than dense packing. The page should feel open, not claustrophobic.

### 12. Responsive Considerations (Advisory)
**Rule:** Line length must stay in range (45–90 chars) at every breakpoint.

**Check for:**
- Desktop: content wider than 65–75ch without max-width
- Tablet: content approaching 90+ characters per line in landscape
- Mobile: content squeezed below 45 characters; padding consuming too much width
- Font-size adjustments at breakpoints that push line counts out of range

## Output Format

```
TYPOGRAPHY LAYOUT AUDIT
Scope: src/app/globals.css + layout components

Issues Found: 8

CRITICAL:
  globals.css:8 — Line height below minimum
    body { line-height: 1.1 } → line-height: 1.4
  layout.tsx:34 — No max-width on content container
    <main className="px-4"> → Add max-w-prose or max-width: 65ch

HIGH:
  globals.css:22 — Indents AND spacing used together
    p { text-indent: 1em; margin-bottom: 1em } → Choose one method
  Blog.tsx:18 — Justified text without hyphenation
    text-align: justify → Add hyphens: auto or switch to text-align: left

MEDIUM:
  globals.css:40 — Blockquote same size as body
    blockquote { } → Add font-size: 0.95em + padding-left: 1.5em
  Table.tsx:12 — Full grid borders on data table
    border: 1px solid → Remove cell borders; keep header bottom border

LOW:
  globals.css:55 — HR below heading instead of above
    Move hr placement before heading, not after
  Footer.tsx:8 — Centered multi-line paragraph
    text-align: center on 3-line block → Left-align or restructure

Score: 71/100 — 4 fixes required for passing grade
```

## Severity Levels

| Severity | Description | Auto-fixable |
|----------|-------------|-------------|
| Critical | Line height/length violations, missing constraints | Usually yes |
| High | Double paragraph separation, justify without hyphens | Yes |
| Medium | Blockquote styling, table borders, list formatting | Yes |
| Low | Whitespace balance, rule placement, style preferences | Needs author |

## Integration Notes

- Part of the Butterick Typography skill suite
- Combine with `/typography-composition` for character-level checks
- Combine with `/typography-formatting` for text styling checks
- Use `/typography-audit` to run all three together
- Source: Butterick's Practical Typography (https://practicaltypography.com)
