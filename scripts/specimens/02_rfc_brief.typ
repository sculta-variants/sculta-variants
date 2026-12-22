// SPECIMEN 02 · Cross-tool · 2-page Letter technical brief (editorial-light).
// Embeds two live Sculta-2D SVG exports (02a, 02b) through verified .sculta-meta.json
// sidecars. `handoff_data.typ` is generated per build by render_specimens.py from
// the real 2D specimen exports, oracle verdicts, and CLI wall-clock timings.
#import "@sculta/doc:0.1.0": *
#import "handoff_data.typ": handoff-rows
#doc-setup(format: "letter", theme: "editorial-light", footer: "Sculta showcase specimen · Option A handoff brief")[
  #doc-header(kicker: "RFC-2D-07 · Option A", title: "Sculta-2D → Sculta-Doc sidecar handoff", subtitle: "Figures cross the tool boundary as verified vector artifacts, not screenshots.", meta: "Showcase specimen · built by render_specimens.py", tag: "v1.0")
  #callout(tone: "info", title: "Decision")[Adopt Option A. Every embedded figure is a strict `sculta-2d export` SVG paired with a `.sculta-meta.json` sidecar (schema 1.0, producer, source SHA-256, bounds) that `#figure-ref` re-verifies at compile time; a mismatch fails the build with exit 3.]
  #figure-ref("handoff_flow.svg", caption: [Figure 1 · Live Sculta-2D figure-pack export, embedded through its sidecar.])
  == Pack verification for this build
Each row is one Sculta-2D specimen from this build: sidecar anchor count, independent oracle verdict, and strict-eval CLI wall-clock.
  #table-clean(variant: "tufte", headers: ("Pack", "Specimen", "Anchors", "Oracle", "Median", "6 runs", "Status"), align: (left, left, right, left, right, center, center), num-cols: (2, 4), rows: handoff-rows)
  #pagebreak()
  #figure-ref("cad_bracket.svg", width: 80%, caption: [Figure 2 · Live Sculta-2D cad2d detail: bracket elevation imported from a 3D sculta projection, with verified dimensions.])
  #comparison(left-title: "Option B · pasted PNG", right-title: "Option A · SVG + sidecar")[
    - Raster text escapes legibility lints
    - No link back to the generating source
    - Rescaling blurs line work and labels
  ][
    - Vector text stays selectable and lint-checked
    - Sidecar hash ties figure to its exact source
    - Anchors and bounds survive the handoff
  ]
  #cols(gutter: 16pt, widths: (46fr, 54fr))[
    #timeline(items: (
      (date: "Step 1", title: "Author", detail: "Write .pipe source"),
      (date: "Step 2", title: "Export", detail: "Strict eval, SVG + sidecar"),
      (date: "Step 3", title: "Embed", detail: "figure-ref verifies sidecar"),
      (date: "Step 4", title: "Audit", detail: "Independent PDF oracle"),
    ))
  ][
    #callout(tone: "success", variant: "hero", title: "Sign-off")[Both figures in this brief were exported by Sculta-2D in the same build, verified through their sidecars, and compiled under strict lint.]
  ]
]
