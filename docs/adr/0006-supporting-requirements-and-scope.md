# ADR 0006: Keep supporting requirements distinct from core goals

## Status

Accepted baseline, recorded retrospectively on 4 November 2026.

## Context

A five-goal model cannot enumerate every control, supporting service or governance process needed for a TRE. Omitting a function from the core diagram must not imply that it is unnecessary or belongs only to financial sustainability.

## Decision

Maintain separate requirements for identity assurance, accreditation, training, access controls, encryption, audit, incident response, recovery, service management, accessibility, support, public involvement and assurance. Apply relevant controls across all five goals; auditability is not confined to UC-05.

Treat discovery and selection for provision as supporting scenarios under UC-02, and interactive exploration and workflow development under UC-03. Preserve provenance, reference management, federation and lifecycle handling within the relevant goal boundaries rather than giving each another core use case. Reassess discovery if it becomes a principal product purpose.

Keep participant recruitment, consent determination, research ethics permission, clinical diagnosis and returning findings outside the stated research TRE scope. Their applicable instructions and approved flows still constrain the TRE. Participant and community interests must be represented in governance even without direct diagram interactions.

## Alternatives considered

Turning every important capability into a core goal weakens the compact model. Assuming that unpictured actors or omitted controls have no relevance would make it incomplete as a basis for detailed requirements.

## Consequences

The five UCs provide traceability anchors, not a complete requirements catalogue or specification conformity assessment. Clinical service delivery or another materially different primary purpose would require reassessing the scope. Evaluation needs both goal-level scenarios and evidence for the supporting requirements.

## References

- [Five stakeholder outcomes](0001-five-stakeholder-outcomes.md)
- [Evidence limits](../source-basis.md#evidence-limits)
- [Evaluation scenarios](../evaluation-scenarios.md)
