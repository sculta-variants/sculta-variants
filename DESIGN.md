---
name: sculta-variants
description: Signed Diazo Blueprint design system pairing a Prussian drafting hero with cool vellum engineering plates, zero-based Tufte metrics, and flat architectural linework.
colors:
  prussian-deep: "#0d2d53"
  prussian-mid: "#123a68"
  prussian-well: "#09203c"
  blueprint-ink: "#eef6ff"
  blueprint-muted: "#bfd7ee"
  cyan-dim: "#7dd3fc"
  drafting-vellum: "#eef4f8"
  vellum-paper: "#f7fafc"
  vellum-band: "#e4edf5"
  vellum-track: "#d9e4ee"
  ink-primary: "#0b2545"
  ink-secondary: "#38516d"
  rule-hairline: "#b8c9da"
  verdigris-pass: "#0b5f58"
  verdigris-surface: "#e3f2f0"
  ochre-iterate: "#9a4708"
  ochre-surface: "#fdf1e6"
  cobalt-active: "#1d4ed8"
  cobalt-surface: "#e8f0fe"
typography:
  display:
    fontFamily: "\"Archivo\", sans-serif"
    fontSize: "clamp(32px, 3.6vw, 50px)"
    fontWeight: 700
    lineHeight: 1.03
    letterSpacing: "-0.028em"
  headline:
    fontFamily: "\"Archivo\", sans-serif"
    fontSize: "clamp(25px, 2.5vw, 34px)"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  title:
    fontFamily: "\"Archivo\", sans-serif"
    fontSize: "18px"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "0em"
  body:
    fontFamily: "\"Barlow\", sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  mono-data:
    fontFamily: "\"JetBrains Mono\", monospace"
    fontSize: "12px"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0.02em"
    fontFeature: "\"tnum\" 1"
rounded:
  none: "0px"
  sharp: "2px"
spacing:
  gutter: "clamp(18px, 3.8vw, 56px)"
  xs: "6px"
  sm: "12px"
  md: "20px"
  lg: "28px"
  xl: "58px"
components:
  button-primary:
    backgroundColor: "{colors.drafting-vellum}"
    textColor: "{colors.prussian-deep}"
    rounded: "{rounded.none}"
    padding: "11px 20px"
  button-primary-hover:
    backgroundColor: "{colors.cyan-dim}"
    textColor: "{colors.prussian-well}"
    rounded: "{rounded.none}"
    padding: "11px 20px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.blueprint-ink}"
    rounded: "{rounded.none}"
    padding: "11px 20px"
  button-ghost-hover:
    backgroundColor: "rgba(238, 246, 255, 0.1)"
    textColor: "{colors.blueprint-ink}"
    rounded: "{rounded.none}"
    padding: "11px 20px"
  status-stamp-pass:
    backgroundColor: "{colors.verdigris-surface}"
    textColor: "{colors.verdigris-pass}"
    rounded: "{rounded.none}"
    padding: "2px 7px"
  status-stamp-iterate:
    backgroundColor: "{colors.ochre-surface}"
    textColor: "{colors.ochre-iterate}"
    rounded: "{rounded.none}"
    padding: "2px 7px"
  status-stamp-active:
    backgroundColor: "{colors.cobalt-surface}"
    textColor: "{colors.cobalt-active}"
    rounded: "{rounded.none}"
    padding: "2px 7px"
  tab-button:
    backgroundColor: "transparent"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.none}"
    padding: "9px 16px"
  tab-button-active:
    backgroundColor: "{colors.prussian-deep}"
    textColor: "{colors.blueprint-ink}"
    rounded: "{rounded.none}"
    padding: "9px 16px"
  title-block:
    backgroundColor: "{colors.vellum-paper}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.none}"
    width: "340px"
  title-block-header:
    backgroundColor: "{colors.ink-primary}"
    textColor: "{colors.blueprint-ink}"
    rounded: "{rounded.none}"
    padding: "10px 14px"
  bar-track:
    backgroundColor: "{colors.vellum-track}"
    rounded: "{rounded.none}"
    height: "16px"
  bar-fill:
    backgroundColor: "{colors.prussian-deep}"
    rounded: "{rounded.none}"
    height: "16px"
  spec-binder:
    backgroundColor: "{colors.vellum-paper}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.none}"
  code-inset:
    backgroundColor: "{colors.prussian-deep}"
    textColor: "{colors.blueprint-ink}"
    rounded: "{rounded.none}"
    padding: "14px 16px"
---

# Design System: sculta-variants

## Overview

**Creative North Star: "The Signed Diazo Sheet"**

This interface treats technical publishing as an archival engineering drawing split into two disciplined material planes. Above the fold, a saturated Prussian blueprint field (`#0d2d53`) overlaid with crisp `24px` minor and `96px` major drafting hairlines establishes the closed-world protocol and primary thesis. Crossing a hard `2px` seam (`#0b2545`), the page steps onto cool drafting vellum (`#eef4f8` and `#f7fafc`) where empirical plates, wave ledgers, and module specifications are ruled like print sheets waiting for a stamp and signature.

The system refuses generic white SaaS card grids, puffy marketing drop shadows, floating pill badges, and decorative kicker eyebrows perched above headings. Visual hierarchy comes from high-contrast plane shifts, decisive typographic weight changes, `1px` and `2px` architectural rules, and tabular monospace alignment rather than ambient elevation or glossy gradients.

Every surface feels verifiable, flat, and calm under scrutiny. Semantic inks are reserved exclusively for genuine verification states — verdigris for verified passes, deep burnt ochre for iterate verdicts, and cobalt for active canary runs — so status stamps read like physical rubber-stamped ink on paper rather than decorative UI confetti.

**Key Characteristics:**
- **Two-plane drafting grammar:** Prussian blueprint upper field (`#0d2d53`) stepping across a `2px` rule (`#0b2545`) onto cool drafting vellum (`#eef4f8` / `#f7fafc`).
- **Flat architectural linework:** Zero drop shadows across layout containers; separation relies on tonal bands and hairline/strong structural borders.
- **Sharp geometry:** Rectilinear `0px` corners on buttons, stamps, tabs, tables, bars, and title blocks (`2px` reserved only as the `--radius-sharp` ceiling).
- **Three-face typographic discipline:** Self-hosted `Archivo` for structural headings, `Barlow` for calm prose, and `JetBrains Mono` with tabular numerals strictly for data, code, and coordinates.
- **Honest evidence formatting:** Zero-based linear bar plates, explicit sample sizes and units, and non-color redundant status labels paired with HTML data-table equivalents.

## Colors

The palette pairs deep cyanotype Prussian blues with cool unbleached vellum neutrals and three high-contrast stamping inks derived from technical drafting pens.

### Primary
- **Prussian Deep** (`#0d2d53`): Signature ground for the blueprint hero field, active tab states, selected binder index rows, primary Tufte bars, and embedded code insets.
- **Prussian Mid** (`#123a68`): Schematic node fills on the closed-world loop and hover surface for dark vellum buttons.
- **Prussian Well** (`#09203c`): Recessed readout chamber beneath the interactive flow chart and text-on-cyan ink inside active selections and hover states.
- **Cyan Dim** (`#7dd3fc`): Drafting highlight for registration strokes, active animated connectors, focus outlines on dark blueprint planes, and primary button hover fills.

### Secondary
- **Verdigris Pass** (`#0b5f58`) & **Verdigris Surface** (`#e3f2f0`): Verification ink and pale tinted stamp ground reserved for completed gates, oracle passes, and export confirmation nodes.
- **Ochre Iterate** (`#9a4708`) & **Ochre Surface** (`#fdf1e6`): High-contrast amber ink and warm tint strictly for `ITERATE` verdicts, caution banners, and fallback sync notices; calibrated to maintain `>= 4.5:1` contrast on vellum surfaces.
- **Cobalt Active** (`#1d4ed8`) & **Cobalt Surface** (`#e8f0fe`): Active canary/running state stamp pair and global keyboard `:focus-visible` ring ink on vellum surfaces.

### Neutral
- **Blueprint Ink** (`#eef6ff`): Primary foreground ink on Prussian surfaces, active tabs, dark title-block headers, and code insets.
- **Blueprint Muted** (`#bfd7ee`): Secondary descriptive ink, inactive navigation links, and metadata labels over Prussian grounds.
- **Drafting Vellum** (`#eef4f8`): Base document ground, opening summary band, protocol grid cells, and primary hero button fill.
- **Vellum Paper** (`#f7fafc`): Alternating section band, engineering title block body, spec binder panel, and ghost button face on vellum.
- **Vellum Band** (`#e4edf5`): Table header strips, tab bar tracks, binder index column, sheet tags, and footer ground.
- **Vellum Track** (`#d9e4ee`): Empty baseline channel beneath every zero-based quantitative bar.
- **Ink Primary** (`#0b2545`): Primary body text on vellum, strong `2px` section rules, registration ticks, and the `2px` hero seam.
- **Ink Secondary** (`#38516d`): Secondary prose, table column headings, axis captions, sheet tags, and queued/planned stamp ink (paired in CSS with muted stamp tint `#e5edf4` and neutral comparison bar fill `#5a7491`).
- **Rule Hairline** (`#b8c9da`): Structural `1px` dividers inside tables, lists, bar tracks, and stacked binder rows.

### Named Rules
**The Two-Plane Contrast Rule.** Never bleed Prussian grid hairlines onto vellum sections or drop pale vellum prose onto mid-blue fills; keep `#eef6ff`/`#bfd7ee` on Prussian surfaces and `#0b2545`/`#38516d` on vellum surfaces so every reading plane retains unmistakable figure-ground polarity.

**The Stamping Ink Rule.** Semantic hues (`#0b5f58`, `#9a4708`, `#1d4ed8`) appear only on genuine status stamps, verdict callouts, active focus rings, and chart series keyed to a real status; never spend semantic ink on decorative headings, logos, or filler icons.

**The Calibrated Amber Rule.** Always render amber warnings, `ITERATE` stamps, and active gate values with `#9a4708` ink against `#fdf1e6` or vellum grounds (`#eef4f8`, `#f7fafc`); lighter yellows or bright oranges fail WCAG AA contrast on light paper.

## Typography

**Display / Body / Label-Mono Fonts:** Self-hosted `Archivo` (weights `500`, `600`, `700`) for tight grotesque engineering headings, `Barlow` (weights `400`, `500`, `600`) for calm legible prose, and `JetBrains Mono` (weights `400`, `500`, `600`) with `tabular-nums` (`"tnum" 1`) strictly for quantitative readouts, DSL snippets, stamps, sheet coordinates, and commit SHAs.

All three families ship locally from `./fonts/*.woff2` with `font-display: swap` and preload hints for the Latin subsets — zero external font CDNs.

### Hierarchy
- **Display** (`Archivo`, `700`, `clamp(32px, 3.6vw, 50px)`, line-height `1.03`, tracking `-0.028em`): Hero `<h1>` thesis statement only; balanced wrapping (`max-width: 24ch`) with zero kicker or eyebrow above it.
- **Headline** (`Archivo`, `700`, `clamp(25px, 2.5vw, 34px)`, line-height `1.1`, tracking `-0.02em`): Major sheet section `<h2>` headings anchored inline beside their `SHEET XX · REV 1.5` tag.
- **Title** (`Archivo`, `700`, `18px`, line-height `1.5`, tracking `0em`): Wave ledger stage labels and subsection anchors (`.spec-title` scales up to `26px`, `-0.02em`; `.plate-title` drops to `14px` uppercase at `0.02em`).
- **Body** (`Barlow`, `400`, `16px`, line-height `1.5`, tracking `0em`): Base reading copy; hero lead runs `clamp(16px, 1.3vw, 18px)`, section notes `15px`, tables and spec lists `13.5px–14.5px`, constrained to `58ch–72ch` measure.
- **Mono Data** (`JetBrains Mono`, `500`, `12px`, line-height `1.5`, tracking `0.02em`, `tabular-nums`): Chart values, plate subtitles, table numeric columns, and code insets (`11px` uppercase for stamps and title-block metadata; `11px` for sheet tags; `clamp(19px, 1.7vw, 24px)` weight `600` for hero KPI readouts).

### Named Rules
**The Mono Discipline Rule.** Reserve `JetBrains Mono` strictly for data, exit codes, timestamps, SHAs, coordinates, stamps, and DSL code; never set prose paragraphs or section headings in monospace.

**The No-Kicker Rule.** Headings open directly against their drafting rule without stacked uppercase eyebrows or kickers above them; sheet identifiers sit horizontally inline beside the `<h2>` as secondary metadata.

## Layout

Content lives inside a centered `.shell` container capped at `1440px` (`--sheet-max`) with fluid side gutters of `clamp(18px, 3.8vw, 56px)` (`--gutter`). No background-bleeding negative margins or nested boxed frames interrupt the horizontal sheet rhythm.

- **Hero Field (`.hero-grid`):** Asymmetric `1.06fr 0.94fr` split with a `44px` gap aligning the thesis/actions/4-column KPI strip left against the interactive `FIG 1` transaction schematic right, over a `60px` drafting nav rail.
- **Opening Vellum Band (`.opening-grid`):** Three-column composition (`1.08fr 0.92fr 340px`, `30px` gap) placing Plate A, Plate B, and the fixed-width Engineering Title Block flush along a shared baseline.
- **Section Cadence (`.sheet-section`):** Consistent `58px` top and bottom padding alternating between `#eef4f8` and `#f7fafc`, each separated by a `1px` `#b8c9da` bottom hairline and headed by a `2px` `#0b2545` baseline rule.
- **Inner Grids:** Two-column benchmark plates (`.plates-2col`, `28px` gap), three-column collapsed-border protocol grid (`.mech-grid`), three-track wave ledger (`215px minmax(0, 1fr) 220px`, `28px` gap), and the Variant Spec Binder (`320px minmax(0, 1fr)`).
- **Spacing Rhythm:** Built on observed increments of `6px` (`xs`), `12px` (`sm`), `20px` (`md`), `28px` (`lg`), and `58px` (`xl`), keeping vertical density compact above the fold and breathing evenly across spec sheets.
- **Breakpoints:**
  - `1180px`: `.opening-grid` collapses to 2 columns with `.title-block` spanning full width below; `.mech-grid` drops to 2 columns; hero gap tightens to `30px`.
  - `960px`: Navigation wraps cleanly with a scrollable `.nav-strip`; `.hero-grid`, `.plates-2col`, `.spec-mid`, `.spec-grid-bottom`, `.spec-meta-strip`, `.wave-row`, and `.binder-layout` collapse to single-column stacks while `.binder-index` reflows to 2 columns.
  - `720px`: `.table-scroll-hint` becomes visible above horizontally scrollable tables.
  - `640px`: Desktop flow chart swaps to the compact `340×278` mobile SVG (`.tx-svg-mobile`); `.opening-grid`, `.mech-grid`, and `.binder-index` become 1 column; `.hero-kpis` becomes `2×2`; `.license-stamp` hides; `.tab-bar` stacks vertically; `.spec-sheet` padding tightens to `18px 16px`.

## Elevation & Depth

This design system uses **flat architectural linework with no drop shadows** on structural surfaces, buttons, plates, binders, callouts, or navigation bars. Depth is communicated entirely through tonal plane stepping (`#09203c` recessed well → `#0d2d53` hero field → `#123a68` schematic node, and `#e4edf5` index/header band → `#eef4f8` vellum → `#f7fafc` paper sheet) paired with crisp `1px` and `2px` border weights.

**Shadow Vocabulary:**
- **Table Scroll Edge Hint** (`inset -14px 0 12px -12px rgba(11, 37, 69, 0.28)`): The sole shadow in the entire stylesheet, applied conditionally via `.table-scroll.is-scrollable-right` exclusively when a data table overflows horizontally past its viewport edge.

### Named Rules
**The Zero-Shadow Drafting Rule.** Never add ambient drop shadows, glows, blur backdrops, or raised card elevation to panels, buttons, tabs, or diagrams; express hierarchy through background tone shifts and border weight (`1px` hairline vs. `1.5px–2px` structural rule).

## Shapes

Every geometric element obeys rectilinear drafting discipline:
- **Corner Radii:** `0px` (`--radius-none`) across buttons, stamps, tabs, title blocks, bars, code insets, table frames, and SVG schematic nodes; `2px` (`--radius-sharp`) is the hard maximum allowed anywhere in the system.
- **Border Weights:** `1px` `#b8c9da` for internal hairlines and row dividers; `1px` translucent `rgba(214, 236, 255, 0.34)` on Prussian blueprint frames and rails; `1.5px` `#0b2545` for outer ledger, table, protocol grid, and binder enclosures; `2px` `#0b2545` for the hero-to-vellum seam, engineering title block, plate top caps, and section header baselines.
- **Registration Ticks:** Major `.section-head` baselines carry left and right vertical `2px × 12px` solid `#0b2545` ticks anchored at `bottom: -7px` so every sheet reads as cropped drafting plate stock.
- **Dashed Technical Guides:** Dashed `1px` rules (`border-bottom: 1px dashed`) delineate schematic headers, flow control strips, and extent rails; animated `6 4` dashed SVG paths (`dashFlow`, `1.8s linear infinite`) represent active transaction flow, halted under `prefers-reduced-motion: reduce`.

### Named Rules
**The Orthogonal Edge Rule.** Keep buttons, tags, stamps, tracks, and enclosures square (`0px` radius, `2px` max ceiling); never introduce pill badges, circular avatars, or soft `8px–16px` SaaS corners.

## Components

Every component inherits flat linework, `0px` corners, crisp hairline or structural borders, and `140ms cubic-bezier(0.22, 1, 0.36, 1)` state transitions.

### Primary Blueprint Button
High-contrast action trigger anchored on the dark Prussian hero field.
- **Anatomy:** Rectilinear (`0px`), uppercase `Archivo` `700` at `12.5px` (`0.06em` tracking), `11px 20px` padding, `1px` matching border.
- **Colors:** `#eef4f8` fill with `#0d2d53` ink.
- **States:** Hover swaps to `#7dd3fc` fill/border with `#09203c` ink; focus applies a `2px` `#7dd3fc` outline with `2px` offset.

### Ghost Blueprint Button
Secondary outlined action paired beside the primary CTA on Prussian fields (vellum pages mirror this with `.btn-vellum-ghost`: `#f7fafc` fill, `#0b2545` ink and `1px` `#0b2545` border, `#e4edf5` hover).
- **Anatomy:** Rectilinear (`0px`), uppercase `Archivo` `700` at `12.5px` (`0.06em` tracking), `11px 20px` padding, `1px` translucent `rgba(214, 236, 255, 0.34)` border.
- **Colors:** Transparent fill with `#eef6ff` ink.
- **States:** Hover fills `rgba(238, 246, 255, 0.1)` and raises border to `#eef6ff`; focus applies a `2px` `#7dd3fc` outline with `2px` offset.

### Status Stamp
Physical ink-stamp badge communicating gate, pass, iterate, active, or queued state without relying on color alone.
- **Anatomy:** Inline rectilinear box (`0px`), `JetBrains Mono` `600` at `11px`, uppercase (`0.04em` tracking, line-height `1.3`), `2px 7px` padding, `1px solid currentColor` border.
- **Color Variants:** Pass/Done (`#0b5f58` on `#e3f2f0`), Iterate (`#9a4708` on `#fdf1e6`), Active/Canary (`#1d4ed8` on `#e8f0fe`), Queued/Planned (`#38516d` on `#e5edf4`).
- **Usage:** Wraps multi-word labels gracefully inside `.wave-stage` while remaining `white-space: nowrap` in compact summary tables.

### Drafting Tab Bar
Segmented horizontal view switcher toggling benchmark sheets without page reloads.
- **Anatomy:** Shared `1px` `#0b2545` outer border wrapping `#e4edf5` track; individual buttons use `Archivo` `600` at `12.5px` (`0.02em` tracking), `9px 16px` padding, separated by `1px` `#b8c9da` vertical hairlines (collapses to vertical stack with horizontal rules at `640px`).
- **States:** Default transparent with `#0b2545` ink; hover shifts to `#f7fafc`; selected (`aria-selected="true"`) locks to `#0d2d53` fill with `#eef6ff` ink; focus uses a `2px` `#1d4ed8` outline offset by `2px`.

### Engineering Title Block
Archival drawing legend stamped in the opening band carrying revision, active gate, oracle pass count, MCP token budget, license, and date.
- **Anatomy:** `340px` desktop column enclosed in a `2px` `#0b2545` frame over `#f7fafc`; dark `#0b2545` top header bar (`10px 14px`, `#eef6ff` `JetBrains Mono` `11px` uppercase `0.08em`), `2×2` grid cells divided by `1px` `#0b2545` rules (`9px 14px` padding), and a bottom anchor-note footer (`12px 14px`) with a `1px` `#b8c9da` divider.
- **Colors:** Values inherit `#0b2545`, swapping to `#0b5f58` for verified pass counts and `#9a4708` for active `ITERATE` gates.

### Zero-Based Tufte Bar Plate
Single-axis quantitative comparison graphic with explicit units, denominator, sample size, and paired HTML data table.
- **Anatomy:** Open top-capped strip (`2px` `#0b2545` top rule, `12px` top padding, no surrounding box border), inline uppercase `Archivo` `700` `14px` title paired with `12px` `JetBrains Mono` subtitle, rows with `#0b2545` label left and `tabular-nums` value right above a `16px` `#d9e4ee` track (`1px` `#b8c9da` border), ending in a `1px` top-ruled axis note (`12.5px` `#38516d`).
- **Series Fills:** Primary baseline `#0d2d53`, pass/target `#0b5f58`, muted secondary baseline `#5a7491`, iterate `#9a4708`, active `#1d4ed8`; width animates smoothly (`320ms cubic-bezier(0.22, 1, 0.36, 1)`), with `min-width: 3px` for ultra-fast non-zero ratios so bars never vanish visually.

### Variant Spec Binder
Master-detail catalog exposing all 10 suite variants alongside their killer lints, DSL snippet, and explicit scope amputations.
- **Anatomy:** Outer `1.5px` `#0b2545` enclosure pairing a `320px` `#e4edf5` vertical index column (`1px` `#0b2545` right border) with a `#f7fafc` spec sheet (`24px 28px` padding, `20px` vertical gaps); controlled by a toolbar with wave filter chips and an expand-all toggle.
- **States:** Index rows stack with `1px` `#b8c9da` separators, shifting to `#eef4f8` on hover and `#0d2d53` fill with `#eef6ff`/`#bfd7ee` ink when selected (`aria-selected="true"`).

### Prussian Code Inset
High-contrast recessed DSL example window embedded directly inside vellum spec sheets.
- **Anatomy:** Rectilinear (`0px`) block framed by `1px` `#0b2545`, padded `14px 16px`, horizontal scroll fallback with `white-space: pre-wrap` and `overflow-wrap: break-word` for narrow screens.
- **Colors & Type:** `#0d2d53` ground with `#eef6ff` text in `JetBrains Mono` `12px`, line-height `1.55`.

## Do's and Don'ts

### Do:
- **Do** keep the two-plane sheet split strict: Prussian blueprint (`#0d2d53`) with `#eef6ff`/`#bfd7ee` ink above the `2px` `#0b2545` seam, and cool drafting vellum (`#eef4f8` / `#f7fafc`) with `#0b2545`/`#38516d` ink below.
- **Do** start every quantitative comparison bar at zero (`0`) with explicit units, baseline identity, sample size (`n`), and a companion HTML data table.
- **Do** use `#9a4708` amber ink on `#fdf1e6` or vellum surfaces (`#eef4f8`, `#f7fafc`) for `ITERATE` verdicts and caution notices to clear WCAG 2.1 AA (`>= 4.5:1`).
- **Do** wrap DSL snippet lines inside `.code-inset` at `<= 38` characters so side-by-side spec sheets never cause awkward wrapping or horizontal overflow at desktop and mobile widths.
- **Do** use self-hosted `Archivo`, `Barlow`, and `JetBrains Mono` with `tabular-nums` on every numeric table cell, KPI readout, and bar value.
- **Do** honor `prefers-reduced-motion: reduce` by disabling smooth scrolling, stopping the `dashFlow` SVG keyframe animation, and clamping transitions to `0.01ms`.
- **Do** expose clear `:focus-visible` outlines (`2px solid #1d4ed8` on vellum, `2px solid #7dd3fc` on Prussian blueprint, `2px` offset) on every interactive button, tab, SVG node, and link.

### Don't:
- **Don't** place kickers, eyebrows, or numeric prefixes above headings or navigation labels; place `SHEET XX · REV 1.5` tags horizontally inline beside the `<h2>`.
- **Don't** assemble pages out of generic white SaaS card grids with rounded `8px–16px` corners and floating drop shadows.
- **Don't** truncate bar axes or omit baseline denominators, sample sizes, or honest `ITERATE` verdicts to flatter a metric.
- **Don't** exceed the `0px–2px` border-radius ceiling or introduce pill-shaped status tags or circular icon chips.
- **Don't** apply drop shadows anywhere except the conditional `.table-scroll.is-scrollable-right` inset edge indicator (`inset -14px 0 12px -12px rgba(11, 37, 69, 0.28)`).
- **Don't** write DSL examples wider than `38` characters per line inside side-by-side spec binder panels or use monospace for body prose.
- **Don't** load external font CDNs, third-party CSS frameworks, or runtime icon libraries inside the zero-build static site.
