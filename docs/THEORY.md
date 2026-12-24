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

**It does not implement the APGI equations above.** The `/v1/sessions` simulation engine
is a placeholder that returns fixed values, so its output is not a model prediction and
does not conform to the SSOT computational tests (§24). Latent-state fields are also
withheld by the identifiability (K7) gate. Do not report anything from those endpoints as
an APGI result. Experimental background tasks can call a separate `apgi_system` package if one is
installed; it is not part of this repository and its conformance has not been checked here.
