# The Atlas Machine: Reverse-Engineering Vax Atlas v2.31 into a Repeatable Pipeline

Prepared 18 Dec 2026 from two read-only forensic passes over the locked milestone \`vax_atlas_v1_upgraded/v231_MILESTONE_LOCKED/\` (Vax Atlas / Evidence Web v2.31 and Evidence Dossier v3.6, commit \`bbb5cd6\`), the build and layout scripts in \`vax_atlas_v1_upgraded/\` (\`src/\`, \`v222_work/\` to \`v231_work/\`), and the xarchive export on the box. All 13 locked files pass \`SHA256SUMS\`. Nothing in either locked folder was modified.

Every count, ratio, coordinate, and formula in Sections 1–2 was measured directly from the locked files. Everything marked **proposal** in Sections 3–7 is the architecture for the repeatable Atlas Machine.

---

## 1. Forensic Retrospective: Vax Atlas v2.31 & Evidence Dossier v3.6

### 1.1 Michael's four analytical steps — and why every folder is a snowflake

1. **Deep read.** Read every post in the folder closely.
2. **Main categorical groups.** Sort the entire folder into its largest thematic groups.
3. **The asymmetric group.** Weigh how the groups relate and whether they form a sequence or pattern. In the Vax folder, one group was not like the others; thinking through how and why produced the design where the other five orbit #6 in sequence.
4. **Patterns within patterns.** A second-order read surfaced repeating tags and cross-cutting ties, giving rise to the outer ring of 11 players connecting actors, products, and concepts across the map.

**Architectural clarification (every folder has its own shape):** The 5-around-1 hub-and-orbit pattern is **unique to the Vax folder**. Each folder's macro-pattern is like a **snowflake or fingerprint** — unique to its own evidence and group relationships. The Atlas Machine therefore separates:

- **What repeats for every folder:** ingest, local extraction and tagging, statistical X-Ray diagnostics, containment-guarded dot physics, uniform encoding, live-recounted overlaps, the Dossier companion, the \`#Sxxx\` hash bridge, the 5-theme offline HTML shell, and the Playwright QA gate.
- **What is decided fresh for every folder:** the display topology itself, designed in a deliberate human + AI creative-consideration stage after reading that folder's X-Ray, and encoded as a standalone \`topology_spec.json\`.

Vax's 5-around-1 orbit + 11-player outer ring is **one instance** of a topology, not a universal template.

### 1.2 The hidden engineering layers

| Layer | Measured behavior in v2.31 / v3.6 | Where it lives |
|---|---|---|
| Post data model | 236 posts. Atlas \`DATA.sources\` carries 72 fields per post; Dossier carries 65 (dropping \`is_witness\`, \`sort_score\`, \`broad_case_ids_prior\`, \`case_ids\`, \`product_linked_chapters\`, \`is_product_primary\`). \`board_label\` diverges on 9 posts. | \`const DATA\` in both files |
| Analysis layer | \`window.__UP\` holds 236 entries: reply count \`r\`, 539 extracted statements \`a\` (quote \`q\`, restatement \`w\`, keywords \`k\`, shape \`sh\`, voice \`v\`, attribution \`at\`, flag \`t\`), and captured replies \`v\` (\`n\` total). 102 posts have 3 statements, 101 have 2, 31 have 1, 2 have 0. | Both files |
| Regions & subtopics | 6 chapters (\`history\`, \`trial\`, \`comparative\`, \`autism\`, \`acute\`, \`institutional\`) with thesis, question, and tour copy. 18 subtopics (3 per chapter) in \`HUB_BLUEPRINTS\`, assigned at page load by keyword match. | Atlas |
| Multi-membership | \`VENN.place[id]\` assigns 1 region (164 posts) or 2 regions (72 posts). First entry always equals home chapter and \`BAKED_POS[id].c\`. | \`const VENN\` |
| Overlap pills | 10 lenses (5 ring neighbours + 5 centre spokes). Pill numbers are **recounted live at draw time** from \`BAKED_POS\`; stored \`shared\` values are stale. | \`drawVennLabels()\` |
| Dual-channel dots | Size = percentile composite of popularity, supporting replies, and relevance; colour = 9 content types. Mode switch (Content type / Role / 3D reference) persisted in \`vaxAtlasV1.web.v2_22.dotmode\`. | \`DOT_SIZE\`, \`DOT_STYLE\`, \`CONTENT_TYPE\` |
| Unified selection | Clicking a dot, region, product circle, overlap pill, or legend colour drives the same "What you selected" panel; each new selection clears the previous one. | Main script + \`v228-color-select-js\` |
| Relationship layout | Fixed \`BAKED_POS\` computed offline by a seeded constrained force layout (\`rel_layout_v226.py\`) with hard containment checks. Identical in v2.28 and v2.31. | \`const BAKED_POS\` |
| Polygon geometry | Five outer label circles sit at radius 520.0 around (770, 485) at −162°, −90°, −18°, 54°, 126° (exact 72° pentagon). Measured screen spread at 1440: **0.012 px**. | \`chapterPositions\`, \`V226_ANCHOR\` |
| Outer player ring | 11 product circles on one ring of radius 889.0, spaced 32.7° apart from −155.8°, ordered by connectivity, all sharing one uniform radius. | \`casePositions\`, \`VENN.ringR\` |
| Dual view & hash | Atlas (spatial web) + Dossier (linear outline) linked by \`#Sxxx\` (\`/^#s(\\d{3})$/i\`) via the top-bar \`Map \\| Dossier\` switcher, per-post buttons, and hash-preserving redirects. Verified 236/236 both ways. | Both files + \`v230-ui-js\` |
| Guided tour | 6 stops in reading order with \`chapterCopy\`, eased camera pan/zoom, Previous / Next / Exit, keyboard arrows. | Upgrade script |
| Mobile ergonomics | Bottom sheet (\`peek\` / \`half\` / \`full\`), Filters drawer, source drawer, one-row top bar at 390 and 375 px. | Mobile CSS/JS + \`v230-ui-js\` |
| Themes & offline | 5 skins (Editorial Broadsheet default, Original, Museum Monograph, Research Journal, Swiss International), zero-flash head boot script, 18 CSS tokens, shared key \`vax_atlas_theme_v1\`. Zero external scripts, styles, fonts, or CDNs. | \`v229-themes\`, \`v229-theme-js\` |

### 1.3 The structural skeleton of the 236 Vax posts (second-pass forensic metrics)

#### A. Mathematical proof of the asymmetric hub (why Institutional Deception earned the centre)

In 2D placement (\`VENN.place\`), **60 of the 72 dual-region posts (83.3%) touch Institutional Deception** (\`acute+institutional\` 16, \`trial+institutional\` 12, \`autism+institutional\` 12, \`comparative+institutional\` 12, \`history+institutional\` 8), while only 12 (16.7%) sit between two outer chapters (\`acute+autism\` 7, \`autism+comparative\` 3, \`comparative+trial\` 1, \`acute+history\` 1).

Even more revealing is the unconstrained Stage-2 bridge graph (\`region_stage2_v222\` home + all bridges):

| Chapter | Home posts | Inbound bridges (from other chapters) | Outbound bridging home posts | Inbound / Outbound sink ratio | Total posts touched (% of 236) | Dual-placed share (of 72) |
|---|---:|---:|---:|---:|---:|---:|
| **Institutional Deception** | 52 | **108** | 26 (50.0%) | **4.15 : 1** | **160 (67.8%)** | **60 (83.3%)** |
| Infant Death / Acute Harm | 55 | 31 | 42 (76.4%) | 0.74 : 1 | 86 (36.4%) | 24 (33.3%) |
| Autism / Neurodevelopment | 42 | 33 | 37 (88.1%) | 0.89 : 1 | 75 (31.8%) | 22 (30.6%) |
| Vaxxed vs. Unvaxxed | 33 | 38 | 25 (75.8%) | 1.52 : 1 | 71 (30.1%) | 16 (22.2%) |
| Trial / Testing Failure | 36 | 33 | 35 (97.2%) | 0.94 : 1 | 69 (29.2%) | 13 (18.1%) |
| Historical Narrative Collapse | 18 | 3 | 14 (77.8%) | 0.21 : 1 | 21 (8.9%) | 9 (12.5%) |

Institutional Deception receives **2.8× to 36× more inbound bridges** than any other chapter, touches **67.8% of the entire corpus**, and has the **lowest outbound bridge rate (50.0%)** paired with a **4.15:1 inbound sink ratio**. That is the exact quantitative signature of a gravitational choke point: the five outer lines of evidence flow *into* Institutional, not the reverse.

#### B. Subtopic (\`HUB_BLUEPRINTS\`) skew and silent keyword fallback

Re-running the Atlas's exact \`buildHubs()\` keyword-scoring function on the 236 posts reveals a major hidden defect of runtime heuristic assignment:

- **54 posts (22.9%) match zero keywords** and silently fall back to each chapter's first listed subtopic (\`best = list[0]\`).
- **2 of the 18 subtopics are completely empty (0 posts):** \`comp-patterns\` (*Cohorts / outcome patterns*) and \`aut-neuro\` (*Brain inflammation / markers*).
- **Severe concentration in first-listed subtopics:** \`aut-schedule\` absorbs **39 of 42** autism posts (92.9%), \`comp-cohort\` absorbs **29 of 33** comparative posts (87.9%), and \`inst-conceal\` (*Buried studies / suppression*) receives only **2** posts while \`inst-capture\` takes 29 and \`inst-incentives\` takes 21.

**Lesson for the machine:** Subtopics must be assigned explicitly in Layer 1 and verified for coverage in the Corpus X-Ray — never inferred by a silent \`list[0]\` substring fallback at render time.

#### C. Outer-ring product ties (bipartite cross-cut density)

Across the 11 outer-ring products (\`case_ids_v21\` intersected with \`productCases\`):

- **128 posts (54.2%)** link to 0 outer-ring products, **88 (37.3%)** link to 1 product, and **20 (8.5%)** link to 2+ products (up to 8 on one post). Across all 17 Dossier \`case_defs\`, 115 link to 0, 88 to 1, and 33 to 2+.
- **Cross-chapter reach of the 11 players:**
  - **6/6 chapters:** \`mmr\` (33 posts), \`hep-b\` (14)
  - **5/6 chapters:** \`flu\` (24), \`dpt\` (17), \`covid-pfizer\` (15), \`gardasil\` (7)
  - **4/6 chapters:** \`schedule\` (24), \`menb\` (6)
  - **2/6 chapters:** \`shingrix\` (4), \`vaxelis\` (3)
  - **1/6 chapters:** \`anthrax\` (2 — Institutional only)

Eight of the 11 players genuinely cross-cut 4–6 chapters; three (\`shingrix\`, \`vaxelis\`, \`anthrax\`) span only 1–2 chapters. Measuring **bipartite cross-cut reach** (posts × chapters spanned) in the X-Ray separates true peripheral ring actors from single-chapter subtopics.

#### D. Dot sizing, missing-reply skew, and the narrow-lens geometry behind S088 / S222

- **Formula:** \`r = 4 + 10.5 × size_u^0.6\` (range 4.0–14.5, max error 0.0052). \`size_u\` is the percentile rank of \`0.35·popularity + 0.30·supporting_replies + 0.35·relevance\`.
  - Popularity = percentile of \`log1p(likes + 2·reposts + 3·bookmarks + 2·quotes + views/50)\`.
  - Supporting replies = percentile of \`0.6·(supporting/captured) + 0.4·min(log1p(supporting)/log1p(12), 1)\`.
  - Relevance = percentile of \`0.30·importance/5 + 0.25·strength/5 + 0.20·directness/5 + 0.10·clarity/5 + role_bonus\` (anchor 0.15, bridge 0.10, else 0.05).
- **Measured skew from missing replies & schema drift:**
  - 134 posts with captured replies: \`size_u\` mean **0.537** (median **0.547**), \`r\` mean **10.92** (median **11.31**).
  - 102 posts without captured replies: \`size_u\` mean **0.451** (median **0.398**), \`r\` mean **10.08** (median **10.04**) — a **−0.149 median \`size_u\` gap**.
  - Why? Not only were replies missing, but 91 of those 102 posts were added in v2.22 using a *different relevance proxy* (\`home_score/3\` + \`claims/4\` instead of the 4-part v2.21 rubric), producing measurable **schema-generation drift** inside the dot radii.
- **Why S088 and S222 needed manual caps (\`V224CAP = {S088: 8.2, S222: 6.5}\`):**
  - \`S088\` (\`comparative + trial\`): uncapped \`r = 14.15\` (diameter 28.30), but the entire geometric width of the \`comparative + trial\` lens is only **20.38 map units** (max possible radius inside both rims with 1-unit margin = 9.19).
  - \`S222\` (\`history + acute\`): uncapped \`r = 11.50\` (diameter 23.00), but the entire geometric width of the \`history + acute\` lens is only **17.10 map units** (max possible radius with 1-unit margin = 7.55).
  - Both caps were symptoms of solving region overlap geometry before checking the largest dot that must sit inside each lens.

#### E. The exact 9 divergent \`board_label\`s (forensic proof of in-place HTML regex drift)

Comparing Atlas \`DATA.sources\` vs. Dossier \`DATA.sources\` reveals **9 posts** with different \`board_label\` strings: \`S001\`, \`S059\`, \`S060\`, \`S081\`, \`S125\`, \`S130\`, \`S140\`, \`S167\`, \`S227\`. Every single divergence came from an in-place string replacement on the Atlas HTML that swapped \`claim\`/\`claims\` → \`statement\`/\`statements\` or \`point\`, without updating the Dossier copy — in some cases breaking grammar (\`S059\`: *"13 vaxxed-vs-unvaxxed studies statement vaccinated children are sicker"*) or mutating a quoted title (\`S140\`: *"Aaron Siri Debunks the Statement..."*). This is the clearest proof of why both views must compile from one canonical IR and never be regex-patched in place.

#### F. Temporal concentration & content-type palette

- **Temporal cadence:** 236 posts span 2025 (70 posts) and 2026 (166 posts) at a steady monthly cadence (top months: Nov 2026 = 28, Jul/Jun/Feb 2026 = 18 each, Apr/Jan 2026 & Dec/Sep 2025 = 17 each). Because there is no single-event burst, a timeless spatial topology fits Vax far better than a chronological timeline.
- **Content-type palette (9 types, 81 posts also carry a secondary type):** \`data_study\` #4DA6FF (69), \`commentary\` #F178B6 (38), \`historical_record\` #B08A5A (30), \`concealment_conflict\` #C77DFF (28), \`personal_account\` #FF9F43 (22), \`doctor_statement\` #FFE14D (16), \`official_record\` #E8E4DA (13), \`legal_action\` #FF6B6B (12), \`policy_mandate\` #2ED9A3 (8).
- **Relationship layout (\`rel_layout_v226.py\`):** Pair weight \`3.0·same_subtopic + 2.0·shared_product + 0.8·same_content_type + 2.5·tag_Jaccard + 1.0·shared_secondary\`. Checked on locked \`BAKED_POS\`: **0 dots outside target regions, 0 entering non-target regions, 0 overlapping pairs**.

---

## 2. Why This Format Works: The Dual-Projection Evidence Instrument

Every complex research folder faces a classic tension: **spatial maps** excel at showing simultaneous relationships, relative density, bridges, and peripheral actors, but are poor for linear walkthroughs; **linear outlines** excel at sequenced reading and referencing receipts, but hide cross-cutting geometry.

Vax Atlas v2.31 + Dossier v3.6 resolves this by treating both files as **two synchronized projections of the same atomic corpus**, locked together by \`#Sxxx\` IDs:

- **Projection 1 — Spatial Topology (Atlas):** Shows the macro pattern, cluster weights, overlap lenses, and peripheral actors at a glance.
- **Projection 2 — Linear Spine (Dossier):** Presents the same posts in sequenced chapters (3 lead posts, up to 8 supporting posts, a 4-post data/studies/medical-voice strip, product chips, and full searchable archive) for step-by-step reading and sharing.

Together they create a **Three-Zoom Reading Experience**:

1. **5-Second Macro (Silhouette):** The reader immediately grasps the folder's structural thesis from geometry alone — in Vax, five outer lines of evidence converging on one central choke point, framed by an outer ring of recurring products.
2. **30-Second Meso (Lenses, Spokes & Filters):** Clicking a region, an overlap pill ("posts in both"), a peripheral actor, or a content-type colour dims the rest of the map and populates the inspector with the exact slice of posts.
3. **5-Minute Micro (Verbatim Receipt & Dossier):** Clicking any dot opens the verbatim post text, media, extracted statements, captured replies, original X link, and a one-tap \`#Sxxx\` jump into the full Dossier outline.

---

## 3. Non-Negotiable Invariants & Cartographic Discipline

### 3.1 The 15 invariants

1. **Exact symmetry where declared.** In Vax, the 5 outer label circles sit on radius 520.0 at 72° steps (measured spread 0.012 px at 1440).
2. **Uniform label circles.** Repeated group labels share one size per view, sit fully inside their region, and carry name + count with no plate box.
3. **Uniform peripheral circles.** All outer-ring players share the largest radius any of them needs.
4. **Single occurrence, strict containment.** One dot per post, fully inside every assigned region and outside every other, 0 dot-dot overlaps, clear of labels and pills.
5. **Overlaps mean shared posts — and fit their largest dot.** Draw an overlap only where posts are shared, and size its minimum width to \`>= 2·max_dot_r + 2·margin\` so manual per-post radius caps are never needed.
6. **Region size follows post count.** Scale area toward post count, preserve strict rank order, and report area-per-post for every region.
7. **Nearby means related.** Dot coordinates reflect subtopic, actor, content-type, and tag similarity, verified by kNN-relatedness metrics.
8. **Unified selection model.** Dots, regions, peripheral nodes, overlap pills, and legend colours all drive one panel and mutually clear.
9. **Two views, one ID space.** Every post has one canonical ID; every cross-link carries \`#Sxxx\` both ways; redirects preserve hashes.
10. **Offline single files.** Zero external CDNs, fonts, or scripts.
11. **Faithful, neutral framing.** State, tag, label, and sort what the posts say without adding judgments or hedging about whether they are right.
12. **Mobile one-row top bar.** Filters, \`Map | Dossier\`, Theme, and info fit on one row at 390 and 375 px; Theme stays behind drawers and sheets.
13. **Automated gate + human visual inspection.** Run Playwright checks, then visually inspect screenshots before shipping.
14. **Locked milestones stay read-only.** Build all future changes on copies.
15. **The topology belongs to the folder.** No folder inherits Vax's 5-around-1 orbit by default; the shape is chosen in Stage 2b and written to \`topology_spec.json\`. *(Rules 1–3 are Vax-specific instances of the universal rule that repeated elements of the same kind share one size and alignment rule; Rules 4–14 apply to every topology.)*

### 3.2 Aesthetic & cartographic discipline ("Every Pixel Earns Its Ink")

Why the Editorial Broadsheet and Museum Monograph skins read like published reference works rather than generic dashboards:

- **Figure-ground restraint:** Quiet, low-chroma paper or darkroom backgrounds (\`#F6F3EC\` / \`#0C0C0E\`) let high-signal categorical dot colours carry meaning without visual noise.
- **Typographic hierarchy over chrome:** Clear serif/sans contrast, generous spacing, and hairline borders replace heavy drop shadows and nested boxes.
- **Uniform micro-symbols:** Equal-radius label circles and peripheral nodes prevent visual bias from label text length.
- **Encoded into compiler tokens:** Every future Atlas inherits the 18-variable CSS token contract (\`--bg\`, \`--panel\`, \`--text\`, \`--gold\`, etc.), zero-flash head boot, and WCAG contrast verification across all 5 skins so museum-grade polish is the default output, not a late-stage rescue.

### 3.3 Subtle catches fixed by the new architecture

| Catch in locked v2.31 / v3.6 | Root cause | Fix in the Atlas Machine |
|---|---|---|
| Stale \`VENN.lenses[].shared\` (e.g. history+trial stored 1 vs live 0) | Stored counts weren't refreshed after final layout | Compute lens counts from final \`BAKED_POS\` at compile time; gate checks pill text == geometric count |
| 9 divergent \`board_label\`s between Atlas & Dossier | In-place HTML regex swap of \`claim\` → \`statement\` on Atlas only | Never regex-patch HTML; compile both views from one \`corpus_ir.json\` |
| \`implication_v21\` printed in Dossier drawer (145 posts) & hidden \`safe_framing_v21\` | Legacy v2.1 framing strings carried forward | Drop both fields from \`corpus_ir.json\` and templates; show verbatim post text, statements, and replies |
| 54 zero-keyword subtopic fallbacks & 2 empty subtopics | Runtime substring matching in \`buildHubs()\` | Assign subtopics in Layer 1; X-Ray flags empty or >60%-skewed subtopics |
| −0.149 median \`size_u\` drop on 102 missing-reply posts | v2.22 added 91 posts with a different relevance proxy and no captured replies | Availability-weighted scoring on one uniform Layer 1 rubric across all posts |
| Manual radius caps \`S088: 8.2\`, \`S222: 6.5\` | Lenses narrower (20.38, 17.10) than uncapped dot diameters (28.30, 23.00) | Geometry solver enforces \`lens_width >= 2·max_dot_r + 2·margin\` |
| Stale Atlas \`<title>\` ("V2.28") & rough region sizing | Hand-edited title; exponent-compressed region circles | Compiler stamps \`<title>\` from build config; region area target reported per post |

---

## 4. The Zero-Drift Provenance Stack (Increasing Resolution Without Drift)

To increase analytical resolution over time — adding better transcripts, sharper entity extraction, or deeper subtopics — **without** introducing silent drift, the Atlas Machine enforces a strict **4-Layer Architecture**:

\`\`\`
Layer 0: Immutable Source Atoms   (stage0_atoms.jsonl — verbatim xarchive posts, IDs, metrics, media; NEVER mutated)
   │
   ▼
Layer 1: Versioned Signal Passes  (signals/*.jsonl — local RTX 4070 sidecars keyed by tweet_id + prompt_hash + model_id)
   │  deterministic merge + diff report + uniform availability-weighted scoring
   ▼
Layer 2: Single Canonical IR      (corpus_ir.json — ONE source of truth for BOTH Atlas and Dossier)
   │
   ├──► Stage 2a: Automated Corpus X-Ray (quantitative diagnostics + outlier report)
   │         │
   │         ▼
   │    Stage 2b: Bespoke Creative Consideration (human + AI) ──► Layer 3: topology_spec.json
   │                                                                    │
   └───────────────────────────────┬────────────────────────────────────┘
                                   ▼
                        Stage 3: atlas_machine.py ──► Stage 4: Playwright QA Gate ──► Atlas + Dossier
\`\`\`

- **Layer 0 (Immutable Source Atoms):** Verbatim post text, author metadata, timestamps, raw engagement metrics, media URLs, and quoted-tweet context from xarchive. Treated as read-only evidence; never overwritten by downstream passes.
- **Layer 1 (Versioned, Auditable Signal Passes):** Every local RTX 4070 pass (OCR/transcripts, statement extraction, content type, entities/actors, subtopic, theme candidates) writes an append-only JSONL sidecar keyed by \`(tweet_id, pass_name, prompt_hash, model_id)\`. Re-running a pass on better prompts produces a **diff report** (how many posts changed, which IDs moved) so resolution increases transparently without silent drift. Scoring uses **availability-weighted normalization** on one uniform rubric so missing optional signals (like uncaptured replies) never penalize a cohort.
- **Layer 2 (Single Canonical IR — \`corpus_ir.json\`):** Deterministic merge of Layer 0 + approved Layer 1 passes. **Both** the Atlas and the Dossier compile exclusively from this single file, eliminating cross-view divergence forever.
- **Layer 3 (Bespoke Topology Spec — \`topology_spec.json\`):** Cleanly separated from the corpus data. Holds this folder's chosen visual geometry, regions, anchors, containment shapes, optional peripheral nodes, edges, and reading order.

---

## 5. The Atlas Machine Pipeline (5 Stages)

| Part | Stages | Repeats identically across folders? |
|---|---|---|
| **Repeatable Processing Engine** | Stage 0 ingest (Layer 0) → Stage 1 local RTX 4070 signal passes & merge (Layer 1–2) → Stage 2a Automated Corpus X-Ray → Stage 3 rendering/interaction primitives → Stage 4 Playwright QA gate | **Yes** |
| **Bespoke Creative Consideration** | Stage 2b human + AI design session reading the X-Ray to choose or invent this folder's topology (\`topology_spec.json\`) | **No** — decided fresh per folder |
| **Topology-Agnostic Compiler** | Stage 3 \`atlas_machine.py\` reading \`corpus_ir.json\` + \`topology_spec.json\` | **Yes** — draws whatever topology the spec describes |

*Compute split:* Plain deterministic code runs Stages 0, 2a, 3, and 4 (on the desktop where possible). Batch per-post reading and classification in Stage 1 runs locally on Michael's desktop **RTX 4070**. Cloud AI is reserved for Stage 2b high-level synthesis: reading the X-Ray, diagnosing the folder's structural logic, and designing its topology and taxonomy.

### Stage 0: Folder ingest & hygiene (deterministic → Layer 0)

Input: xarchive JSON (\`export_metadata\`, \`folders\`, \`bookmarks\`).
1. Filter by folder name/id and keep \`status == "available"\` (16,286 / 16,715 in the box export; unavailable rows have empty metrics).
2. Deduplicate by \`tweet_id\`; merge multi-folder membership.
3. Map metrics (\`likes\` → \`favorite_count\`, etc.), preserving \`quote_count: null\` when absent rather than fabricating 0.
4. Normalize media (select best mp4 variant + thumbnail), expand \`entities.urls\`, preserve \`quoted_tweet\` text.
5. Emit \`stage0_atoms.jsonl\` + ingest hygiene report.

### Stage 1: Local RTX 4070 signal passes & canonical merge (→ Layer 1 → Layer 2 \`corpus_ir.json\`)

- **Deterministic fields (code):** \`source_id\`, \`tweet_id\`, \`tweet_url\`, author, timestamps, verbatim text, media, raw metrics, \`engagement_total\`.
- **Local 4070 sidecars (reusing existing voices/media runs where present):** extracted \`statements\` (quote, restatement, keywords, voice, attribution), \`board_label\`, \`content_type\` (primary + secondary), \`role\`, \`entities\` (canonical actor/product/institution IDs), \`tags\`, candidate \`home\` + \`bridges\`, and explicit \`subtopic\` (no runtime keyword fallback).
- **Deterministic merge:** Produces \`corpus_ir.json\` (one clean dataset for both views, no topology baked in, no legacy framing strings).

### Stage 2a: Automated "Corpus X-Ray" (making creative consideration scientific)

Before any visual design begins, a Python diagnostic script runs on \`corpus_ir.json\` and outputs \`corpus_xray.md\` + \`corpus_xray.json\` with six quantitative tests:

1. **Category size balance:** Post counts, Gini/entropy balance, and subtopic coverage (flagging any empty or >60%-concentrated subtopic).
2. **Pairwise co-occurrence & bridge-post matrix:** Shared posts between every pair of categories (counting home + bridges), plus optimal cyclic ordering score if a ring is tested.
3. **Hub-centrality & sink test:** Inbound bridges, outbound bridge rate, inbound/outbound sink ratio, and total corpus touch % per category. *(Vax signature: Institutional Deception = 4.15:1 sink ratio, 67.8% corpus touch.)*
4. **Temporal concentration index:** Monthly/yearly distribution and burstiness score — distinguishes a **single-event timeline** from a **timeless thematic web** *(Vax: steady 17–28 posts/month across 2025–2026)*.
5. **Actor-to-category bipartite cross-cut score:** Ranks recurring actors/products/institutions by \`posts × chapters_spanned\`. Distinguishes true peripheral ring actors (spanning >=3–4 categories, like Vax's \`mmr\` and \`hep-b\` at 6/6) from local single-chapter subtopics (like \`anthrax\` at 1/6).
6. **Outlier & residual report:** Lists posts with 0 bridges, low category confidence, or multi-category ties (3+ bridges). Outliers frequently reveal a hidden category or a missing structural axis before the map is drawn.

### Stage 2b: Bespoke creative consideration + Structural Grammar of Topologies

Michael and the AI study the Corpus X-Ray and select — or invent — the display topology that faithfully expresses *this* folder's structural logic:

| Topology | X-Ray signature that points to it | Structural logic |
|---|---|---|
| **Hub-and-Orbit** *(Vax instance)* | One category has a high inbound sink ratio (>=2.5:1) and touches >50% of the corpus; remaining categories form a connected sequence | Multiple independent lines of evidence converging on one central choke point |
| **Causal Chain / Funnel** | High adjacent pairwise links along a 1D order, low non-adjacent links, no single central sink | A process, escalation, or multi-step sequence from origin to outcome |
| **Fault-Line / Two-Pole** | Two dominant categories with low direct overlap, separated by a dense set of bridge/contested posts in between | Competing factions, paradigms, or opposing institutional poles |
| **Concentric Depth (Layers)** | Categories nest by abstraction level (surface events → mechanisms → root incentives) with strong adjacent-layer links | Drilling down from visible symptoms to underlying architecture |
| **Chronological Spine + Echoes** | High temporal burstiness / distinct eras, with recurring themes echoing across time windows | An unfolding event history where past episodes recur later |
| **Matrix / Cross-Cut** | Two orthogonal axes (e.g., domain × mechanism) with dense cells across both dimensions | A taxonomy where intersection cells matter more than a single ring |
| **Invent a New One** | None of the above fits the X-Ray cleanly | Custom region shapes, anchors, and edges authored directly in \`topology_spec.json\` |

Michael signs off on the chosen topology, peripheral actor set (if any), reading order, and chapter copy before Stage 3 compiles.

### Stage 3: Topology-agnostic Python compiler (\`atlas_machine.py\`) — proposal

Reads \`corpus_ir.json\` + \`topology_spec.json\` + \`build.json\` and compiles both views from clean v2.31/v3.6 templates:

\`\`\`json
{
  "folder": "vax_atlas",
  "topology_kind": "hub_and_orbit | chain | fault_line | concentric | timeline | matrix | custom",
  "design_note": "Why this topology fits this folder's Corpus X-Ray",
  "regions": [{
    "id": "institutional", "label": "Institutional Deception", "role": "centre | member | pole | step",
    "shape": {"type": "circle | ellipse | polygon | custom", "params": {"cx": 770, "cy": 485, "r": 304.2}},
    "label_anchor": {"x": 770, "y": 485}, "label_group": "chapters"
  }],
  "geometry_helpers": [{"name": "regular_polygon | even_ring", "params": {}}],
  "overlaps": [{"regions": ["a", "b"], "draw": true, "min_width_rule": "2*max_dot_r+2*margin"}],
  "peripheral_nodes": {"enabled": true, "kind": "products | actors | tags", "nodes": [], "placement": {}},
  "edges": [{"from": "...", "to": "...", "type": "progression | burden | bridge"}],
  "reading_order": ["history", "trial", "comparative", "autism", "acute", "institutional"],
  "sizing": {"region_area": "proportional_to_posts", "dot_size": "availability_weighted_v2"},
  "dossier": {"chapter_order": ["history", "trial", "comparative", "autism", "acute", "institutional"]}
}
\`\`\`

- **Geometry from the spec, never hardcoded:** Every region provides its own containment test (circle, ellipse, polygon, or custom path). Regular-polygon and even-ring placement are optional helpers a spec may invoke, not baked-in assumptions.
- **Automatic lens-width guarantee:** Any occupied overlap lens is verified to be at least \`2·max_dot_r + 2·margin\` wide before dot layout runs, eliminating manual per-post radius caps.
- **Seeded force layout + containment verifier:** Ports \`rel_layout_v226.py\` with deterministic seed, verifies 0 outside / 0 intrusions / 0 overlaps, computes live lens counts, generates the Dossier in \`reading_order\`, injects the 5-theme zero-flash pack, stamps \`<title>\` from build version, and emits offline single files + hash-preserving redirects + \`build_report.json\`.

### Stage 4: Automated Playwright verification gate

Runs after every build on desktop (1440×900) and phones (390×844, 375×667) in Chromium and WebKit:
1. **Spec-driven geometry:** Anchors match \`topology_spec.json\`; declared symmetry/alignment rules pass (for Vax, pentagon spread); label circles inside regions; peripheral nodes uniform and aligned.
2. **Containment:** 100% of dots drawn, 0 outside target regions, 0 entering non-target regions, 0 dot-dot overlaps.
3. **Live overlap pills:** Every pill's displayed count equals a fresh geometric count from rendered dot coordinates.
4. **Bidirectional links:** 100% Atlas → Dossier and Dossier → Atlas \`#Sxxx\` resolution; redirects preserve hashes.
5. **Themes & stacking:** Default skin at \`DOMContentLoaded\`, all 5 skins switch cleanly, unknown/removed stored keys fall back, contrast passes in every skin, Theme button stays behind drawers and sheets.
6. **Responsive & hygiene:** One-row mobile top bar without clipping, desktop header within budget, zero external network requests, \`<title>\` matches build version, zero legacy framing strings rendered, plus screenshots for human review.

---

## 6. Strategic Horizon: Cross-Atlas Interlocking (From Snowflake Atlases to The Great Map)

Because every folder compiles from a standardized \`corpus_ir.json\` carrying **canonical entity IDs** (people, agencies, products, studies, events) and **immutable \`tweet_id\`s**, individual snowflake Atlases automatically interlock without ever sacrificing their unique visual shapes:

- **Cross-Atlas Wormholes:** When an actor (e.g., CDC, FDA, a recurring researcher, or a cross-posted tweet) appears in two different folder Atlases, the compiler can emit lightweight cross-atlas badges/links (\`other_atlas.html#Sxxx\` or \`#entity:cdc\`) automatically from a shared entity registry.
- **Zero visual homogenization:** Each folder keeps the bespoke topology that best explains its own evidence — Vax stays a 5-around-1 orbit, a historical folder can be a Chronological Spine, a polarized folder can be a Fault-Line — yet a reader can jump cleanly from a receipt in one Atlas into every other Atlas where that actor or post recurs.
- **The Great Map emerges bottom-up:** Instead of forcing thousands of disparate posts into one giant uniform grid, the Great Map becomes a **constellation of museum-grade snowflake Atlases** linked by a shared canonical entity & tweet index.

---

## 7. Concrete Build Gameplan (Next 3 Milestones)

1. **Milestone 1 — Zero-Drift Round Trip (Vax Atlas v2.31 / v3.6):** Extract the locked v2.31 Atlas and v3.6 Dossier into clean reusable templates, build a single \`vax_corpus_ir.json\` (reconciling the 9 divergent \`board_label\`s, dropping displayed \`implication_v21\` / \`safe_framing_v21\`, and fixing the stale \`<title>\` in the new copy only — never touching \`v231_MILESTONE_LOCKED/\`), write Vax's \`topology_spec.json\`, compile them back, and prove the Stage 4 gate passes with the locked benchmarks (0.012 px pentagon spread, 236 dots / 0 outside, 236/236 bidirectional links).
2. **Milestone 2 — Build the Atlas Machine:** Implement the repeatable engine (Stage 0 xarchive ingest → Stage 1 local RTX 4070 versioned sidecars + \`corpus_ir.json\` merger with availability-weighted sizing → Stage 2a automated Corpus X-Ray diagnostic script), finalize the \`topology_spec.json\` schema, build the topology-agnostic Stage 3 \`atlas_machine.py\` compiler (with optional polygon/ring helpers and automatic lens-width guarantee), and wire the Stage 4 Playwright gate.
3. **Milestone 3 — Second Folder & First Cross-Atlas Wormhole:** Run a second real Great Map folder end to end through Stages 0–2a, hold a Stage 2b bespoke creative-consideration session with Michael to invent/choose that folder's own snowflake topology (expecting it to look different from Vax's 5-around-1), compile and verify it, and test the first canonical entity/tweet wormhole linking the two Atlases.
