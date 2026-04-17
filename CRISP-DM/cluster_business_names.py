"""
Optional cluster id -> business name mapping (see cluster_business_names.yaml).

Names are human-authored after interpreting step 05 profiles; this module only resolves ids to
strings for steps 05/06/08. Missing file or missing keys fall back to "Cluster {id}" or "Noise".
"""

from __future__ import annotations

import os
from typing import Any, Literal

Source = Literal["DOH", "PhilGEPS"]
Algo = Literal["kmeans", "dbscan"]


def source_for_cfg_name(cfg_name: str) -> Source:
    return "DOH" if cfg_name.startswith("DOH_") else "PhilGEPS"

_YAML_NAME = "cluster_business_names.yaml"
_crisp_dm_dir = os.path.dirname(os.path.abspath(__file__))
_mapping_path = os.path.join(_crisp_dm_dir, _YAML_NAME)
_raw: dict[str, Any] | None = None


def mapping_path() -> str:
    return _mapping_path


def _load_raw() -> dict[str, Any]:
    global _raw
    if _raw is not None:
        return _raw
    if not os.path.isfile(_mapping_path):
        _raw = {}
        return _raw
    try:
        import yaml

        with open(_mapping_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        _raw = data if isinstance(data, dict) else {}
    except Exception:
        _raw = {}
    return _raw


def clear_cache() -> None:
    """Reset loaded mapping (e.g. for tests)."""
    global _raw
    _raw = None


def _algo_lookup(ds_block: Any, algo: Algo) -> dict[Any, Any]:
    if not isinstance(ds_block, dict):
        return {}
    a = ds_block.get(algo)
    return a if isinstance(a, dict) else {}


def _get_mapped_name(algo_block: dict[Any, Any], cluster_id: int) -> str | None:
    for k in (cluster_id, str(cluster_id)):
        if k in algo_block:
            v = algo_block[k]
            if isinstance(v, str) and v.strip():
                return v.strip()
    return None


def resolve(source: Source, cfg_name: str, algo: Algo, cluster_id: int) -> str:
    raw = _load_raw()
    block = raw.get(source)
    if not isinstance(block, dict):
        block = {}
    ds = block.get(cfg_name)
    name = _get_mapped_name(_algo_lookup(ds, algo), cluster_id)
    if name is not None:
        return name
    if cluster_id == -1:
        return "Noise"
    return f"Cluster {cluster_id}"


def truncate_for_plot(label: str, max_len: int = 36) -> str:
    if len(label) <= max_len:
        return label
    return label[: max_len - 1] + "…"


def warn_if_stale_keys(
    source: Source,
    cfg_name: str,
    algo: Algo,
    present_ids: set[int],
    *,
    context: str = "",
) -> None:
    """Log warnings for YAML keys under this dataset/algo that are not in present_ids."""
    raw = _load_raw()
    block = raw.get(source)
    if not isinstance(block, dict):
        return
    ds = block.get(cfg_name)
    algo_block = _algo_lookup(ds, algo)
    if not algo_block:
        return
    for k in algo_block.keys():
        try:
            kid = int(k) if not isinstance(k, int) else k
        except (TypeError, ValueError):
            continue
        if kid not in present_ids:
            prefix = f"[cluster_business_names]{context} " if context else "[cluster_business_names] "
            print(f"{prefix}Mapping has {cfg_name}/{algo} id {kid} but it is not in current labels — check YAML.")
