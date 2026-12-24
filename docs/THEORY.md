# APGI: the model this service is versioned against

This page summarises **APGI framework v1.2** as set out in the APGI Single Source of Truth
(SSOT, 9 December 2026). It is a summary, not an authority. Where it disagrees with the
SSOT, the registry or the [OSF registration](https://osf.io/yk29g), they govern.

## What APGI is about

APGI (Allostatic Precision-Gated Ignition) is a computational theory of **access
consciousness**: the availability of information for flexible report, decision and
deliberate control. It proposes that access occurs when precision-weighted prediction-error
signals accumulate past a threshold that moves with metabolic cost, expected information
value, bodily state and neuromodulatory context.

It does not, by itself, establish phenomenal consciousness, subjective experience or a
complete theory of consciousness. No confirmatory data have been collected.

## Two load-bearing commitments

| ID | Commitment | Content |
| --- | --- | --- |
| C1 | Thresholded access | Access is an event with a steep, probabilistic transition near a decision boundary. |
| C2 | Allostatic threshold regulation | The threshold is a dynamic state that depends on current cost and anticipated information value. |

Predictive processing, global workspace, interoceptive inference, somatic markers and
reservoir computing are inherited or auxiliary mechanisms. Agreement with them is not
evidence for C1 or C2.

## Minimal core

A thermostat that moves its own set point is a fair first picture. Evidence builds up in a
leaky store; the trip level rises after expensive events and falls when information is
worth more.

**Drive.** Two channels, exteroceptive (e) and interoceptive (i), each contribute the
*excess* of the standardized error over its stimulus-free mean, weighted by relative
precision:

```text
S_inst = Π_e_rel · (|z_e| − m0) + Π_i_rel · (|z_i_eff| − m0),   m0 = √(2/π) ≈ 0.80
```

**Accumulation.** `S(t+1) = (1 − λ)·S(t) + λ·S_inst(t)`, with `λ = 1 − exp(−dt/τ_S)`.
S is signed and has a stimulus-free mean of zero.

**Threshold.** An allostatic step, then decay toward the baseline θ0:

```text
θ' = θ + η_θ·[C − V] + δ_reset·B
θ  = max(θ_floor, θ0 + (θ' − θ0)·exp(−dt/τ_θ))
```

**Ignition.** The deterministic rule is strict: access requires `S_t > θ_eff,t`, and
equality is subthreshold. The probabilistic form, never to be conflated with it, uses a
logistic propensity and a hazard that does not depend on the step size:

```text
B_t  = σ(γ_sig · (S_t − θ_eff,t))
P(B(t) = 1) = 1 − exp(−r_max · B_t · dt)
```

The effective threshold θ_eff is read for the comparison and never written back into θ.
Parameter defaults, ranges, the 15-step execution order and the prohibited implementation
shortcuts are in SSOT §6–§10.

## Extensions

Temporal strata, oscillatory binding, the reservoir network, the valence transform, the
refractory term, urgency, channel normalization, the anticipatory cost term, the
thermodynamic bridge and clinical biomarkers are extensions. Each study must say whether
it tests the core or a named extension.

## What APGI does not claim

- that the brain literally computes these equations;
- that the heartbeat-evoked potential is already a valid measure of interoceptive precision;
- that a neuromodulator has exactly one computational role;
- that the five temporal strata are fixed anatomical modules;
- that any clinical classifier is validated for diagnosis or treatment;
- that a proof, a passing test or a coverage figure is empirical evidence.

## What this service implements

This repository is the research-pilot service: participants, consent, behavioural trial
ingestion, scoring, norms and psychometrics.

The `/v1/sessions` simulation engine runs the **canonical core** above, through the reference
implementation [`apgi-implementation`](https://github.com/apgiframework/apgi-implementation)
(`apgi` 1.2.0, pinned by commit), at the declared operating point OP-V12 (SSOT §9.3).
Conformance of that core is tested in that repository and in `apgi-lean`; this repository
tests that its adapter reproduces the reference pipeline exactly.

- **Inputs.** `POST /v1/sessions/{id}/step` takes `x_e`, `x_i` and optionally `x_hat_e`,
  `x_hat_i`. One step advances `dt` (10 ms by default).
- **Parameters.** `custom_config` overrides core parameters only. Extensions are not
  available; other keys are listed under `ignored_config_keys` and have no effect.
- **Outputs.** S, θ and the precisions are withheld by the identifiability (K7) gate. A
  client can run a simulation but cannot yet read its latent trajectory.

Simulation output is a model prediction under chosen parameters. It is not data about any
person and not evidence for the theory. Experimental background tasks can call a separate
`apgi_system` package if one is installed; its conformance has not been checked here.
