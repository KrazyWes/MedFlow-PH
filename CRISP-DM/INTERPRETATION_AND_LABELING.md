# Interpretation, per-cluster business naming, and upstream error tracing

This guide is the **meaning bridge** between **mathematical** cluster outputs (integer ids from step 04 on MinMax-scaled features) and **reader-facing** language: legends, thesis narrative, and analyst review. It complements `RUN_PIPELINE.md`, `MODELING_PHASE.md`, and `OUTPUT_LAYOUT.md` without changing pipeline behavior.

---

## What this document fixes (and does not)

**Fixes:** Generic cluster labels, unclear PCA axes, missing DBSCAN `-1` in YAML, mixing **upstream data/feature issues** with **labeling** mistakes, and the lack of a single interpretation workflow.

**Does not:** Replace or rewrite the MedFlow pipeline (`main.py`, `run_all.py`, steps 01–08, `_common.py` configs, or clustering algorithms). Remedies are **evidence-based naming** in [`cluster_business_names.yaml`](cluster_business_names.yaml), **methodology** here, and **light cross-links** in other docs.

**Principle:** Additive and conservative — preserve existing runs; re-validate names after `--fresh` or data changes.

---

## A. Glossary

- **Analytical lens / category:** One `DatasetConfig.name` (e.g. `DOH_C_overstocking`, `PhilGEPS_D_high_risk_shortage`). Each lens has its **own** feature matrix and clustering run.
- **Cluster id:** Integer label from k-means or DBSCAN (`0`, `1`, …; DBSCAN may include **`-1`** = noise). **Not** a business name.
- **Business name:** Human-chosen string in [`cluster_business_names.yaml`](cluster_business_names.yaml) for `(source, dataset, algo, id)`, resolved by [`cluster_business_names.py`](cluster_business_names.py) (`resolve()`). The same string appears in **all** figures that use `resolve()` for that id — including whole-dataset PCA scatter legends.
- **Placeholder:** String from [`sync_cluster_business_names_yaml.py`](sync_cluster_business_names_yaml.py) (e.g. `% of rows`) or `Cluster {id}` when YAML is missing. **Not** a final business name.
- **PCA scatter (2D/3D):** **Visualization only**; PCA is fit for display. **Do not** name clusters from visual “shape” alone without step 05 evidence.

---

## A2. “Cluster 0 / Cluster 1” vs real business names

**Are we stuck with “Cluster 0”, “Cluster 1” in legends?**

- **No.** Those strings are **not** the only option. They appear when `resolve()` has **no** non-empty YAML entry for `(source, cfg_name, algo, cluster_id)`: it falls back to **`Cluster {id}`** for non-noise ids and **`Noise`** for **`-1`** when unmapped (see `resolve()` in [`cluster_business_names.py`](cluster_business_names.py)).
- **When YAML contains a mapping** for that id, the legend (including **all** PCA scatter plots that use `resolve()` + `truncate_for_plot`) shows **that string** — lens-aligned wording, not generic `Cluster k`.
- **Workflow:** Fill YAML after reviewing step 05, then **re-run 06** and **08** so PNGs pick up names.
- **Length:** Very long YAML strings may still be **truncated** in plots per `truncate_for_plot()` (default max length 36), so keep names concise.

---

## A3. Pure math clustering and real-world business names

- **Step 04** is **unsupervised** and optimizes a geometric objective (k-means / DBSCAN) on the **given** feature matrix — in that sense it is **purely mathematical**.
- Those features are **not** arbitrary: they come from **step 02** and are chosen to represent **observable or policy-relevant constructs** for each lens (e.g. shortage proxy, overstock intensity, procurement scale).
- **Real-world business names** are grounded in: **(1)** step 05 **`feature_profiles`** (and per-cluster exports), **(2)** the **lens question**, **(3)** domain judgment. The math **finds** groups; **05 + YAML** **name** them for analysts without denying the mathematical basis.

---

## B. Where meaning enters vs math (Mermaid)

**Pipeline flow:**

```mermaid
flowchart LR
  raw[Raw data] --> s01[01 Cleaning]
  s01 --> s02[02 Features]
  s02 --> s04[04 Cluster ids]
  s04 --> s05[05 Evidence]
  s05 --> yaml[YAML business names]
  yaml --> s0608[06–08 Plots]
```

**Decision flow for naming:**

```mermaid
flowchart TD
  start[Need business name for cluster id]
  start --> sizes[Read cluster_sizes]
  sizes --> prof[Read feature_profiles]
  prof --> percl[Optional: per_cluster profiles]
  percl --> draft[Draft names]
  draft --> yaml[Edit cluster_business_names.yaml]
  yaml --> rerun[Re-run 06 and 08]
  prof --> upstream{Upstream data/features look wrong?}
  upstream -->|yes| fix125[Fix 01–05 first]
  upstream -->|no| draft
```

---

## C. Methodology — how to name each cluster (per lens, per algorithm)

Apply **separately** for each combination:

- **Source:** `DOH` or `PhilGEPS` (matches `resolve()` / `source_for_cfg_name`).
- **Lens:** each `DatasetConfig.name` (DOH A–E, PhilGEPS A–G) — see `RUN_PIPELINE.md` and `get_*_dataset_configs()` in [`_common.py`](_common.py).
- **Algorithm:** `kmeans` and `dbscan` **separately** (different partitions; **the same id number can mean different groups** across algorithms).

**Procedure (every lens × algorithm):**

1. **Confirm cluster ids present** — Read `this_datasets/{source}/04_clustering/clustering_{cfg}_kmeans.csv` (`cluster_kmeans`) or `*_dbscan.csv` (`cluster_dbscan`). List **unique** ids (including **-1** for DBSCAN if present).

2. **Size context** — Open `webp/.../05_cluster_analysis/{kmeans|dbscan}/{cfg}_cluster_sizes.csv`. Note **count** and **pct** per id.

3. **Statistical profile** — Open `{cfg}_feature_profiles.csv`. For **each** cluster row, compare feature columns to **other rows in the same file**. **Tie labels to the lens theme** — do not copy a generic label from another lens.

4. **Deep dive (optional, recommended for thesis)** — `webp/.../05_cluster_analysis/{kmeans|dbscan}/per_cluster/{cfg}/cluster_*_profile.csv` (and related exports).

5. **Draft business names** — Short; parallel structure within a lens when step 05 supports ordering. **DBSCAN -1:** name as noise/outliers only if profiles and domain support it; otherwise “noise” is still correct.

6. **YAML** — Edit [`cluster_business_names.yaml`](cluster_business_names.yaml) under `DOH` or `PhilGEPS` → `<DatasetConfig.name>` → `kmeans` or `dbscan` → integer key. **Same** mapping drives scatter and step 08 bundle figures — no separate “scatter name.”

7. **Regenerate figures** — `06_visualization_*` and `08_final_output_bundle_*`.

8. **Scatter sanity check** — PCA shows **separation** qualitatively; it **does not** define semantics. If separation looks odd, check **02** features and **04** params, not only the legend string.

---

## D. Lens-purpose table (anchor for naming)

| `DatasetConfig.name` | Thematic focus (naming should align) | Primary evidence (step 05) |
|----------------------|--------------------------------------|----------------------------|
| `DOH_A_distribution_recipient` | Per-recipient delivery / distribution intensity | `{cfg}_cluster_sizes.csv`, `{cfg}_feature_profiles.csv`, `per_cluster/{cfg}/` |
| `DOH_B_high_risk_shortage` | Shortage depth / risk signals | Same pattern |
| `DOH_C_overstocking` | Overstock intensity, volume | Same pattern |
| `DOH_D_inefficient_distribution` | Deliveries per unit quantity, inefficiency proxy | Same pattern |
| `DOH_E_unequal_supply_regions` | Regional spend / line inequality | Same pattern |
| `PhilGEPS_A_supplier_awardee` | Supplier concentration, region/mode mix | Same pattern |
| `PhilGEPS_B_medicine_procurement_pattern` | Procurement mode, funding, line mix | Same pattern |
| `PhilGEPS_C_distribution_recipient` | Recipient / line-scale distribution | Same pattern |
| `PhilGEPS_D_high_risk_shortage` | Shortage-risk proxy | Same pattern |
| `PhilGEPS_E_overstocking` | Overstock / procurement intensity | Same pattern |
| `PhilGEPS_F_inefficient_distribution` | Lines per unit quantity (efficiency proxy) | Same pattern |
| `PhilGEPS_G_unequal_supply_regions` | Award/line/budget inequality | Same pattern |

---

## E. K-means vs DBSCAN (avoid cross-bleed)

- **K-means:** Usually ids `0..k-1`; names should reflect **that** partition.
- **DBSCAN:** **-1** is noise; dense clusters may have **non-contiguous** ids. **Never** reuse k-means YAML names for DBSCAN without checking **DBSCAN** `feature_profiles` and sizes.

---

## F. When labels look wrong — upstream triage

| Symptom | Likely layer | First question to ask |
|---------|--------------|------------------------|
| Step 05 profiles empty or incoherent | 04 or 02 | Did MinMax features or clustering params change? |
| Profiles OK but legend text wrong | YAML only | Is `resolve()` key missing or typo for this id/algo? |
| Cluster shapes odd on PCA | 02 / 04 | Do `*_features_minmax.csv` columns and ranges look sane? |
| Wrong universe (e.g. wrong agencies) | 01 | Did filters, merges, or ID logic change row population? |
| Conceptual mismatch with research question | Design / lens | Is this lens the right construct? |

**Rule of thumb:** If step 05 profiles are inconsistent or empty, fix **04** or **02** before spending time on YAML. If only legend text is wrong but profiles are clear, **YAML only**.

---

## G. Logs and reproducibility

- Logs: `webp/logs/{DOH|PhilGEPS}/` per step (`*_terminal.txt`).
- **Partial runs** can leave stale 06/08 PNGs — compare file timestamps to the latest step logs when something “does not update.”

---

## H. Explicit non-goals

- The pipeline does **not** output thesis-grade business names from cluster id alone.
- **Scatter plots** do **not** replace step 05 for interpretation.

---

## I. Worked examples (illustrative only)

*Confirm cluster sizes, feature directions, and wording against your actual step 05 CSVs for that run; numbers below are patterns, not guaranteed facts.*

**I1. DOH overstocking — k-means (two clusters)**  
Suppose `DOH_C_overstocking` k-means has ids `0` and `1`; `cluster_sizes` shows id `0` as majority; `feature_profiles` shows id `1` higher on overstock-related columns than id `0`.

```yaml
DOH:
  DOH_C_overstocking:
    kmeans:
      0: "Majority segment — moderate overstock signal"
      1: "Smaller segment — higher overstock intensity"
```

Same strings appear on step 06 `*_pca_2d.png` and step 08 `cluster_scatter_pca2d.png` legends.

**I2. PhilGEPS shortage-risk — k-means**  
For `PhilGEPS_D_high_risk_shortage`, stress **shortage/risk** features from **that** lens’s `feature_profiles`, not labels copied from another dataset. Example contrast *only if profiles support it:* `0: "Lower modeled shortage-risk profile"` / `1: "Higher modeled shortage-risk profile"`.

**I3. DBSCAN including noise `-1`**

```yaml
    dbscan:
      -1: "DBSCAN noise / sparse outliers"
      0: "Dense cluster A"
      1: "Dense cluster B"
```

Do not label `-1` as a substantive segment unless step 05 + domain justify it.

**I4. Anti-patterns**

- Do **not** name clusters from **PCA blob position** alone (“top-left cluster”).
- Do **not** reuse **PhilGEPS** shortage YAML text for **DOH** overstocking (or swap k-means vs dbscan blocks) without re-reading **that** algorithm’s profiles.

**I5. Thesis-style sentence (template)**  
*“K-means partitioned `[DatasetConfig.name]` into k groups on MinMax-scaled features; cluster id `j` (n = …, …% of rows) is characterized by higher/lower [feature] per step 05 `feature_profiles`; we label it ‘…’ in `cluster_business_names.yaml` for all figures.”*

---

## J. When clustered results “fail” or look meaningless

**Why step 02 is often the prime suspect:** Step 04 clusters on `this_datasets/{source}/02_data_transformation/clustering_*_features_minmax.csv`. Whatever is wrong in feature engineering and scaling is what the algorithms optimize. They can run “correctly” and still yield **misleading segments** if inputs are wrong.

**Why failure is not always step 02**

- **01:** Biased population (filters, drops, ID logic).
- **04:** Poor **k** or **eps** / noise behavior.
- **Research design:** The lens may not capture the construct you want.

**Suggested investigation order**

1. **05** — Do `feature_profiles` show coherent differences between ids?
2. **04** — Re-check tuning artifacts and `MODELING_PHASE.md` metrics; compare k-means vs DBSCAN.
3. **02** — Audit feature definitions and `*_features_minmax.csv`.
4. **01** — Row counts, filters, merge keys.

**Takeaway:** *Bad YAML makes legends wrong; bad **02** (or 01/04) can make **clusters** wrong.*

```mermaid
flowchart TD
  badClusters[Clusters look wrong]
  badClusters --> check05[Step05 profiles coherent?]
  check05 -->|no| check04[Step04 tuning and params]
  check04 --> check02[Step02 features minmax and engineering]
  check02 --> check01[Step01 cleaning and population]
  check05 -->|yes| maybeYAML[Maybe legend or narrative only]
```

---

## K. Reference business-name candidates (DOH A–E, PhilGEPS A–G)

**Disclaimer:** *Derived from step 05 `*_cluster_sizes.csv` and `*_feature_profiles.csv` in this repo at documentation time. Re-validate after `--fresh` or data changes.*

### K0. Scatter plots and YAML coverage

The **same** mapping as `resolve()` reading [`cluster_business_names.yaml`](cluster_business_names.yaml) drives legends on:

- **Step 06:** `webp/.../06_visualization/{kmeans|dbscan}/{DatasetConfig.name}_pca_2d.png`, `*_pca_3d.png`
- **Step 08:** `webp/.../08_output_to_use/{kmeans|dbscan}/{slug}/cluster_scatter_pca2d.png`, `cluster_scatter_pca2d_flagged.png`

For each `DatasetConfig` in `_common.py`, YAML should list **every** cluster id returned for that lens in **both** k-means and DBSCAN (including **-1** for DBSCAN when present), or legends fall back to `Cluster {id}` / `Noise`.

Implementation reference: [`cluster_business_names.py`](cluster_business_names.py).

### K1. DOH — reference tables

*`DOH_A_distribution_recipient`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Majority — lower per-recipient delivery intensity |
| k-means | 1 | Concentrated high-volume / multi-delivery segment |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Dense core — moderate delivery footprint |
| dbscan | 1 | Higher medicines/lines segment vs core |

*`DOH_B_high_risk_shortage`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Majority — moderate shortage-depth signal |
| k-means | 1 | Concentrated high-volume segment — lower shortage-depth |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Dense core — moderate shortage-depth |
| dbscan | 1 | Small segment — extreme shortage-depth signal |

*`DOH_C_overstocking`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Majority segment — moderate overstock intensity |
| k-means | 1 | Smaller segment — high volume and overstock intensity |
| dbscan | -1 | DBSCAN noise / low-density points |
| dbscan | 0 | Dense core — typical overstock profile |
| dbscan | 1 | Minimal-activity / low-footprint segment |

*`DOH_D_inefficient_distribution`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Majority — moderate delivery intensity |
| k-means | 1 | High-line segment — low deliveries-per-unit-qty (inefficiency signal) |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Dense core — moderate inefficiency proxy |
| dbscan | 1 | Low delivery footprint segment |
| dbscan | 2 | High inefficiency proxy segment |

*`DOH_E_unequal_supply_regions`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Majority — moderate spend and line mix |
| k-means | 1 | Higher spend and line-diversity segment |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Lower footprint segment |
| dbscan | 1 | Higher qty-per-unique-medicine segment |

### K2. PhilGEPS — reference tables

*`PhilGEPS_A_supplier_awardee`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Multi-region — small-value procurement mix (GOP) |
| k-means | 1 | NCR-concentrated supplier profile |
| k-means | 2 | Region IV-A concentrated profile |
| k-means | 3 | Region VII concentrated profile |
| k-means | 4 | NCR — higher contract-amount profile |
| k-means | 5 | Public bidding — multi-region spread |
| k-means | 6 | Region III concentrated profile |
| k-means | 7 | Region XI concentrated profile |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | NCR mix — public bidding + NP small value (see feature_profiles) |
| dbscan | 1 | Region I concentrated |
| dbscan | 2 | Region XI concentrated |
| dbscan | 3 | NCR concentrated |
| dbscan | 4 | Region X concentrated |
| dbscan | 5 | Region VII concentrated |
| dbscan | 6 | Region VI concentrated |
| dbscan | 7 | Region XI — alternate mode mix |
| dbscan | 8 | Consultant / NP-heavy technical profile |
| dbscan | 9 | Consultant + GOP mix |
| dbscan | 10 | Agency-to-agency — NCR |

*`PhilGEPS_B_medicine_procurement_pattern`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Shopping (ordinary supplies) — GOP funded |
| k-means | 1 | Public bidding — GOP funded |
| k-means | 2 | Agency-to-agency — GOP (large share) |
| k-means | 3 | Emergency procurement — GOP |
| k-means | 4 | Direct contracting — GOP |
| k-means | 5 | Public bidding variant — GOP |
| k-means | 6 | Mixed negotiated / consultant modes |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Direct contracting — GOP (dense) |
| dbscan | 1 | Emergency procurement — GOP |
| dbscan | 2 | Agency-to-agency — GOP |
| dbscan | 3 | Shopping unforeseen contingency — GOP |
| dbscan | 4 | Highly technical consultants — GOP |
| dbscan | 5 | NP scientific / scholarly — GOP |
| dbscan | 6 | Shopping — other mode — GOP |
| dbscan | 7 | Dominant — NP small value — GOP (large n) |
| dbscan | 8 | Dominant — public bidding — GOP (large n) |
| dbscan | 9 | Public bidding — non-GOP funding |
| dbscan | 10 | Shopping ordinary — GOP |
| dbscan | 11 | NP SVP — WB funding |
| dbscan | 12 | NP SVP — WB / multilateral (alt) |
| dbscan | 13 | Two failed biddings — GOP |
| dbscan | 14 | Shopping — WB funding |
| dbscan | 15 | Public bidding — WB funding |

*`PhilGEPS_C_distribution_recipient`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Majority — moderate procurement-line scale |
| k-means | 1 | Concentrated large-contract / high-line segment |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Majority dense core |
| dbscan | 1 | Secondary recipient segment |
| dbscan | 2–18 | Very small n — label after `per_cluster/*_profile.csv` or use “Rare micro-segment k” until reviewed |

*`PhilGEPS_D_high_risk_shortage`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | More procurement activity — moderate shortage proxy |
| k-means | 1 | Dominant segment — higher shortage-risk proxy |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Dense core — higher shortage proxy |
| dbscan | 1 | Small segment — lower shortage proxy |

*`PhilGEPS_E_overstocking`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Higher procurement-intensity / overstock-related profile |
| k-means | 1 | Lower volume — lower procurement intensity |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Lower procurement intensity (dense majority) |
| dbscan | 1 | Higher procurement intensity (small segment) |

*`PhilGEPS_F_inefficient_distribution`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Higher lines-per-unit-qty (efficiency proxy) |
| k-means | 1 | Dominant — very high lines-per-unit-qty |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0 | Dense core — moderate lines-per-unit |
| dbscan | 1 | High lines-per-unit segment |
| dbscan | 2 | Alternate high lines-per-unit density |

*`PhilGEPS_G_unequal_supply_regions`*

| Algorithm | id | Candidate business name |
|-----------|-----|-------------------------|
| k-means | 0 | Small segment — higher contract/budget/procurement-line concentration (per `feature_profiles`; low n) |
| k-means | 1 | Dominant majority — lower normalized award/spend footprint vs id 0 |
| dbscan | -1 | DBSCAN noise |
| dbscan | 0–11 | Award/line inequality segments — **name each id** from `feature_profiles` (`feature_amount_per_award`, etc.); use short tier labels after comparing rows |

**K3. High-cluster-count DBSCAN (B, C, G)**  
When **many** ids have **tiny** `count`, final names **must** use **`per_cluster/<DatasetConfig>/cluster_*_profile.csv`** (and domain), not PCA alone. The tables above are **starting** candidates; **PhilGEPS A** dbscan ids **0–7**, **B** mid-range ids, and **C** dbscan **2–18** may need **per-id refinement** in YAML after profile review.

**K4. Plan accuracy note**

- `resolve()` is implemented in [`cluster_business_names.py`](cluster_business_names.py); data lives in [`cluster_business_names.yaml`](cluster_business_names.yaml).
- DBSCAN `-1` appears in `cluster_sizes` where noise exists for that run; map `-1` explicitly when present.
- **PhilGEPS G k-means:** id **1** is the large majority (~99% in the reference run); id **0** is the small segment with higher normalized contract/budget lines per `feature_profiles` — align wording to those roles.

**Optional follow-up:** Merge K1–K2 strings into YAML, run **`sync_cluster_business_names_yaml.py`** after pipeline changes if new ids appear, then re-run **06** and **08** so scatter plots pick up labels. **L6** (auto-append top PCA loadings to axis labels in code) is **out of scope** unless requested.

---

## L. PCA scatter axes (PC1, PC2, PC3) and column names

### L1. What the axes are

- **`PC1`**, **`PC2`**, **`PC3`** are the first three principal components from `sklearn.decomposition.PCA` fit on the **same** feature matrix used for the plot (MinMax-scaled inputs from step **02** for that lens).
- Each PC is a **linear combination of all** clustering features — **not** a single raw column. Clustering uses **full** feature space; PCA is a **2D/3D projection** for visualization (see step **06** scripts and [`output_bundle.py`](output_bundle.py)).

### L2. How to identify axes using loadings

- After `pca.fit(X)`, use **`pca.components_`**, shape `(n_components, n_features)`.
- For **PC1** (row index `0`), rank features by **`|components_[0, j]|`**. The **top 1–3** columns by name are the **main contributors** to that axis.
- Repeat for **PC2** (row `1`) and **PC3** (row `2`) for 3D plots.
- **Optional check:** correlate each original feature with the PC score from `pca.transform(X)`; rank by `|correlation|` — should broadly agree with loadings for linear PCA.

### L3. Honest labeling for figures and thesis

- **Conservative:** Keep axis labels **`PC1` / `PC2` / `PC3`** (matches current code); add a **caption or footnote** listing **top loadings** (feature name ± sign or magnitude).
- **Compact inline:** e.g. `PC1 (largest |loading|: feature_x)` — clearly a **summary**, not “PC1 equals feature_x alone.”
- **Thesis:** Include a small **loadings table** (PC1 and PC2, top 5 features each) and optionally **`explained_variance_ratio_`** for PC1/PC2.

### L4. What to avoid

- Renaming an axis to a **single business field** without inspecting **`components_`** (misleading if the PC is mixed).
- Inferring axis meaning **only** from cluster colors or legend.

### L5. Streaks, ridges, gaps, and overlap — avoid misreading the scatter

PCA scatters are often **not** round, blob-like clouds. The following are **normal** for this pipeline when the feature matrix mixes **scale** columns (amounts, counts) with **shares** or **many sparse / compositional columns** (e.g. `mode_count__*`, `region_count__*` for lens A — see `preprocess_A_supplier_awardee` in [`02_data_transformation_philgeps.py`](PhilGEPS/02_data_transformation_philgeps.py), step 02).

**Misinterpretation:** “The plot looks wrong — linear streaks / parallel ridges mean clustering failed or PCA is broken.”

**What is actually going on:**

- **Streaks and ridges:** Points can fall near **lines or thin bands** in PC1–PC2 because (1) several features are **proportions** that move in a **coupled** way (compositional structure), (2) suppliers with a **similar mode/region mix** can differ mainly along **one scale axis** (e.g. total contract size), which traces a **nearly 1D curve** in feature space and often stays **elongated** after PCA. That is a consequence of **feature design + linear projection**, not evidence that k-means or DBSCAN mis-ran.
- **Empty bands or gaps:** Few points may occupy a region of the 2D plane because **no row** sits in that part of the **projected** space — not because the algorithm “skipped” a region.
- **Overlap between clusters:** K-means / DBSCAN partition in **high dimensions**. PC1–PC2 **discard** information, so **distinct** clusters can **overlap** in the plot while still being separated in the full MinMax feature space.
- **Stray points:** A single point far from its cluster’s band is often an **unusual** awardee on the engineered features — validate in step 05, not by redrawing PCA “until it looks round.”

**What to do instead:** Treat the scatter as a **rough** separation check. For **semantics** (names, thesis text), use **step 05** profiles and, for axis meaning, **loadings** (**L2**), not the 2D shape alone.

### L6. Optional code follow-up (out of scope unless requested)

- Auto-append “top loading feature name(s)” to axis labels in **06** / **output_bundle** after each `PCA` fit — requires threading **feature column names** with `X` and a small helper using `truncate_for_plot`. Documented here only; not part of the default pipeline.

---

## Closing guardrail

**Goal:** Correct **meaning** errors (business names, PCA understanding, upstream triage), not to invalidate the codebase. **Allowed:** This document, YAML business names, cross-links. **Not allowed:** Bulk deletion of step scripts or default clustering behavior changes without a separate spec.
