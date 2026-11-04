# ADR 0001: Organise the model around five stakeholder outcomes

## Status

Accepted baseline, recorded retrospectively on 4 November 2026.

## Context

The commissioning brief asks for five concise core use cases that represent competing stakeholder interests and can guide product evaluation and design. A researcher journey alone does not expose data-governance, data-provision and resource-funding responsibilities.

## Decision

Organise the model around five outcomes: a permitted use, usable data, a research result, an authorised release and an accountable resource commitment. Preserve UC-01 through UC-05 as traceability identifiers. These are responsibility and outcome boundaries; they do not prescribe five components or an execution sequence.

Keep authorisation separate from provision: valid permission can coexist with unusable data, and technically accessible data does not establish permission. Keep analysis separate from release: authorised processing does not establish permission to disclose its outputs.

## Alternatives considered

A researcher-only sequence of discover, access, analyse, collaborate and publish obscures Custodian, Steward, Operator and Funder outcomes. Merging authorisation with provision hides independently meaningful decisions and failures. Promoting every supporting capability to a core use case would weaken the brief's compact model of 6 or fewer cases.

## Consequences

Product owners can ask for evidence of five distinct outcomes. Detailed scenarios and controls still need their own requirements. The set is a compact model of the stated research scope, not proof that every possible TRE purpose fits it. Reassess the boundaries if a new primary purpose produces an independently significant stakeholder outcome.

## References

- [Core use cases](../../use-cases/core-use-cases.md)
- [Evidence and interpretation](../source-basis.md)
- [Supporting requirements and scope](0006-supporting-requirements-and-scope.md)
