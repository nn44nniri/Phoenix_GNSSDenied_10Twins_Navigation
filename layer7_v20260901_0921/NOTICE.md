# Implementation notes

This package is a reference/engineering implementation of the supplied TDDT Layer 7 formalism. Application-specific physical models, safety envelopes, model Jacobians, TEP datasets, CRP/SARG data, and independent validation evidence are intentionally **not fabricated** by the package. They enter through explicit `AdaptationHints` and TDOC contracts.

`PT_LIB`, TDOC, Layer 2 twins, Layer 3, Layer 4 and Layer 5 are external systems and are not vendored. Persistent structural updates are fail-closed when required independent evidence is absent.
