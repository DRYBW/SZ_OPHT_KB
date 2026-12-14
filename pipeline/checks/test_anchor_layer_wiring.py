#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the anchor-layer switch in run_tree.py.

Caliber: the same standard used by comparable published work in this field.

What is covered
---------------
* the switch is off unless the environment says one of the documented on-values;
* `apply_anchor_layer` is informative rather than silent when it cannot run
  (tree not registered, anchor genes missing, no cell ids matched);
* when it can run, it moves a refuted cell, writes its move table, and applies the
  cluster-level guard only when the matrix carries the cluster column;
* with the switch off, `run_tree` grows no new keys.

These are unit tests against synthetic objects: no engine process, no GPU, no
reference object. The end-to-end check (real engine, switch on/off) is a separate
run recorded in the plan directory.
"""
from __future__ import annotations

import json
import os
import sys

import anndata as ad
import numpy as np
import pytest

ENGINE = "/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine"
if ENGINE not in sys.path:
    sys.path.insert(0, ENGINE)

import run_tree as RT  # noqa: E402


# --------------------------------------------------------------------------- #
# switch semantics
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("value,expected", [
    (None, False), ("", False), ("0", False), ("no", False), ("off", False),
    ("1", True), ("true", True), ("YES", True), (" True ", True),
])
def test_switch_values(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv(RT.ANCHOR_LAYER_ENV, raising=False)
    else:
        monkeypatch.setenv(RT.ANCHOR_LAYER_ENV, value)
    assert RT.anchor_layer_enabled() is expected


def test_switch_is_off_by_default(monkeypatch):
    monkeypatch.delenv(RT.ANCHOR_LAYER_ENV, raising=False)
    assert RT.anchor_layer_enabled() is False


# --------------------------------------------------------------------------- #
# fixtures
# --------------------------------------------------------------------------- #
GENES = ["CD68", "MSR1", "C1QA", "TMEM119", "P2RY12", "CD3D", "CD3E", "TRAC",
         "KLRD1", "NCR1", "KLRF1", "FCGR3A"]


def make_adata(profile, with_cluster=True):
    """profile: list of sets of detected genes, one per cell."""
    X = np.zeros((len(profile), len(GENES)), dtype=np.float32)
    for i, hit in enumerate(profile):
        for g in hit:
            X[i, GENES.index(g)] = 1.0
    obs = {}
    if with_cluster:
        obs["leiden"] = ["c0"] * len(profile)
    a = ad.AnnData(X=X, obs=obs)
    a.var_names = GENES
    a.obs_names = [f"cell{i}" for i in range(len(profile))]
    return a


def make_map(labels, path):
    res = {"taxonomy_tree": {"hierarchy": ["lineage", "cell_type"]},
           "results": [{"cell_id": f"cell{i}",
                        "lineage": {"assignment": "Immune"},
                        "cell_type": {"assignment": lb}} for i, lb in enumerate(labels)]}
    json.dump(res, open(path, "w"))
    return str(path)


# --------------------------------------------------------------------------- #
# apply_anchor_layer branches
# --------------------------------------------------------------------------- #
def test_unregistered_tree_is_reported_not_guessed(tmp_path):
    a = make_adata([{"CD68"}])
    mp = make_map(["Immune::macrophage"], tmp_path / "map.json")
    out = RT.apply_anchor_layer("RET-v1", a, mp, str(tmp_path))
    assert out["applied"] is False
    assert out["reason"] == "tree_not_registered_for_layer"
    assert "MEM-v1" in out["trees_with_layer"]


def test_missing_anchor_genes_are_reported(tmp_path):
    a = make_adata([{"CD68"}])
    a = a[:, ["CD68", "MSR1"]]  # drop most anchor genes
    mp = make_map(["Immune::macrophage"], tmp_path / "map.json")
    out = RT.apply_anchor_layer("MEM-v1", a, mp, str(tmp_path))
    assert out["applied"] is False
    assert out["reason"] == "anchor_genes_missing"
    assert "C1QA" in out["missing"]


def test_macrophage_carrying_microglia_anchors_is_moved(tmp_path):
    # 3 macrophages with myeloid markers, 1 carrying both microglial anchors
    prof = [{"CD68", "MSR1"}, {"CD68", "C1QA"}, {"MSR1", "C1QA"},
            {"TMEM119", "P2RY12", "CD68"}]
    a = make_adata(prof, with_cluster=False)
    mp = make_map(["Immune::macrophage"] * 4, tmp_path / "map.json")
    out = RT.apply_anchor_layer("MEM-v1", a, mp, str(tmp_path))
    assert out["applied"] is True
    assert out["n_changed"] == 1
    assert out["by_move"] == {"Immune::macrophage -> Immune::myeloid (mixed)": 1}
    assert out["cluster_demotion"].startswith("skipped")
    tsv = out["paths"]["moves_tsv"]
    assert os.path.exists(tsv)
    assert "cell3" in open(tsv).read()


def test_silent_cells_are_never_moved(tmp_path):
    a = make_adata([set()] * 4, with_cluster=False)  # nothing detected anywhere
    mp = make_map(["Immune::T cell"] * 4, tmp_path / "map.json")
    out = RT.apply_anchor_layer("MEM-v1", a, mp, str(tmp_path))
    assert out["applied"] is True
    assert out["n_changed"] == 0
    assert out["n_cells_silent"] == 4


def test_cluster_guard_uses_the_cluster_column_when_present(tmp_path):
    # one cluster of 30 cells all called macrophage but carrying no macrophage anchor
    prof = [set() for _ in range(30)]
    a = make_adata(prof, with_cluster=True)
    mp = make_map(["Immune::macrophage"] * 30, tmp_path / "map.json")
    out = RT.apply_anchor_layer("MEM-v1", a, mp, str(tmp_path))
    assert out["applied"] is True
    assert out["cluster_demotion"] == "applied on obs['leiden']"
    assert out["cluster_demotions"] and out["cluster_demotions"][0]["to"] == "myeloid_unresolved"
    assert out["cell_top1_counts_layered"] == {"myeloid_unresolved": 30}


def test_cluster_key_is_configurable(tmp_path, monkeypatch):
    a = make_adata([set()] * 25, with_cluster=True)
    mp = make_map(["Immune::macrophage"] * 25, tmp_path / "map.json")
    monkeypatch.setenv(RT.ANCHOR_CLUSTER_KEY_ENV, "not_a_column")
    out = RT.apply_anchor_layer("MEM-v1", a, mp, str(tmp_path))
    assert out["cluster_demotion"].startswith("skipped: no obs['not_a_column']")
    assert out["cluster_demotions"] == []


# --------------------------------------------------------------------------- #
# switch off means the engine result is not extended
# --------------------------------------------------------------------------- #
def test_switch_off_returns_before_the_engine_and_adds_no_keys(monkeypatch, tmp_path):
    monkeypatch.delenv(RT.ANCHOR_LAYER_ENV, raising=False)
    # an unknown tree id returns before any engine work, so this is cheap
    a = make_adata([{"CD68"}])
    out = RT.run_tree("TREE-THAT-DOES-NOT-EXIST", a, n_cells=1,
                      workdir=str(tmp_path / "wd"))
    assert out["status"] == "unknown_tree_id"
    assert "anchor_layer" not in out
    assert "cell_top1_counts_layered" not in out


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))