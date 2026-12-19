# Sculta-EDA Architecture Notes & Design Decisions

**Status:** Locked Design Note *(Stage 3A architectural baseline; does not modify Stage 2 scope)*  
**Related Docs:** [03-stage3-portfolio-briefs.md](./03-stage3-portfolio-briefs.md) · [language-map.json](./language-map.json) · [00-suite-charter.md](./00-suite-charter.md) · [02-sculta-2d-brief.md](./02-sculta-2d-brief.md) · [11-wasm-browser-target-plan.md](./11-wasm-browser-target-plan.md)

This note captures the first-principles takeaways and locked architectural boundaries established when decomposing `Sculta-EDA` into composable internal compiler stages inside a single package.

---

## 1. Five First-Principles Takeaways

1. **MCAD vs. ECAD — flat records ≠ trivial semantics.**
   Unlike 3D B-Rep MCAD (where editing one coordinate can break manifold topology across a solid shell), KiCad `.kicad_sch` / `.kicad_pcb` files are flat S-expression claims checked post-hoc by ERC/DRC. The leverage in `Sculta-EDA` is **context compression, electrical semantics, a grounded closed-world typed part/pinout catalog** (`inspect(topic="part:...")` so agents never guess pin numbers), **and 2.5D polygon pours** (zone fills, thermal reliefs, dead-island checks)—not S-expression serialization.
2. **Split schematics from PCBs on the human-edit axis.**
   - *Schematics* fit **View/Projection (Pattern 2)**: deterministic compilation from code works well provided `block(...)` hierarchy and conventional left-to-right / power-rails-up flow remain intact so rendered sheets stay readable.
   - *PCBs* stay **code-first** inside `Sculta-EDA` with out-of-band declarative placement locks (`layout.lock.json`), **deterministic hierarchical UUIDs** (`hash("power_buck.C1")`) so incremental KiCad graduation preserves manual routing, and an independent Stage 4 auditor over externally routed `.kicad_pcb` + `.sculta-meta.json`—avoiding fragile bi-directional decompilation of arbitrary GUI edits back into DSL source.
3. **Completion (and stock DRC) optimizes the wrong thing.**
   Real board quality is dominated by **placement and physics**, not wire completion alone: return-current plane continuity, switching hot-loop area, decoupling copper impedance, differential-pair skew and uncoupled length, crosstalk parallel run length, Kelvin sense topology, and via ampacity. Because `Sculta-EDA`'s DSL preserves electrical intent, deterministic 2.5D physics-proxy lints paired with placement-first solving and critical pre-routing catch bench-killer defects without full 3D FEM or analog transient SPICE simulation.
4. **Do not stretch `Sculta-2D`'s diagram router (`sculta-route`) into a PCB autorouter.**
   `sculta-route` stays strictly a 2D orthogonal diagram/schematic router (Sugiyama + Hanan/A* + bus bundling). Multi-layer PCB routing requires escape fanout, netclass clearances, coupled differential pairs, and negotiated-congestion rip-up-and-reroute (Pathfinder)—or a pluggable Specctra DSN/SES seam. Keeping them separate leaves Stage 2 unpolluted.
5. **Progressive lowering & disciplined `B → A` feedback (compiler/VLSI lessons).**
   Keep packaging simple (**one `sculta-eda` repo, one binary, one 4-tool MCP shell**), while enforcing strict internal compiler seams (`Semantic Netlist IR` → `Placed Board IR` → `Routed Board IR`) so stages can be swapped, audited independently, or split into standalone products later without a rewrite. High-level syntax lowers progressively while **stable hierarchical IDs, `SourceProvenance`, and semantic intent survive as metadata**. Separate bounded inner solver loops (placement ↔ routing congestion) from explicit outer back-annotation (`suggested_fix` payloads or bidirectional `.sculta-meta.json` enclosure constraints with 3D `sculta`) so every `eval` remains Sub-Turing (`total_bounded`) and CoW-reversible.

---

## 2. Locked Single-Package / Four-Stage Internal Architecture

```text
Sculta-Pipe EDA DSL + Typed Part Catalog (+ optional board_outline / layout.lock.json)
   │
   ▼  [Stage 1 · Electrical Frontend]
Semantic Netlist IR   ◀── ERC lints attach HERE (voltage domains, shorts, floating pins, BOM)
   ├──▶ sculta-route + sculta-scene2d ──▶ Readable Schematic (.svg / .pdf / .kicad_sch + PNG proof)
   │
   ▼  [Stage 2 · 2.5D Placement Solver]
Placed Board IR       ◀── Placement lints attach HERE (courtyards, proximity, block isolation, 3D fit)
   ├──▶ .sculta-meta.json (keepouts_3d ↔ 3D sculta) + unrouted .kicad_pcb (deterministic UUIDs)
   │
   ▼  [Stage 3 · Pluggable Routing & Pours]
   │  3a. Physics-critical pre-router (hot loops, decoupling stubs, crystals, diff pairs — locked)
   │  3b. General signal router (pluggable: pure-Rust Pathfinder OR Specctra DSN/SES / manual KiCad)
   │  3c. 2.5D copper zone pours + return/thermal stitching vias
   ▼
Routed Board IR       ◀── DRC + Physics-Proxy lints attach HERE (also accepts external .kicad_pcb + sidecar)
   └──▶ .kicad_pcb, Gerber/Excellon, SPICE, top/bottom PNG proofs (via sculta-scene2d)
        └──▶ Independent external oracle: kicad-cli ERC/DRC (Layer 1) + EE blind review (Layer 4)
```

| Stage | Internal IR | Attached Lints | Swappable / Standalone Seam |
| :--- | :--- | :--- | :--- |
| **1. Electrical Frontend** | `Semantic Netlist IR` (`sculta_eda_netlist_ir`) | `ERC_ERROR` (floating inputs, output shorts, voltage-domain mismatches, missing power flags, decoupling declarations) + BOM | Consumes closed-world typed part catalog; emits schematics via `sculta-route` + `sculta-scene2d` and hands netlist IR to Stage 2 |
| **2. 2.5D Placement Solver** | `Placed Board IR` (`sculta_eda_board_ir`, pre-route) | Courtyard non-overlap, block partitioning (`analog`/`switching`/`rf`), proximity budgets, mechanical edge pins, 3D enclosure clearance | Accepts optional `layout.lock.json` & enclosure `board_outline`; emits `keepouts_3d` ↔ 3D `sculta` and deterministic-UUID unrouted `.kicad_pcb` |
| **3. Pluggable Routing & Pours** | `Routed Board IR` (`sculta_eda_board_ir`, post-route) | Pre-route locks + congestion/rip-up diagnostics + pour island/connectivity checks | 3a critical pre-routes; 3b swaps between pure-Rust Pathfinder, Specctra `.dsn`/`.ses` (e.g., Freerouting), or manual KiCad routing; 3c 2.5D polygon pours |
| **4. Physical & Physics-Proxy Audit** | `Routed Board IR` *(native or imported `.kicad_pcb` + `.sculta-meta.json`)* | `DRC_ERROR` + physics-proxy checks (`RETURN_PATH_SPLIT`, `HOT_LOOP_AREA`, `DECOUPLING_IMPEDANCE`, `DIFF_PAIR_SKEW` / `UNCOUPLED_LEN`, `CROSSTALK_RUN`, `KELVIN_TOPOLOGY`, `VIA_AMPACITY`) | Runs identically on internal builds or externally/human-routed `.kicad_pcb` files paired with the `.sculta-meta.json` electrical-intent sidecar |

---

## 3. Phased Delivery (`3A.1` → `3A.2`) & Verification Contract

- **`3A.1` (v1 — Semantic & Audit Foundation):** Stages `1 + 2 + 4` plus Specctra `.dsn`/`.ses` and deterministic-UUID KiCad export. Delivers the grounded typed part catalog, `Semantic Netlist IR` ERC, readable schematic projection, 2.5D constrained placement, bidirectional 3D `sculta` enclosure loop, and physics-proxy auditing over routed boards without blocking on a custom multi-layer autorouter.
- **`3A.2` (v2 — Self-Contained Pure-Rust Routing):** Stage `3` pure-Rust physics-critical pre-router, Pathfinder general PCB router, and 2.5D copper pour engine—completing zero-install end-to-end browser WASM synthesis alongside 3D `sculta` WASM ([11-wasm-browser-target-plan.md](./11-wasm-browser-target-plan.md) §3.3).
- **Verification Contract:**
  - **Layer 1 (Independent External Oracle):** `100%` headless `kicad-cli` ERC/DRC pass plus zero Layer 1 physics-proxy violations across 15 reference boards (power, MCU+USB-C, sensor breakout, 4-layer mixed-signal).
  - **Layer 4 (Holistic Engineering Review):** Non-author blind EE rubric checking schematic readability, placement partitioning, and return-path soundness—routing shortfalls back into Layer 3 defaults/solver weights rather than dogmatic Layer 1 errors.

---

## 4. Deferred Stage 3A Kickoff Decisions (Non-Blocking for Stage 2)

- Exact `Sculta-Pipe` EDA ergonomics borrowed from `atopile`, `tscircuit`, and `JITX` (interfaces, traits, parametric tolerance assertions) while keeping syntax/evaluation strictly Sub-Turing (`total_bounded`).
- Minimal KiCad `.kicad_sym` / `.kicad_mod` seed library bundle for zero-install WASM lazy loading via `AssetStore`.
- Empirical completion, runtime, and physics-proxy comparison between the pure-Rust Pathfinder router (`3A.2`) and native Specctra/Freerouting (`3A.1`) across the 15 reference boards.
