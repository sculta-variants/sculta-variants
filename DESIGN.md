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

<!-- impeccable:design-map -->
Name: sculta-variants
Colors: primary: prussian-deep #0d2d53; secondary: verdigris-pass #0b5f58; neutral: blueprint-ink #eef6ff; primary: prussian-mid #123a68; primary: prussian-well #09203c; primary: cyan-dim #7dd3fc (+13 more in the sidecar)
Fonts: Archivo (display, headline, title); Barlow (body); JetBrains Mono (mono-data)
Type sizes: display clamp(32px, 3.6vw, 50px), headline clamp(25px, 2.5vw, 34px), title 18px, body 16px, mono-data 12px
Spacing: gutter clamp(18px, 3.8vw, 56px), xs 6px, sm 12px, md 20px, lg 28px, xl 58px
Radius: none 0px, sharp 2px
North Star: "The Signed Diazo Sheet"
Rules:
- The Two-Plane Contrast Rule. Never bleed Prussian grid hairlines onto vellum sections or drop pale vellum prose onto mid-blue fills; keep `#eef6ff`/`#bfd7ee` on Prussian surfaces and `#0b2545`/`#38516d` on vellum surfaces so every reading plane retains unmistakable figure-gr...
- The Stamping Ink Rule. Semantic hues (`#0b5f58`, `#9a4708`, `#1d4ed8`) appear only on genuine status stamps, verdict callouts, active focus rings, and chart series keyed to a real status; never spend semantic ink on decorative headings, logos, or filler icons.
- The Calibrated Amber Rule. Always render amber warnings, `ITERATE` stamps, and active gate values with `#9a4708` ink against `#fdf1e6` or vellum grounds (`#eef4f8`, `#f7fafc`); lighter yellows or bright oranges fail WCAG AA contrast on light paper.
- (+4 more)
Elevation:
- Table Scroll Edge Hint: inset -14px 0 12px -12px rgba(11, 37, 69, 0.28)
Don't:
- Don't place kickers, eyebrows, or numeric prefixes above headings or navigation labels; place `SHEET XX · REV 1.5` tags horizontally inline beside the `<h2>`.
- Don't assemble pages out of generic white SaaS card grids with rounded `8px–16px` corners and floating drop shadows.
- Don't truncate bar axes or omit baseline denominators, sample sizes, or honest `ITERATE` verdicts to flatter a metric.
- Don't exceed the `0px–2px` border-radius ceiling or introduce pill-shaped status tags or circular icon chips.
- Don't apply drop shadows anywhere except the conditional `.table-scroll.is-scrollable-right` inset edge indicator (`inset -14px 0 12px -12px rgba(11, 37, 69, 0.28)`).
- Don't write DSL examples wider than `38` characters per line inside side-by-side spec binder panels or use monospace for body prose.
- Don't load external font CDNs, third-party CSS frameworks, or runtime icon libraries inside the zero-build static site.
Components (7): Primary Blueprint Button, Ghost Blueprint Button, Status Stamp, Drafting Tab Bar, Engineering Title Block, Variant Spec Binder, Prussian Code Inset
Full: .impeccable/design-full.md (read a section when you need its detail)
