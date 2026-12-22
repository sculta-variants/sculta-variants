// SPECIMEN 03 · Sculta-Doc · Dark command sheet (midnight-dark, 16:9).
// Synthetic sample data for a fictional platform; rendered by render_specimens.py.
#import "@sculta/doc:0.1.0": *
#doc-setup(format: "deck-16x9", theme: "midnight-dark", footer: "Synthetic sample data · Sculta-Doc showcase specimen")[
  #slide(kicker: "Release Gate · Fictional Platform · 4 Regions", title: "v4.2 rollout holds: 5 of 6 services inside SLO")[
    #cols(gutter: 14pt, widths: (30fr, 29fr, 41fr))[
      #stack(gap: 10pt)[
        #grid(columns: 2, gutter: 8pt, row-gutter: 10pt)[
          #metric("99.94%", label: "Availability 30d", delta: "+0.03 pts", sparkline: sparkline((99.88, 99.9, 99.91, 99.9, 99.93, 99.94)), variant: "tufte")
        ][
          #metric("212 ms", label: "p99 latency", delta: "−18 ms", sparkline: sparkline((248, 241, 236, 229, 220, 212)), variant: "tufte")
        ][
          #metric("71%", label: "Error budget left", delta: "−6 pts", sparkline: sparkline((92, 88, 85, 80, 77, 71)), variant: "tufte")
        ][
          #metric("14", label: "Deploys today", delta: "0 rollbacks", sparkline: sparkline((9, 11, 8, 12, 13, 14)), variant: "tufte")
        ]
      ][
        #callout(tone: "success", variant: "hero", title: "Gate: PROCEED to 50%")[All Layer 1 checks pass; `ledger` held at 10% pending p99 fix.]
      ]
    ][
      #stack(gap: 8pt)[
        #small-multiples(title: "Req/s (k) by region, shared scale", columns: 2, unit: "k", panels: (
          (title: "us-east", items: ((label: "Mon", value: 8.2), (label: "Tue", value: 9.1))),
          (title: "us-west", items: ((label: "Mon", value: 5.4), (label: "Tue", value: 5.9))),
          (title: "eu-central", items: ((label: "Mon", value: 6.8), (label: "Tue", value: 7.3))),
          (title: "ap-south", items: ((label: "Mon", value: 3.1), (label: "Tue", value: 3.6))),
        ))
      ][
        #dot-interval(title: "p99 latency vs 250 ms SLA", unit: "ms", reference: 250, min-val: 0, max-val: 400, items: (
          (label: "us-east", value: 198, lo: 176, hi: 221, display: "198"),
          (label: "eu-central", value: 214, lo: 190, hi: 239, display: "214"),
          (label: "ap-south", value: 287, lo: 251, hi: 330, display: "287", tone: "danger"),
        ))
      ]
    ][
      #stack(gap: 10pt)[
      #table-clean(variant: "tufte", headers: ("Service", "SLO", "30d", "Trend", "Status"), align: (left, right, right, center, center), num-cols: (1, 2), rows: (
        ("checkout", "99.9%", "99.96%", sparkline((5, 6, 5, 7, 6, 7), width: 48pt), badge("PASS", tone: "success")),
        ("auth", "99.95%", "99.98%", sparkline((7, 7, 8, 7, 8, 8), width: 48pt), badge("PASS", tone: "success")),
        ("search", "99.5%", "99.71%", sparkline((4, 5, 5, 6, 5, 6), width: 48pt), badge("PASS", tone: "success")),
        ("ledger", "99.9%", "99.82%", sparkline((8, 7, 6, 5, 4, 3), width: 48pt, tone: "danger"), badge("HOLD", tone: "danger")),
        ("notify", "99.0%", "99.40%", sparkline((5, 5, 6, 6, 6, 7), width: 48pt), badge("PASS", tone: "success")),
        ("media", "99.9%", "99.93%", sparkline((6, 6, 5, 6, 6, 6), width: 48pt), badge("WATCH", tone: "warn")),
      ))
      ][
      #bar-chart(variant: "tufte", title: "Error budget burned, last 7d", unit: "%", items: (
        (label: "ledger", value: 64, display: "64%", tone: "danger"),
        (label: "media", value: 31, display: "31%"),
      ))
      ]
    ]
  ]
]
