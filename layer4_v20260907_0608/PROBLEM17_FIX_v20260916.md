# Problem 17 Fix — Mission-Time Certificate Freshness and Envelope-Aware RTMO Guard

Problem 17 had three coupled defects: (1) FF certificates expired by wall clock while Offline→Online preparation could exceed 300 s although mission/climate context was unchanged; (2) reuse compared a high-dimensional mixed-unit state and action sequence only against scalar point tolerances (0.05/0.01); and (3) RTMO phase readiness consumed historical CSV evidence without auditing the live Layer4 certificate bank.

## Implemented contract

New certificates use schema `Layer4-FF-certificate-v4`.

* `created_unix_s` remains audit metadata only.
* `reference_time_s` is the certificate mission-reference time.
* `freshness_clock=mission_reference`; reuse requires `abs(current_reference_time_s-reference_time_s) <= freshness_s` under the same phase/model/parameter/environment/scenario-semantics signature.
* `state_envelope` is built from the verified initial state and uncertainty: `x0 +/- max(certificate_state_tolerance, sigma_multiplier*sqrt(diag(Sigma0)))`.
* `action_envelope` is channel-scaled from the verified action and hard action range: `a +/- max(certificate_action_tolerance, range_fraction*(upper-lower))`, clipped to hard action bounds.
* The configured `0.05` state and `0.01` action values are retained as minimum numerical floors; they are no longer the sole mixed-unit envelope definition.
* Legacy/v3 certificates retain their original exact-ID/wall-clock/point-tolerance semantics and are never silently promoted to v4 readiness.

## RTMO

`build_capability_manifest()` can now require a live certificate-bank guard. For controlled phases, RTMO requires a verified v4 FF certificate with mission-time freshness metadata, integrity hashes and explicit state/action envelopes. The current Online state/action containment is still rechecked by Layer4 at reuse time; the readiness guard does not fabricate a candidate or FINAL.

This change does not alter the storage/workspace isolation addressed by problem 18 and does not replace the broader report-derived capability architecture addressed by problem 20.
