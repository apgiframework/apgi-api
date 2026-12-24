"""The simulation engine adapter (app/services/apgi_engine.py) against SSOT v1.2."""

import json
import math

import pytest
from config import CONFIG, OPERATING_POINT_V12  # type: ignore[import-untyped]
from pipeline import APGIPipeline  # type: ignore[import-untyped]

from app.services.apgi_engine import MAX_HISTORY, APGISystem, seed_for

M0 = math.sqrt(2.0 / math.pi)


def _latent(system: APGISystem) -> dict:
    return system.get_state()["engine_snapshot"]["last"]


def test_matches_the_reference_pipeline_at_the_declared_operating_point() -> None:
    system = APGISystem({"seed": 7})
    reference = APGIPipeline({**CONFIG, **OPERATING_POINT_V12, "seed": 7, "strict": True})
    for k in range(200):
        x_e, x_i = math.sin(k / 9.0), math.cos(k / 13.0)
        system.step({"x_e": x_e, "x_i": x_i})
        expected = reference.step(x_e=x_e, x_i=x_i)
        assert _latent(system)["S"] == expected["S"]
        assert _latent(system)["B"] == expected["B"]
    assert _latent(system)["model_form"] == "ssot_core"


def test_drive_is_centred_and_signed() -> None:
    """EQ-DRIVE-1: a stimulus-free step gives a negative instantaneous drive."""
    system = APGISystem({"seed": 1})
    system.step({})
    last = _latent(system)
    assert last["S_inst"] == pytest.approx(-(last["pi_rel_e"] + last["pi_rel_i"]) * M0)


def test_deterministic_rule_is_strict_and_theta_eff_is_not_written_back() -> None:
    system = APGISystem({"seed": 1, "stochastic_ignition": False, "gamma_ne": 0.2})
    system.step({"x_e": 5.0})
    system.step({"x_e": 5.0})
    last = _latent(system)
    assert last["B"] == int(last["S_decided"] > last["theta_eff"])
    assert last["theta_eff"] != last["theta_decided"]
    assert last["theta"] < last["theta_eff"]


def test_snapshot_survives_json_and_resumes_identically() -> None:
    first = APGISystem({"seed": 3})
    for _ in range(50):
        first.step({"x_e": 1.0, "x_i": 0.5})
    saved = json.loads(json.dumps(first.get_state()))
    second = APGISystem({"seed": 3})
    second.load_state(saved)
    for _ in range(50):
        first.step({"x_e": 0.4})
        second.step({"x_e": 0.4})
    assert first.get_state() == second.get_state()


def test_reset_replays_the_same_run() -> None:
    system = APGISystem({})
    first = [system.step({"x_e": 2.0})["ignition"]["total_signal"] for _ in range(20)]
    system.reset()
    assert system.time == 0.0
    assert [system.step({"x_e": 2.0})["ignition"]["total_signal"] for _ in range(20)] == first


def test_history_holds_no_latent_values() -> None:
    system = APGISystem({"seed": 1})
    state = system.step({"x_e": 1.0})
    assert list(state["history"]) == ["time"]
    assert state["time"] == pytest.approx(10.0)
    system.history["time"] = [0.0] * MAX_HISTORY
    assert len(system.step({})["history"]["time"]) == MAX_HISTORY


@pytest.mark.parametrize(
    "config",
    [{"dt": 1e-9}, {"dt": "fast"}, {"tau_s": float("nan")}, {"reset_factor": 0.9}],
)
def test_invalid_parameters_are_rejected(config: dict) -> None:
    with pytest.raises(ValueError):
        APGISystem(config).step({})


@pytest.mark.parametrize("inputs", [{"stimulus": 1.0}, {"x_e": "loud"}, {"x_i": float("inf")}])
def test_invalid_step_inputs_are_rejected(inputs: dict) -> None:
    system = APGISystem({"seed": 1})
    with pytest.raises(ValueError):
        system.step(inputs)
    assert system.time == 0.0


def test_unsupported_config_is_reported_not_applied() -> None:
    system = APGISystem({"seed": 1, "use_reservoir": True, "n_levels": 10**9})
    assert system.get_state()["ignored_config_keys"] == ["n_levels", "use_reservoir"]
    system.step({})
    assert _latent(system)["model_form"] == "ssot_core"


def test_reads_overrides_from_a_yaml_file(tmp_path) -> None:
    path = tmp_path / "session.yaml"
    path.write_text("tau_theta: 30.0\n", encoding="utf-8")
    assert APGISystem(str(path)).config["tau_theta"] == 30.0
    assert "tau_theta" not in APGISystem(str(tmp_path / "missing.yaml")).config


def test_default_seed_follows_the_session_id() -> None:
    assert APGISystem({}, default_seed=seed_for("a")).config == {"seed": seed_for("a")}
    assert seed_for("a") != seed_for("b")
