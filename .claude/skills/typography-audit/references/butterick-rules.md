# Butterick's Practical Typography - Compressed Rule Reference

Source: https://practicaltypography.com by Matthew Butterick

---

## Part 1: Type Composition

### Quotation Marks
- **Always use curly quotes** (" " ' ') — straight quotes (" ') must never appear in finished documents
- Opening double: `&ldquo;` | Closing double: `&rdquo;`
- Opening single: `&lsquo;` | Closing single/apostrophe: `&rsquo;`
- Enable smart quotes in word processors; use HTML entities on the web
- Exception: email body text (straight acceptable), code/documentation (required straight)

### Apostrophes
- Always point downward (use closing single curly quote: ')
- Word-initial apostrophes ('70s, 'n') often auto-correct wrongly to opening quotes — fix manually
- Hawaiian okina (ʻ) is a distinct character, not an apostrophe

### Hyphens and Dashes
- **Hyphen (-)**: compound words (cost-effective), phrasal adjectives (high-school grades), line breaks
  - No hyphen after -ly adverbs ("closely held company")
  - No hyphen with most prefixes ("nonprofit" not "non-profit")
- **En dash (–)**: ranges (1880–1912, pages 330–39), word-pair connections (conservative–liberal split)
  - Don't combine with "from" — write "from 1880 to 1912" not "from 1880–1912"
- **Em dash (—)**: sentence breaks stronger than comma, weaker than parentheses
  - Flush against surrounding text (optional thin spaces if visually cramped)
- **Never** use double/triple hyphens (-- or ---) to approximate dashes

### Ellipses
- Use proper ellipsis character (…): `&hellip;`
- Typically space before and after; use nonbreaking spaces when text appears on one side only
- Never construct from three periods with regular spaces
- Prefer em dash over ellipsis for interrupted dialogue

### Sentence Spacing
- **One space between sentences** — always, without exception
- Two spaces disrupt white-space balance and create visual rivers
- Tolerable only in monospaced fonts (still unnecessary)

### Exclamation Points
- Limit to one per document (3+ pages)
- Overuse dilutes emphasis and reads as unprofessional

### Word Spaces
- Never use multiple consecutive word spaces or whitespace characters
- Use proper formatting tools (tabs, indents, margins) instead of space-stacking

### Nonbreaking Spaces
- After section/paragraph marks (§ 1782, ¶ 49)
- After abbreviated references (Ex. A, Fig. 23)
- After honorifics (Sgt. Rock, Ms. Marvel)
- Between copyright symbol and year (© 2026)
- Between foot/inch values (5′ 11″)
- HTML: `&nbsp;` (multiple do not collapse — use intentionally)

### Trademark & Copyright Symbols
- Use proper symbols (™ ® ©), never alphabetic approximations ((TM), (R), (c))
- ™ and ® are superscript, no space before
- © is inline, followed by nonbreaking space then year
- Never write "Copyright ©" — redundant; pick one form
- Disable auto-substitution to protect legal references like "Section 12(c)"

### Foot & Inch Marks
- Use straight quotes (′ ″), not curly quotes
- HTML: `&#39;` (single) or `&#34;` (double)
- Use nonbreaking space between combined measurements

### Parentheses, Brackets, Braces
- Standard hierarchy: parentheses for general use, brackets for editorial insertions, braces sparingly
- Avoid nested parentheses where possible — restructure the sentence

### Ampersands
- Use sparingly except in proper names (AT&T) or established abbreviations (R&D)
- Never substitute for "and" in running prose

### Special Characters
- Use proper accented characters (résumé not resume, naïve not naive)
- Use real math symbols (× not x, ÷ not /, ≠ not !=) when context demands precision
- Ligatures (fi, fl, ffi) enhance professional appearance — enable via OpenType features

---

## Part 2: Text Formatting

### Bold & Italic
- Treat as **mutually exclusive** — never combine bold and italic
- Use sparingly; overuse destroys their effectiveness
- Serif fonts: italic for gentle emphasis, bold for stronger
- Sans serif fonts: skip italic entirely (insufficient visual distinction), use bold only
- Never italicize common foreign words (croissant, résumé) — only unfamiliar terms
- Exclude surrounding punctuation from emphasis formatting when possible

### Underlining
- **Never underline** — it is a typewriter-era artifact
- Makes text harder to read and conflicts with revision tracking
- Use bold, italic, caps, small caps, or size changes instead
- Even for hyperlinks, underlining is declining (NYT, Google, Apple omit or minimize it)

### All Caps
- Acceptable only for text shorter than one line (headings, labels, headers/footers)
- Never capitalize entire paragraphs — readers skim past them
- **Always add letterspacing** (5–12%) when using all caps
- Enable kerning alongside caps
- Prefer rules/borders, descriptive headings, or point-size changes over caps for emphasis

### Small Caps
- Use sparingly as alternative to bold, italic, or all caps
- **Never use fake small caps** (scaled-down regular capitals) — only real OpenType small caps
- Never click the small-cap formatting button in word processors
- Access via separate font files or OpenType `smcp` feature
- CSS: `font-variant: small-caps` (uses real small caps when font supports them)
- Always combine with letterspacing and kerning

### Point Size
- Print body text: **10–12 pt**
- Web body text: **15–25 px**
- Business cards: often 6–8 pt
- Don't default to 12 pt just because it's standard — most published material uses smaller sizes
- Visual matching matters more than numerical equivalence between fonts
- For emphasis via size, use smallest visible increment (e.g., 12 → 12.5 pt, not 12 → 14 pt)

### Headings
- Maximum **3 levels** of hierarchy (2 is better)
- Don't use all caps, underlining, or centered alignment for headings (rare exceptions allowed)
- Don't combine bold and italic — choose one or neither
- Preferred emphasis: spacing above/below (subtle and effective)
- Increase size minimally — try half-point increments before full-point jumps
- If heading is bold, consider reducing point size by 0.5–1 pt to offset visual weight
- Suppress hyphenation in headings
- Use "keep lines together" and "keep with next paragraph" settings
- When sizing looks right visually, it is right — reject mathematical formulas

### Hierarchical Headings
- Avoid traditional Roman numeral/letter cycling (I, A, 1, a, i) — ambiguous and hard to scan
- Prefer tiered numbering (1, 1.1, 1.1.1) for clarity and navigability

### Letterspacing (Tracking)
- **5–12% extra space** with all caps and small caps text
- CSS: `letter-spacing: 0.05em` to `0.12em`
- Word: 0.6–1.4 pt for 12 pt text
- Never letterspace lowercase body text (except below 9 pt or above 13 pt for display)
- If gaps between letters could fit more letters, you've gone overboard

### Kerning
- **Always enable kerning** — no exceptions
- Word: Font > Advanced > "Kerning for fonts 8 Points and above"
- CSS: `text-rendering: optimizeLegibility` and OpenType kern feature
- Pages enables kerning by default

### Color
- Print body text must always be **black** — no exceptions
- Colored text fails as emphasis at body-text sizes (insufficient surface area)
- Web: dark gray can be more readable than pure black on screens
- Reserve color for hyperlinks; avoid coloring non-clickable text (confuses users)
- When everything is emphasized, nothing is emphasized
- PDFs: use black if document may be printed (dark gray prints poorly)
- Multiple shades of one hue work better than contrasting colors

### Alternate Figures
- **Lining figures**: same height as capitals; always preferred with all-caps text
- **Oldstyle figures**: vary in height like lowercase; best for body text
- **Tabular figures**: fixed-width; essential for aligned columns and data tables
- **Proportional figures**: varying widths; preferred in running prose
- These properties are independent — fonts combine them in various configurations

### Mixing Fonts
- One font with variations often suffices — mixing is optional
- Most documents tolerate a second font; few tolerate three; almost none handle four+
- Lower contrast between paired fonts can be more effective than high contrast
- Serif + serif pairing works (newspapers prove this) — the "must pair serif with sans" myth is false
- Each font should have a consistent, distinct role (body vs. headings, center vs. edges)
- Don't switch fonts within a single paragraph
- Pairing fonts by the same designer yields reliable results

### Web/Email Addresses
- Prevent hyphenation in URLs and email addresses (hyphens get mistaken as part of the address)
- Use hard line breaks to control where addresses wrap
- Disable automatic hyperlink styling (underline + blue) in print documents
- Shorten excessively long URLs with services like Bitly for readability

### Goofy Fonts
- Never use novelty, script, handwriting, or circus fonts in professional documents
- These have no place in any work requiring sustained reader attention
- Limited exception: physical signage or billboards where attention-grabbing is the sole goal

### Monospaced Fonts
- Avoid for body text — designed for code, terminal output, and typewriter emulation
- Acceptable only when displaying source code or technical data requiring character alignment

---

## Part 3: Page Layout

### Body Text Priority
- Typographic quality is determined primarily by body text appearance
- Design body text first, then build heading and secondary styles around it
- Body text occupies the majority of any document — small improvements compound

### Line Spacing (Leading)
- Optimal range: **120–145%** of point size
- Word: use "Exactly" with fixed measurements; avoid Single (117%), 1.5 Lines (175%), Double (233%)
- CSS: unitless `line-height` value (e.g., `1.3` for 130%)
- Different fonts at the same point size may require different line-spacing values
- Line spacing affects document length more than point-size adjustments

### Line Length
- Target: **45–90 characters** per line (including spaces)
- Alternative test: 2–3 lowercase alphabets should fit on one line
- Control via page margins (primary mechanism), not paragraph-level indents
- Account for indentation hierarchy: start with longer lines so indented sections stay in range
- Overly long lines force the eye to travel too far, disrupting reading flow

### Page Margins
- Print: 1 inch is insufficient for proportional fonts at 12 pt — use **1.5–2.0"** left/right
- Target character count per line, not a fixed margin measurement
- Bottom margin should be ~0.25" larger than top to prevent visual sagging
- Asymmetric layouts need at least 1" difference between left/right to appear intentional
- Golden ratio (1.618:1) can guide proportions (2.23" all sides on 8.5 x 11 paper)
- Web margins will typically be larger than print to preserve line-length targets

### Paragraph Separation
- Use **either** first-line indents **or** space between paragraphs — never both
- **First-line indents**: 1–4x the point size (12–48 pt for 12 pt text, i.e., 0.17–0.67")
  - Optional on the first paragraph of any section (start is already obvious)
  - Narrower text blocks use smaller indents; wider blocks can handle larger ones
  - Never use word spaces or tab characters for indentation — use paragraph formatting
- **Paragraph spacing**: 4–10 pt (50–100% of body text size)
  - Never insert extra carriage returns for spacing
  - Spacing collapses between paragraphs (larger value wins, they don't sum)

### Centered Text
- Acceptable for short phrases: business cards, letterhead, major section titles
- Never center extended text blocks — uneven edges impair readability and alignment
- If centering, use hard line breaks to control where lines wrap

### Justified Text
- Creates clean left and right edges for a formal appearance
- **Mandatory**: enable hyphenation with justified text (prevents grotesque word spacing)
- Word processors and browsers have rudimentary justification engines — left-align is safer for these
- Professional layout software (InDesign) handles justification well
- Justified text is optional, not a requirement for professional appearance

### Hyphenation
- **Required** for justified text — prevents massive word-space gaps
- **Optional** for left-aligned text (rag remains somewhat irregular either way)
- Suppress hyphenation in headings
- CSS: `hyphens: auto` (browser support varies); soft hyphens via plugins for better control
- Can be enabled/disabled per paragraph through paragraph styles

### Block Quotations
- Reduce point size and line spacing slightly from body text
- Indent left side 0.5–1.0" (web: 2–5 em)
- Right indent optional (match left or leave flush)
- Omit quotation marks — the indentation signals the quotation; marks are redundant
- Edit quoted material carefully — don't dump raw blocks into documents

### Bulleted & Numbered Lists
- Always use automated list features, never manual formatting
- Bullets should be noticeable but not oversized; hollow bullets preferred over solid
- Avoid asterisks as bullets (too small, too high)
- Don't use pictorial dingbats at small sizes — geometric shapes work better

### Tables
- Start with cell borders disabled; add selectively only where needed for legibility
- Increase cell margins (start ~0.03", increment by 0.01") — best single improvement for dense tables
- Top/bottom cell margins can exceed side margins
- Default word-processor cell margins are typically too tight

### Rules & Borders
- Use sparingly — consider increased spacing as an alternative first
- Thickness: 0.5–1.0 pt (thinner won't reproduce; thicker distracts)
- Single solid lines only — avoid dots, dashes, double lines, or patterns
- Never construct from repeated typographic characters (hyphens, equals signs, etc.)
- Position rules above headings (separates previous section from new heading)

### Widow & Orphan Control
- **Widow**: last line of paragraph stranded at top of next page
- **Orphan**: first line of paragraph stranded at bottom of a page
- Widows are more distracting than orphans (can be single words)
- Correcting these creates blank space at page bottoms — acceptable trade-off
- Consider careful editing rather than hard breaks
- Not relevant for web (no page boundaries)

### Keep Lines Together / Keep With Next
- Prevent heading from separating from its opening paragraph
- Keep multi-line headings from splitting across pages
- Apply to headings and short critical passages

### Columns
- More columns = shorter line length per column
- Ensure each column still meets the 45–90 character target
- Gutters (space between columns) should be clearly wider than word spaces

### Maxims of Page Layout
1. Design body text first — everything else follows
2. Divide the page into foreground and background hierarchy
3. Adjust in the smallest visible increments
4. When uncertain, try both options visually
5. Maintain consistency across similar elements
6. Relate each new element to what already exists
7. Keep it simple — resist decorative clutter
8. Imitate designs you admire to train your eye
9. Don't fear white space — work outward from text, not inward from edges
