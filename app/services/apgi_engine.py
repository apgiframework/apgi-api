"""Simulation engine for `/v1/sessions`: an adapter over the APGI reference core.

The equations live in the `apgi` package (apgiframework/apgi-implementation, pinned by
commit), which implements the SSOT v1.2 canonical 15-step pipeline. Nothing is
re-implemented here.

Latent quantities (S, theta, precisions) sit only under `ignition`, `precision` and
`engine_snapshot`. Routes pass the first two through the identifiability gate and never
return the third. `history` is what the export routes read, so it holds no latent value.
"""

import hashlib
import math
import secrets
from typing import Any, Dict, Optional, Union

import numpy as np
import yaml
from config import CONFIG, OPERATING_POINT_V12  # type: ignore[import-untyped]
from pipeline import APGIPipeline  # type: ignore[import-untyped]

ENGINE_NAME = "apgi ssot_core 1.2"

# Core parameters a session may override. Extensions are excluded on purpose (they switch
# the reference pipeline away from the core), as are window and array sizes (memory).
ALLOWED_PARAMETERS = frozenset(
    "seed dt theta_0 tau_theta tau_s tau_sigma r_max stochastic_ignition eta delta "
    "delta_ref tau_ref c1 c2 v1 v2 beta beta_sm reset_factor eta_pred_e eta_pred_i "
    "gamma_ne g_ne g_ach".split()
)
MIN_DT, MAX_DT = 0.001, 0.1
INPUT_KEYS = frozenset({"x_e", "x_i", "x_hat_e", "x_hat_i"})
MAX_HISTORY = 10_000


def _overrides(config_path: Optional[Union[str, Dict[str, Any]]]) -> Dict[str, Any]:
    if isinstance(config_path, dict):
        return dict(config_path)
    if not config_path:
        return {}
    try:
        with open(config_path, encoding="utf-8") as handle:
            loaded = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError):
        return {}
    return loaded if isinstance(loaded, dict) else {}


def seed_for(session_id: str) -> int:
    """A session's default seed, so that a rebuilt session replays the same run."""
    return int.from_bytes(hashlib.sha256(session_id.encode()).digest()[:4], "big")


class APGISystem:
    """One reproducible APGI core simulation."""

    def __init__(
        self,
        config_path: Optional[Union[str, Dict[str, Any]]] = None,
        default_seed: Optional[int] = None,
    ):
        self.config: Dict[str, Any] = _overrides(config_path)
        self.config.setdefault(
            "seed", secrets.randbits(32) if default_seed is None else default_seed
        )
        self._initialize_subsystems()

    def _parameters(self) -> Dict[str, Any]:
        return {k: v for k, v in self.config.items() if k in ALLOWED_PARAMETERS}

    def _initialize_subsystems(self) -> None:
        """(Re)build the pipeline from the current config, starting from initial conditions."""
        params = self._parameters()
        for key, value in params.items():
            if not isinstance(value, (bool, int, float)) or not math.isfinite(value):
                raise ValueError(f"APGI parameter {key!r} must be a finite number")
        dt = params.get("dt", CONFIG["dt"])
        if not MIN_DT <= dt <= MAX_DT:
            raise ValueError(f"dt must be between {MIN_DT} and {MAX_DT} seconds")
        # Operating point OP-V12 (SSOT §9.3) underneath any session override.
        settings = {**CONFIG, **OPERATING_POINT_V12, **params, "strict": True}
        if "theta_0" in params:
            settings["theta_base"] = params["theta_0"]
        if "tau_sigma" in params:
            settings["ignite_tau"] = params["tau_sigma"]
        self._pipeline = APGIPipeline(settings)
        self.time = 0.0
        self.history: Dict[str, Any] = {"time": []}
        self._last: Dict[str, Any] = {}

    def get_state(self) -> Dict[str, Any]:
        """Current state. `time` is in milliseconds."""
        last = self._last
        return {
            "engine": ENGINE_NAME,
            "time": self.time,
            "history": self.history,
            "config": self.config,
            "ignored_config_keys": sorted(set(self.config) - ALLOWED_PARAMETERS),
            "ignition": {
                "ignition_occurred": bool(last.get("B", 0)),
                "total_signal": last.get("S_decided", 0.0),
                "threshold": last.get("theta_eff", self._pipeline.theta),
            },
            "precision": {
                "exteroceptive": last.get("pi_e_eff", 1.0),
                "interoceptive": last.get("pi_i_eff", 1.0),
            },
            "engine_snapshot": self._snapshot(),
        }

    def step(self, extero_input: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Advance one `dt`. Inputs are signals `x_e`, `x_i` and optional predictions."""
        inputs = dict(extero_input or {})
        unknown = sorted(set(inputs) - INPUT_KEYS)
        if unknown:
            raise ValueError(f"Unknown step inputs: {unknown}; expected {sorted(INPUT_KEYS)}")
        for key, value in inputs.items():
            if not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"Step input {key!r} must be a finite number")
        inputs.setdefault("x_e", 0.0)
        inputs.setdefault("x_i", 0.0)
        self._last = self._pipeline.step(**inputs)
        self.time = self._pipeline.t * 1000.0
        self.history["time"] = [*self.history.get("time", []), self.time][-MAX_HISTORY:]
        return self.get_state()

    def reset(self) -> None:
        """Return to initial conditions with the same seed."""
        self._initialize_subsystems()

    def _snapshot(self) -> Dict[str, Any]:
        """Everything the next step depends on, as JSON-serialisable values."""
        pipe = self._pipeline
        core, precision = pipe._ssot, pipe.state
        return {
            "S": pipe.S,
            "theta": pipe.theta,
            "t": pipe.t,
            "B_prev": pipe.B_prev,
            "x_hat_e": pipe.x_hat_e,
            "x_hat_i": pipe.x_hat_i,
            "mu_e": precision.mu_e,
            "mu_i": precision.mu_i,
            "sigma2_e": precision.sigma2_e,
            "sigma2_i": precision.sigma2_i,
            "r": core.r,
            "t_ep": core.t_ep,
            "ref_e": list(core.ref_e),
            "ref_i": list(core.ref_i),
            "rng": pipe.rng.bit_generator.state,
            "last": {
                k: (v.item() if isinstance(v, np.generic) else v)
                for k, v in self._last.items()
                if v is None or isinstance(v, (bool, int, float, str, np.generic))
            },
        }

    def load_state(self, state: Dict[str, Any]) -> None:
        """Restore a `get_state()` result. State without a snapshot starts afresh."""
        snapshot = state.get("engine_snapshot")
        if not snapshot:
            return
        pipe = self._pipeline
        core, precision = pipe._ssot, pipe.state
        for name in ("S", "theta", "t", "B_prev", "x_hat_e", "x_hat_i"):
            setattr(pipe, name, snapshot[name])
        for name in ("mu_e", "mu_i", "sigma2_e", "sigma2_i"):
            setattr(precision, name, snapshot[name])
        core.r, core.t_ep = snapshot["r"], snapshot["t_ep"]
        for window, key in ((core.ref_e, "ref_e"), (core.ref_i, "ref_i")):
            window.clear()
            window.extend(snapshot[key])
        pipe.rng.bit_generator.state = snapshot["rng"]
        self._last = dict(snapshot["last"])
        self.time = state.get("time", 0.0)
        self.history = dict(state.get("history") or {"time": []})
