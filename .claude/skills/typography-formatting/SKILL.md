---
name: typography-formatting
description: Audit text formatting for Butterick's typography rules - bold/italic usage, font choices, headings, caps, letterspacing, kerning, color, and emphasis. Use when reviewing CSS/component styling.
---

# Typography Formatting Audit

Reviews text formatting and styling against Butterick's Practical Typography rules. Focuses on how text is styled: emphasis methods, font selection, heading hierarchy, size, spacing between characters, and color usage.

## When to Use

- Reviewing CSS/Tailwind/styled-components for typographic formatting
- Auditing heading hierarchy and emphasis patterns across a site
- Checking font selections and size scales
- Reviewing color choices for text legibility and proper emphasis

## Invocation

```
/typography-formatting <file-or-directory-path>
```

**Examples:**
```bash
/typography-formatting src/app/globals.css
/typography-formatting src/components/
/typography-formatting tailwind.config.ts
```

## Audit Checklist

### 1. Bold & Italic Usage (High)
**Rule:** Mutually exclusive — never combine. Use sparingly.

**Check for:**
- CSS combining `font-weight: bold` with `font-style: italic` on same element
- Tailwind classes combining `font-bold` + `italic`
- Entire paragraphs wrapped in `<strong>` or `<b>` tags
- Italic applied to sans-serif body text (insufficient visual distinction)
- Common foreign words italicized unnecessarily (café, résumé, naïve)

**Acceptable:** Italic on serif fonts for gentle emphasis. Bold on any font for strong emphasis.

### 2. Underlining (Critical)
**Rule:** Never underline text. Period.

**Check for:**
- `text-decoration: underline` on non-link elements
- Tailwind `underline` class on headings, labels, or body text
- `<u>` tags in content
- Underline combined with bold or other emphasis

**Exception:** Hyperlinks may use underline, though the trend favors removing it.

### 3. All Caps (High)
**Rule:** Acceptable only for text shorter than one line. Always add letterspacing.

**Check for:**
- `text-transform: uppercase` on paragraphs or multi-line content
- Tailwind `uppercase` without corresponding `tracking-wide` or `tracking-wider`
- Caps used on elements that could contain long text (dynamic content)
- All-caps paragraphs used for "emphasis" (counterproductive)

**Required companion:** Every `uppercase` declaration needs `letter-spacing: 0.05em–0.12em`.

### 4. Small Caps (Medium)
**Rule:** Only use real small caps; never fake them.

**Check for:**
- `font-variant: small-caps` without confirming the font supports OpenType `smcp`
- Manual small-caps via reduced `font-size` + `text-transform: uppercase` (fake)
- Missing letterspacing alongside small-caps usage

**Proper implementation:**
```css
/* Correct — uses real OpenType small caps */
font-variant-caps: small-caps;
font-feature-settings: "smcp";
letter-spacing: 0.05em;
```

### 5. Point Size / Font Size (High)
**Rule:** Web body text should be 15–25 px. Use smallest visible increments for emphasis.

**Check for:**
- Body text below 15px or above 25px
- Base font size set to browser default 16px without evaluation
- Heading sizes jumping too aggressively (e.g., body 16px → h2 32px)
- Recommended: try half-step increments (16 → 18 rather than 16 → 24)
- Business card / small-print elements below 10px (may be too small for screen)

**Size progression guidance:**
```
body:  16px (1rem)
h3:    17–18px (subtle lift)
h2:    19–21px (clear distinction)
h1:    22–26px (page-level heading)
```
Adjust per font — visual appearance matters more than numbers.

### 6. Heading Hierarchy (High)
**Rule:** Maximum 3 levels (2 is better). Spacing above/below is preferred emphasis.

**Check for:**
- More than 3 heading levels in active use (h1–h6 all styled distinctly)
- Headings using all caps, underlining, or centered alignment
- Bold + italic combined on headings
- Missing `margin-top` / `margin-bottom` or `padding` on headings (spacing is the best emphasis)
- Hyphenation enabled on headings (should be suppressed)

**Recommended heading styling:**
```css
h1, h2, h3 {
  hyphens: none;          /* suppress heading hyphenation */
  page-break-after: avoid; /* keep with following content */
}
```

### 7. Letterspacing / Tracking (Medium)
**Rule:** 5–12% extra space with caps and small caps. Never letterspace lowercase body text.

**Check for:**
- `text-transform: uppercase` without `letter-spacing` (missing companion)
- Negative letter-spacing on body text (almost always harmful)
- Letter-spacing on lowercase body text (unnecessary unless below 9px or display size)
- Excessive spacing where gaps could fit additional letters

**Values:**
```css
/* Caps/small caps range */
letter-spacing: 0.05em;  /* minimum */
letter-spacing: 0.12em;  /* maximum */

/* Tailwind equivalents */
tracking-wide:   0.025em  /* below minimum — may be insufficient */
tracking-wider:  0.05em   /* acceptable lower bound */
tracking-widest: 0.1em    /* good middle value */
```

### 8. Kerning (Medium)
**Rule:** Always enable kerning.

**Check for:**
- Missing `text-rendering: optimizeLegibility` on body text
- Missing `font-kerning: normal` in global styles
- `font-kerning: none` anywhere (explicitly disabling)

**Recommended global setting:**
```css
body {
  font-kerning: normal;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
}
```

### 9. Color (High)
**Rule:** Reserve color for links. Dark gray can outperform pure black on screens.

**Check for:**
- Colored text on non-link elements used as "emphasis" (confuses clickability)
- Body text in pure black (`#000000`) where dark gray (`#1a1a1a`–`#333333`) may read better
- Colored text on colored backgrounds (rarely works)
- Multiple contrasting text colors competing for attention
- Insufficient contrast ratio (WCAG AA minimum 4.5:1 for body text)

**Guidance:**
```css
/* Preferred body text range for screens */
color: #1a1a1a; /* or #222, #2d2d2d, #333 */

/* Reserve distinctive color for links only */
a { color: #0066cc; }
```

### 10. Font Selection (High)
**Rule:** Invest in professional fonts. Avoid system defaults and goofy fonts.

**Check for:**
- Times New Roman or Arial as primary fonts (marks of indifference)
- Novelty, script, handwriting, or circus fonts in professional context
- Monospaced fonts used for body text (only acceptable for code)
- Font stacks with no professional web font, relying solely on system fallbacks
- More than 2 font families in use (3+ almost never works)

**Recommended approach:**
```css
/* Professional font with system fallback */
font-family: 'Inter', 'Helvetica Neue', system-ui, sans-serif;

/* Code blocks only */
code, pre {
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
}
```

### 11. Font Mixing (Low)
**Rule:** Each font needs a consistent, distinct role. Serif + serif pairing works.

**Check for:**
- More than 2 font families active simultaneously
- Fonts switching mid-paragraph
- No clear role distinction between fonts (both used interchangeably)
- High-contrast pairing assumed necessary (lower contrast often works better)

## Output Format

```
TYPOGRAPHY FORMATTING AUDIT
Scope: src/app/globals.css + 12 components

Issues Found: 9

CRITICAL:
  globals.css:45 — Underline on heading class
    .section-title { text-decoration: underline } → Remove underline entirely

HIGH:
  globals.css:12 — Body text below minimum size
    font-size: 14px → Increase to 16px minimum
  Hero.tsx:28 — Bold + italic combined
    className="font-bold italic" → Choose one emphasis method
  globals.css:67 — Uppercase without letterspacing
    text-transform: uppercase → Add letter-spacing: 0.05em

MEDIUM:
  globals.css:3 — Kerning not enabled globally
    Missing font-kerning: normal on body
  About.tsx:15 — Small caps via font-size reduction (fake)
    Styled via fontSize: '0.8em' + uppercase → Use font-variant-caps: small-caps

LOW:
  layout.tsx:8 — Three font families loaded
    Consider reducing to 2 maximum

Score: 68/100 — 6 fixes required for passing grade
```

## Severity Levels

| Severity | Description | Auto-fixable |
|----------|-------------|-------------|
| Critical | Underlined text, egregious font misuse | Usually yes |
| High | Size violations, missing letterspacing, bold+italic | Yes |
| Medium | Missing kerning, fake small caps | Yes |
| Low | Font mixing preferences, color fine-tuning | Needs author |

## Integration Notes

- Part of the Butterick Typography skill suite
- Combine with `/typography-composition` for character-level checks
- Combine with `/typography-layout` for spacing and structure checks
- Use `/typography-audit` to run all three together
- Source: Butterick's Practical Typography (https://practicaltypography.com)
