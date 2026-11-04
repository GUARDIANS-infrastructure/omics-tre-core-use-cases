# ADR 0003: Evaluate omics workload fit without prescribing a platform

## Status

Accepted baseline, recorded retrospectively on 4 November 2026.

## Context

The supplied requirements describe large primary datasets, complex relationships, heterogeneous computation, workflow orchestration and difficult data movement. The intended scope includes human omics beyond genomics and environments such as cloud, HPC and federation.

## Decision

Specify the workload conditions that provision and analysis must satisfy, while keeping core goals independent of a particular infrastructure, workflow engine or resource-allocation mechanism. Do not require cloud autoscaling, a universal reference mount or a particular vendor as part of a core goal.

Evaluate the combination of data relationships, permission granularity, scale, dependency diversity, resource demands and disclosure considerations. Preserve relationships among participants, samples, assays and raw and derived data. Include non-genomic and combined-assay examples when testing the broader omics scope.

Turn "at scale" into a measured workload envelope during evaluation: declared dataset and object sizes, throughput, latency, scratch demand, task concurrency and completion expectations. The local 100 TB starting point is an evaluation input, not a universal definition of omics.

## Alternatives considered

A fixed large virtual desktop is insufficient support for non-interactive, heterogeneous workflows. Mandating a particular cloud provisioning pattern would constrain HPC and other valid implementations. Renaming genomic requirements as omics without testing representative workloads would leave the scope claim unsupported.

## Consequences

Suppliers and designs must demonstrate workload fit rather than rely on infrastructure labels. Exact performance targets, scheduling policies and supported formats remain detailed requirements. The examples do not prove that any particular product fails, or that other research domains cannot share these demands.

## References

- [Local requirements and external checks](../source-basis.md)
- [Evaluation scenarios](../evaluation-scenarios.md)
