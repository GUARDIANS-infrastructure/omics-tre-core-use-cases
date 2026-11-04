v1.1, 28 October 2026.

# Core use cases for a human omics TRE

These five use cases define the core goals for evaluating or designing a human omics Trusted Research Environment. They cover primary and derived human omics data with linked phenotypic, clinical and demographic information.

## Roles

| Role | Responsibility |
| --- | --- |
| **Researcher** | Conducts research using authorised data. |
| **Data Custodian** | Makes governance decisions for entrusted data. |
| **Data Steward** | Implements authorised data handling instructions. |
| **TRE Operator** | Provides and operates the TRE service. |
| **Funder** | Commits money or resources to the service or its projects. |
| **Authorised Reviewer Delegate** | Makes delegated release decisions. |

A person may hold several roles, with actions attributable to the role exercised.

## UC-01 Authorise access to omics data

> *As a* **Data Custodian**, *I want* to authorise who may use which omics data for a defined purpose and period, *so that* research respects the conditions under which the data was entrusted.

#### Enabling roles

**Researchers** explain the proposed use; **Data Stewards** enforce permissions, changes, expiry and revocation.

#### Omics context

Permissions may distinguish participants, samples, data types and dataset releases. For genomic data, permission may also distinguish sequence regions: access to regional variant calls need not permit whole-genome reads. Multi-participant files must respect the approved selection.

## UC-02 Make omics data available at scale

> *As a* **Data Steward**, *I want* to make the authorised omics data available to a research project, *so that* **Researchers** can use the correct data at the required scale.

#### Enabling roles

**Data Custodians** specify the permitted data; **TRE Operators** provide the means to access it.

#### Omics context

Large datasets, linked phenotypes, indexes and versioned references must remain usable together. Preserve complex relationships among participants, samples, assays and raw and derived data. References may include genome assemblies, protein sequence databases and spectral libraries. For example, sequence collections can exceed 100 TB and contain many large files. Provision may require long transfers, cold retrieval or controlled access to existing copies. It must preserve integrity and isolation, use resources efficiently, including avoiding unnecessary duplication, and support authorised refresh and removal.

## UC-03 Run omics workflows at scale

> *As a* **Researcher**, *I want* to run reproducible omics analyses and workflows on authorised data using suitable scalable resources, *so that* I can answer research questions within the TRE.

#### Enabling roles

**TRE Operators** enable the required tools, reference datasets, storage, workflow execution and compute resources within the agreed allocation.

#### Omics context

Workflows may run wide across many samples and deep through many stages, with resource requirements varying by stage. Stages may require high memory, large scratch space, or GPGPUs. Data access patterns vary and may require optimising for high-throughput or low-latency, high-frequency I/O. 

Analyses depend on diverse, changing tools, containers and reference datasets. **TRE Operators** must be able to update them through a controlled, versioned process. Each run must record input releases and the versions of its references, workflow and software, together with its parameters.

## UC-04 Approve omics output release

> *As a* **Data Custodian** or **Authorised Reviewer Delegate**, *I want* to assess and decide requests to release omics research outputs, *so that* useful results can leave the TRE within the applicable disclosure and use conditions.

#### Enabling roles

**Researchers** submit outputs and their intended destination; **Data Stewards** release only the approved artefacts to the approved destination.

#### Omics context

Derived data such as variants, sequence regions, and learned models, and auxiliary outputs such as logs and summaries, can disclose participant information. Neither "derived" nor "aggregate" status establishes safety. Complex data and model formats may require specialist assessment.

## UC-05 Fund and account for TRE resource use

> *As a* **TRE Operator**, *I want* to agree funding responsibilities and account for resource use, *so that* the TRE can sustain research without unfunded computation or persistent storage costs.

#### Enabling roles

**Funders** commit resources against agreed purposes; **Researchers** and **Data Custodians** agree demand, funding responsibilities and data disposition.

#### Omics context

Bursty computation, large retained datasets and transfers can dominate total operating cost. Project computation and persistent storage need separate funding responsibilities from baseline operations. A sustainable operating model requires project computation and storage costs to be attributable to the responsible user or project, with chargeback or upfront resources such as a funded cloud account or HPC quota. Agree responsibility, duration, funding and disposition for retained data before work starts, and review these commitments when the project or funding ends.

## UML use case diagrams

![Figure 1. Core use cases for a human omics TRE](core-use-cases.svg)

Figure 1 shows the primary and enabling roles for each use case. The boundary is the TRE system; lines indicate participation. [Editable PlantUML source](core-use-cases.puml).

Figure 2 illustrates concerns arising within the human omics scope using genomics examples. It shows a principal role for each use case.

![Figure 2. Genomics-specific concerns for the five core use cases](core-use-cases-annotated.svg)

[Editable PlantUML source for Figure 2](core-use-cases-annotated.puml).

