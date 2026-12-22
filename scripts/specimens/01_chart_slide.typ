// SPECIMEN 01 · Sculta-Doc · 16:9 Tufte analytics slide (slate-light).
// Synthetic sample data for a fictional company; rendered by render_specimens.py.
#import "@sculta/doc:0.1.0": *
#doc-setup(format: "deck-16x9", theme: "slate-light", footer: "Synthetic sample data · Sculta-Doc showcase specimen")[
  #slide(kicker: "Q3 Network Review · Fictional Freight Co.", title: "On-time delivery up 4.1 pts as hub dwell narrows")[
    #cols(gutter: 14pt, widths: (30fr, 35fr, 35fr))[
      #stack(gap: 10pt)[
        #grid(columns: 2, gutter: 8pt, row-gutter: 10pt)[
          #metric("96.4%", label: "On-time delivery", delta: "+4.1 pts", denominator: "48.2k / 50.0k loads", variant: "hero")
        ][
          #metric("3.2 h", label: "Median hub dwell", delta: "−0.9 h", sparkline: sparkline((4.6, 4.4, 4.1, 3.9, 3.6, 3.4, 3.2)), variant: "tufte")
        ][
          #metric("0.42%", label: "Damage claims", delta: "−0.11 pts", sparkline: sparkline((0.61, 0.58, 0.55, 0.53, 0.49, 0.45, 0.42)), variant: "tufte")
        ][
          #metric("$1.84", label: "Cost per mile", delta: "−$0.07", sparkline: sparkline((1.95, 1.93, 1.92, 1.9, 1.88, 1.86, 1.84)), variant: "tufte")
        ]
      ][
        #callout(tone: "warn", title: "Watch")[Gulf lane slipped 0.4 pts under v1.6; Reno dwell CI crosses the 4 h target.]
      ]
    ][
      #stack(gap: 8pt)[
        #dot-interval(title: "Hub dwell, hours (95% CI)", unit: "h", reference: 4.0, min-val: 0, max-val: 6, items: (
          (label: "Memphis", value: 2.8, lo: 2.5, hi: 3.1, display: "2.8"),
          (label: "Louisville", value: 3.1, lo: 2.7, hi: 3.5, display: "3.1"),
          (label: "Dallas", value: 3.6, lo: 3.1, hi: 4.2, display: "3.6"),
          (label: "Reno", value: 4.4, lo: 3.8, hi: 5.1, display: "4.4", tone: "danger"),
        ))
      ][
        #bar-chart(variant: "tufte", title: "Late loads by cause", unit: "loads", items: (
          (label: "Weather", value: 712, display: "712"),
          (label: "Hub congestion", value: 541, display: "541"),
          (label: "Carrier no-show", value: 318, display: "318"),
          (label: "Paperwork", value: 231, display: "231"),
        ))
      ]
    ][
      #stack(gap: 8pt)[
        #slopegraph(title: "On-time % by lane, model v1.0 → v1.6", left-label: "v1.0", right-label: "v1.6", unit: "%", items: (
          (label: "Coastal", left: 91.2, right: 97.1, left-display: "91.2", right-display: "97.1"),
          (label: "Mountain", left: 88.4, right: 94.6, left-display: "88.4", right-display: "94.6"),
          (label: "Plains", left: 93.0, right: 96.2, left-display: "93.0", right-display: "96.2"),
          (label: "Gulf", left: 90.1, right: 89.7, left-display: "90.1", right-display: "89.7", tone: "danger"),
        ))
      ][
        #small-multiples(title: "Loads (k), Q2 vs Q3, shared scale", columns: 2, unit: "k", panels: (
          (title: "Coastal", items: ((label: "Q2", value: 4.1), (label: "Q3", value: 4.6))),
          (title: "Mountain", items: ((label: "Q2", value: 2.2), (label: "Q3", value: 2.4))),
          (title: "Plains", items: ((label: "Q2", value: 3.0), (label: "Q3", value: 3.5))),
          (title: "Gulf", items: ((label: "Q2", value: 1.8), (label: "Q3", value: 1.7))),
        ))
      ]
    ]
  ]
]
