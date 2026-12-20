# English documentation

The source-only distribution's Markdown content is English. Persian prose in the retained documents was translated while retaining existing
paths, including legacy `_FA` suffixes, so source/configuration references remain
stable. The user intentionally removed the root doc_v2/ and docs/ collections;
those folders are excluded from the reset baseline and will not be recreated.
Already-English upstream documentation retains its original content.

The root SETUP and README files were edited directly in English around the
current executable workflow. Legacy technical prose used a local translation
pass with protected code, numeric values, links and mathematical markup, followed
by a sentence-level pass and a residual-script check. Human-facing labels inside
examples were translated; executable source files were not language-translated.

The local translation model was
[QuickMT Persian to English, INT8 conversion](https://huggingface.co/value-productions/quickmt-fa-en-int8),
based on [quickmt/quickmt-fa-en](https://huggingface.co/quickmt/quickmt-fa-en).
Translation tooling and model weights were kept outside the transferable bundle.
The translation is a documentation change and creates no new scientific or
execution evidence. Historical dates, version identifiers and acceptance claims
refer to their original scope; the current workflow and observed outcomes are
specified in SETUP.md and WORKFLOW_VALIDATION.md.

Original documentation snapshots and translation audit records remain in the
external validation directory. Technical identifiers, equations and source code
remain the reference when reviewing wording in older translated formalisms.
