# ADR 0004: Decide output release using the actual artefacts and context

## Status

Accepted baseline, recorded retrospectively on 4 November 2026.

## Context

Omics outputs include participant-level derivatives, aggregates, models, logs and complex binary formats. A description such as "derived" or "aggregate" does not establish that an output is safe to release. Prior releases may also change the significance of a later output.

## Decision

Assess the actual output, intended destination and applicable disclosure and use conditions. Bind a release decision to the approved artefacts and destination, and implement only that approved release. Allow specialist assessment where format or disclosure complexity requires it.

Treat a pipeline's prior approval or characterised outputs as evidence for assessment, not a universal release permission. Do not prescribe a universal genomic safety threshold or assume that visual inspection can establish safety for every format. Assign decision authority as recorded in ADR 0002.

## Alternatives considered

Automatically treating all outputs of an authorised analysis as releasable collapses the distinction between use and disclosure. Universal output-type allowlists or fixed aggregate thresholds would substitute general assumptions for contextual assessment.

## Consequences

Output review and release remain separately observable responsibilities. Local policy must specify disclosure criteria and review procedures, including how earlier releases and permitted automated checks are considered. Automation should support these decisions without silently extending their scope.

## References

- [Decision authority](0002-decision-authority-and-implementation.md)
- [External output-release evidence](../source-basis.md#external-checks)
- [Release and linkage scenario](../evaluation-scenarios.md)
