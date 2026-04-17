"""
Merge cluster id -> label entries into cluster_business_names.yaml.

Reads step 05 `*_cluster_sizes.csv` when present (share % per id); otherwise falls back to
unique ids from step 04 `clustering_*_{kmeans,dbscan}.csv`.

Only **adds missing** keys (never overwrites existing strings) so manual business names are kept.

Usage (from repo root or CRISP-DM):

    python sync_cluster_business_names_yaml.py
    python sync_cluster_business_names_yaml.py --refresh-placeholders
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any

import pandas as pd
import yaml

_script_dir = os.path.dirname(os.path.abspath(__file__))
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

from _common import get_doh_dataset_configs, get_philgeps_dataset_configs  # noqa: E402
from sources_paths import data_root_doh, data_root_philgeps, webp_root_doh, webp_root_philgeps  # noqa: E402

_YAML_NAME = "cluster_business_names.yaml"
_yaml_path = os.path.join(_script_dir, _YAML_NAME)

_HEADER = """# Optional: human-readable labels for cluster ids (per clustering run).
# Whole-dataset PCA scatter legends (step 06) use the same resolve() mapping as step 08 bundles.
#
# How to fill this in:
#   1) Run the pipeline through step 05 and inspect *_cluster_sizes.csv, *_feature_profiles.csv,
#      and per_cluster/<DatasetConfig.name>/cluster_*_profile.csv under 05_cluster_analysis/.
#   2) Interpret each cluster id from those profiles + domain knowledge; choose a short business name.
#   3) After you change data or re-run step 04, cluster composition may shift — re-review names.
#
# Structure: DOH or PhilGEPS -> <DatasetConfig.name> -> kmeans or dbscan -> cluster id -> string.
# Use integer keys; for DBSCAN noise use -1.
#
# Placeholders: run `python sync_cluster_business_names_yaml.py` (this folder) after step 05 to add
# missing keys with cohort-share hints. Replace those strings with final business names.
#
"""


def _load_yaml() -> dict[str, Any]:
    if not os.path.isfile(_yaml_path):
        return {}
    with open(_yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _ids_from_04(data_root: str, cfg_name: str, algo: str) -> set[int]:
    col = "cluster_kmeans" if algo == "kmeans" else "cluster_dbscan"
    path = os.path.join(data_root, "04_clustering", f"clustering_{cfg_name}_{algo}.csv")
    if not os.path.isfile(path):
        return set()
    df = pd.read_csv(path, low_memory=False, usecols=[col])
    s = pd.to_numeric(df[col], errors="coerce").dropna()
    return {int(x) for x in s.unique()}


def _rows_from_05(webp_root: str, cfg_name: str, algo: str) -> dict[int, tuple[float, int]]:
    """Map cluster id -> (pct, count) from step 05 cluster_sizes CSV."""
    path = os.path.join(webp_root, "05_cluster_analysis", algo, f"{cfg_name}_cluster_sizes.csv")
    if not os.path.isfile(path):
        return {}
    df = pd.read_csv(path, low_memory=False)
    if "cluster" not in df.columns:
        return {}
    out: dict[int, tuple[float, int]] = {}
    for _, row in df.iterrows():
        try:
            cid = int(row["cluster"])
        except (TypeError, ValueError):
            continue
        pct = float(row["pct"]) if "pct" in df.columns and pd.notna(row.get("pct")) else 0.0
        cnt = int(row["count"]) if "count" in df.columns and pd.notna(row.get("count")) else 0
        out[cid] = (pct, cnt)
    return out


def _placeholder(cid: int, pct: float | None, n: int | None) -> str:
    """ASCII-only strings so terminals and legacy encodings do not mangle labels."""
    if cid == -1:
        if pct is not None:
            return f"Noise - {pct:.1f}% of rows - refine label"
        return "Noise - refine label"
    if pct is not None:
        return f"Segment - {pct:.1f}% of rows - set business name"
    if n is not None:
        return f"Segment (n={n}) - set business name"
    return f"Cluster {cid} - set business name (run step 05, then re-run this script)"


def _ensure_nested(d: dict[str, Any], *keys: str) -> dict[str, Any]:
    cur: Any = d
    for k in keys:
        if k not in cur or not isinstance(cur[k], dict):
            cur[k] = {}
        cur = cur[k]
    return cur  # type: ignore[return-value]


def _is_sync_placeholder(val: str) -> bool:
    s = val.lower()
    return "set business name" in s or "refine label" in s


def _merge_source(
    raw: dict[str, Any],
    source: str,
    data_root: str,
    webp_root: str,
    configs: list[Any],
    *,
    refresh_placeholders: bool,
) -> int:
    added = 0
    for cfg in configs:
        for algo in ("kmeans", "dbscan"):
            rows = _rows_from_05(webp_root, cfg.name, algo)
            ids = _ids_from_04(data_root, cfg.name, algo)
            if not ids:
                continue

            block = _ensure_nested(raw, source, cfg.name, algo)
            for cid in sorted(ids, key=lambda x: (x == -1, x)):
                existing = block.get(cid)
                if isinstance(existing, str) and existing.strip():
                    if not refresh_placeholders or not _is_sync_placeholder(existing):
                        continue
                pct_n = rows.get(cid)
                if pct_n is not None:
                    pct, cnt = pct_n
                    block[cid] = _placeholder(cid, pct, cnt)
                else:
                    block[cid] = _placeholder(cid, None, None)
                added += 1
    return added


def main() -> None:
    ap = argparse.ArgumentParser(description="Merge cluster labels into cluster_business_names.yaml")
    ap.add_argument(
        "--refresh-placeholders",
        action="store_true",
        help="Overwrite entries generated by this script (keeps custom business names you wrote)",
    )
    args = ap.parse_args()
    raw = _load_yaml()
    n_doh = _merge_source(
        raw,
        "DOH",
        data_root_doh(),
        webp_root_doh(),
        get_doh_dataset_configs(),
        refresh_placeholders=args.refresh_placeholders,
    )
    n_pg = _merge_source(
        raw,
        "PhilGEPS",
        data_root_philgeps(),
        webp_root_philgeps(),
        get_philgeps_dataset_configs(),
        refresh_placeholders=args.refresh_placeholders,
    )
    body = yaml.dump(
        raw,
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
        width=1000,
    )
    with open(_yaml_path, "w", encoding="utf-8") as f:
        f.write(_HEADER)
        f.write("\n")
        f.write(body)
    print(f"Wrote {_yaml_path}")
    print(f"  Added {n_doh + n_pg} new label entries (DOH +{n_doh}, PhilGEPS +{n_pg}).")


if __name__ == "__main__":
    main()
