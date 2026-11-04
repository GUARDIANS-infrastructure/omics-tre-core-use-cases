# ADR 0005: Make resource funding and retention accountability explicit

## Status

Accepted baseline, recorded retrospectively on 4 November 2026.

## Context

Bursty computation, data movement and persistent storage create distinct resource commitments. A service can support research successfully in the short term while accumulating unfunded costs or retaining data without an agreed owner, term or disposition.

## Decision

Give resource funding and accountability a core goal in UC-05. Distinguish funding responsibilities for baseline operations, project computation and persistent storage. Attribute resource use to the responsible user or project and accommodate chargeback, upfront allocations, funded cloud accounts or HPC quotas. This does not require the TRE Operator to pay every bill.

Agree responsibility, duration, funding and disposition for retained data before work starts, and review them when projects or funding end. Funding does not authorise retention: UC-01 determines permitted handling and UC-02 implements the authorised instructions.

Keep the goal narrower than general service management. Do not prescribe an automatic job stop or one universal budget-enforcement policy in the core use case.

## Alternatives considered

Operation as an implicit archive transfers indefinite obligations to the service. Folding all operations into "sustainability" hides the resource commitment being evaluated. Mandatory abrupt budget stops or universal deletion on withdrawal would impose policies not settled by this model.

## Consequences

Evaluation must identify who pays and who remains responsible when research activity ends. Deployments need explicit budget, closure, retention and exception policies. Project closure crosses governance, handling and funding boundaries and requires coordination among the responsible roles.

## References

- [UC-05](../../use-cases/core-use-cases.md)
- [Financial and lifecycle evidence](../source-basis.md)
- [Closure and externally funded resource scenarios](../evaluation-scenarios.md)
