"""The generated Resonance plans must satisfy the public plan contract."""

import importlib.util
from pathlib import Path

import pytest

from dcc_mcp_inkscape.plan import validate_plan

REPO_ROOT = Path(__file__).resolve().parents[1]
GENERATOR = REPO_ROOT / "resonance" / "generate_plans.py"


def load_generator():
    spec = importlib.util.spec_from_file_location("resonance_generate_plans", GENERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def plans():
    return load_generator().build_plans()


def test_generator_produces_nine_typed_plans(plans):
    assert len(plans) == 9
    for label, payload in plans:
        assert label.startswith("resonance-")
        assert payload["output_file"] == "artwork/" + label + ".svg"
        assert set(payload["plan"]) == {"canvas", "nodes"}


STAGE_LAYERS = {"01": 2, "02": 3, "03": 5}


@pytest.mark.parametrize("index", (1, 2, 3))
@pytest.mark.parametrize("stage", ("01", "02", "03"))
def test_resonance_plan_matches_public_contract(plans, index, stage):
    label = "resonance-{}-{}".format(index, stage)
    payload = dict(plans)[label]
    plan = validate_plan(payload["plan"])
    assert len(plan["nodes"]) >= 1
    assert len({node["id"] for node in plan["nodes"]}) == len(plan["nodes"])
    layers = [node for node in plan["nodes"] if node["type"] == "layer"]
    assert len(layers) == STAGE_LAYERS[stage]
    assert plan["width"] == 960
    assert plan["height"] == 1280


@pytest.mark.parametrize("index", (1, 2, 3))
def test_stage_layers_are_additive(plans, index):
    plans = dict(plans)
    counts = [len(plans["resonance-{}-{}".format(index, stage)]["plan"]["nodes"]) for stage in ("01", "02", "03")]
    assert counts == sorted(counts)
