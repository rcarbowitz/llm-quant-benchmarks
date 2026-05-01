---
name: typography-composition
description: Audit text composition for Butterick's typography rules - quotes, dashes, punctuation, spacing characters, and special symbols. Use when reviewing content markup or copy for typographic correctness.
---

# Typography Composition Audit

Reviews text content against Butterick's Practical Typography rules for type composition. Focuses on character-level correctness: punctuation marks, spacing, dashes, quotes, and special symbols.

## When to Use

- Reviewing HTML/JSX/MDX content for typographic character correctness
- Checking blog posts, landing pages, or marketing copy before publishing
- Auditing CMS-generated content for common typographic errors
- After content migration or import from external sources

## Invocation

```
/typography-composition <file-or-directory-path>
```

**Examples:**
```bash
/typography-composition src/app/blog/
/typography-composition src/components/sections/Hero.tsx
/typography-composition content/posts/my-article.mdx
```

## Audit Checklist

### 1. Curly Quotes (Critical)
**Rule:** Always use curly quotes (" " ' ') — straight quotes must never appear in rendered text.

**Check for:**
- Straight double quotes (`"`) in prose content (not JSX attributes or code)
- Straight single quotes (`'`) in prose content (not JS strings or contractions in code)
- Missing HTML entities: should be `&ldquo;` `&rdquo;` `&lsquo;` `&rsquo;`

**Automated scan pattern:**
```
# Find straight quotes in content strings (exclude JSX attributes and imports)
grep -n '"[A-Z]' -- content files  # Potential straight-quote opening
```

**Fix:** Replace with proper curly entities or use a smartquotes library/plugin.

### 2. Apostrophes (High)
**Rule:** Apostrophes always point downward (closing single curly quote).

**Check for:**
- Word-initial apostrophes rendered as opening quotes ('70s should be '70s)
- Straight apostrophes in contractions (don't vs don't)

**Fix:** Use `&rsquo;` for all apostrophes. For word-initial cases, explicitly insert closing single quote.

### 3. Hyphens vs Dashes (High)
**Rule:** Distinct characters for distinct purposes — never substitute.

| Character | Entity | Use Case |
|-----------|--------|----------|
| Hyphen (-) | `-` | Compound words, phrasal adjectives, line breaks |
| En dash (–) | `&ndash;` | Ranges (1880–1912), word-pair connections |
| Em dash (—) | `&mdash;` | Sentence breaks, parenthetical asides |

**Check for:**
- Double hyphens (`--`) used as em dashes
- Triple hyphens (`---`) in prose content
- Hyphens in numeric ranges ("pages 10-20" should use en dash)
- Hyphens in contrasting word pairs ("east-west divide" should use en dash)

**Fix:** Replace with proper `&ndash;` or `&mdash;` entities.

### 4. Ellipses (Medium)
**Rule:** Use proper ellipsis character, not three periods.

**Check for:**
- Three consecutive periods (`...`) outside of code blocks
- Periods with spaces (`. . .`) attempting to approximate ellipsis

**Fix:** Replace with `&hellip;` (…). Add nonbreaking spaces when text appears on one side only.

### 5. Sentence Spacing (Medium)
**Rule:** One space between sentences, always.

**Check for:**
- Double spaces after periods, question marks, or exclamation points
- Multiple consecutive whitespace characters in prose

**Fix:** Replace double spaces with single spaces.

### 6. Exclamation Points (Low)
**Rule:** Maximum one per document (3+ pages).

**Check for:**
- Multiple exclamation points across a single page/component
- Double/triple exclamation points (!!, !!!)

**Advisory:** Flag for author review rather than auto-fix.

### 7. Nonbreaking Spaces (Medium)
**Rule:** Keep related elements from separating across line breaks.

**Check for missing `&nbsp;` between:**
- Section/paragraph marks and their numbers (§ 12 → §&nbsp;12)
- Abbreviated references and values (Fig. 3 → Fig.&nbsp;3)
- Copyright symbol and year (© 2026 → ©&nbsp;2026)
- Honorifics and names (Dr. Smith → Dr.&nbsp;Smith)
- Numeric measurements (5 ft → 5&nbsp;ft)

### 8. Trademark & Copyright Symbols (Medium)
**Rule:** Use real symbols, never alphabetic substitutions.

**Check for:**
- `(TM)` or `(tm)` instead of `&trade;` (™)
- `(R)` or `(r)` instead of `&reg;` (®)
- `(c)` or `(C)` instead of `&copy;` (©)
- Redundant "Copyright ©" — pick one form

### 9. Foot & Inch Marks (Low)
**Rule:** Use straight marks for measurements, curly quotes for quotations.

**Check for:**
- Curly quotes used for measurements (5″ should use straight `&#34;` or prime marks)
- Straight quotes used for actual quotation content

### 10. Ampersands (Low)
**Rule:** Use sparingly; only in proper names (AT&T) or abbreviations (R&D).

**Check for:**
- `&` or `&amp;` used in running prose where "and" belongs
- Exception: headings, labels, and space-constrained UI elements are more forgiving

## Output Format

```
TYPOGRAPHY COMPOSITION AUDIT
File: src/components/sections/Hero.tsx

Issues Found: 7

CRITICAL (must fix):
  Line 24: Straight double quotes in heading text
    "Welcome to our platform" → "Welcome to our platform"
  Line 31: Double hyphen as em dash
    "we believe -- in quality" → "we believe — in quality"

HIGH (should fix):
  Line 45: Hyphen in numeric range
    "2020-2024" → "2020–2024"
  Line 52: Opening quote used as apostrophe
    "'90s inspired" → "'90s inspired"

MEDIUM (recommended):
  Line 18: Missing nonbreaking space
    "© 2026" → "©&nbsp;2026"
  Line 67: Three periods as ellipsis
    "loading..." → "loading&hellip;"

LOW (advisory):
  Line 38: Ampersand in prose
    "fast & reliable" → "fast and reliable"

Score: 72/100 — 5 fixes required for passing grade
```

## Severity Levels

| Severity | Description | Auto-fixable |
|----------|-------------|-------------|
| Critical | Straight quotes, fake dashes in visible prose | Often yes |
| High | Wrong dash types, reversed apostrophes | Yes |
| Medium | Missing nonbreaking spaces, fake symbols | Yes |
| Low | Style preferences, exclamation overuse | Needs author |

## Integration Notes

- Part of the Butterick Typography skill suite
- Combine with `/typography-formatting` for text styling checks
- Combine with `/typography-layout` for spacing and structure checks
- Use `/typography-audit` to run all three together
- Source: Butterick's Practical Typography (https://practicaltypography.com)
