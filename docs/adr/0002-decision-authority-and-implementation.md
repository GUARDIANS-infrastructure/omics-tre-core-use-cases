# ADR 0002: Separate decision authority from implementation

## Status

Accepted baseline, recorded retrospectively on 4 November 2026.

## Context

Data-governance approval, technical handling and operation can involve different organisations or people. Equating the ability to handle data with authority to approve its use or release would obscure accountability.

## Decision

Data Custodians make governance decisions for entrusted data. Data Stewards implement authorised handling instructions. The commissioning brief also calls these roles Data Controllers and Data Processors respectively; these functional descriptions do not establish legal equivalence. Actual authority and legal responsibilities must be established for each deployment.

Researchers request output release. Data Custodians or explicitly Authorised Reviewer Delegates assess and decide; Data Stewards implement release of the approved artefacts to the approved destination. Neither researcher access nor service-operation responsibility confers release authority by itself.

A person may hold several roles, but actions remain attributable to the role exercised. Custodian authority may involve several owners or an appointed committee. Delegation is limited to the authority explicitly granted.

## Alternatives considered

Combining Custodian and Steward into one undifferentiated role would conceal the difference between decision and execution. Assigning release approval to TRE Operators by default would bypass the stated authority boundary.

## Consequences

Access, handling and release decisions need identifiable authorities and instructions. Implementations may combine personnel without losing the responsibility distinction. Deployment-specific governance must define authority and delegation; the core model does not resolve them by naming roles.

## References

- [UC-01 and UC-04](../../use-cases/core-use-cases.md)
- [Source basis](../source-basis.md)
- [Contextual output release](0004-contextual-output-release-decisions.md)
