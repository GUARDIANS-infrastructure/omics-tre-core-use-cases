# Source basis

This file records evidence and its limits for the [core use cases](../use-cases/core-use-cases.md). Significant modelling choices and alternatives are recorded in [ADRs](adr/README.md); conceptual evaluation probes are in [evaluation-scenarios.md](evaluation-scenarios.md).

## Local evidence

The original working documents were supplied during analysis and are not included in this repository. Their names and relevant sections are retained here for traceability.

| Input | Material used |
| --- | --- |
| Commissioning brief (`README.md` in the original workspace) | Five concise actor-oriented goals; competing stakeholder interests; human omics scope; usefulness to product owners, architects and engineers |
| `meta-plan.md`, Core use cases | Candidate goals; Custodian decision authority; Steward implementation; separately accountable computation and retention |
| `Requirements.docx`, opening requirements | Datasets of at least 100 TB; multiple compute nodes; heterogeneous resources; workflow orchestration |
| `Satre.docx`, sections 2.1, 3.1, 3.2 and 3.3 | Proposed genomic workload requirements: scale, references, permissions, output assessment and lifecycle handling |
| `Satre.docx`, sections 2.3 and 4.4 and reviewer comments | Cost attribution, alternative funding models and disputed automatic budget enforcement |
| `TRE Working Group - TOR and Minutes.docx`, 28 April, 26 May, 25 August, 22 September and 20 October 2026 | Controlled in-situ use, release barriers, I/O, variable compute, governance, closure, cost controls and implementation diversity |
| `Ecosystem models.docx`, Centralized, Federated and Distributed | Different distributions of data, services and governance |

Requirements, proposals, reviewer comments and meeting observations carry different evidential weight. Proposed extensions in the SATRE review are not adopted requirements merely because they appear there. The 24 November agenda entry was future work at the time of the 28 October analysis. Contemporaneous notes and explicit comments take precedence over later machine-generated recaps where they differ. Referenced data-copying and data-release documents were not supplied, so their identifiers were not treated as independent evidence.

## External checks

The comparison uses [SATRE v2.0.1][satre-version], released 23 July 2026, rather than a moving development branch.

The following is selective traceability to the [versioned specification][satre-spec], not a conformity assessment. Identifiers point to supporting requirements; the five-goal grouping is our synthesis.

| Goal | Relevant SATRE references |
| --- | --- |
| UC-01 | 1.4.01–1.4.04; 1.5.04; 3.2.01–3.2.04 |
| UC-02 | 3.1.03–3.1.04; 3.1.08–3.1.15; 3.4.01–3.4.02 |
| UC-03 | 2.1.10–2.1.16; 2.2.09–2.2.11; 2.3.01–2.3.04 |
| UC-04 | 3.1.05–3.1.07; 3.3.01–3.3.09 |
| UC-05 | 1.4.01; 1.4.04; 2.2.13–2.2.15; 2.3.01–2.3.04; 4.4.01–4.4.04 |

SATRE already addresses scalable compute, including HPC schedulers, and difficult outputs, including model weights. The genomics profile strengthens the required workload fit; it does not claim these concerns are absent from SATRE. Its clipboard control, 2.1.01, must be reconciled with the local MVP position where relevant. Omitting a desktop does not by itself establish conformity. Federation requires additional agreements under Pillar 5; a trusted identity alone does not authorise data use. These points follow the [specification][satre-spec].

[GA4GH DUO][ga4gh-duo] provides standard, machine-readable terms for permitted data use. This supports separating a permission decision in UC-01 from its implementation in UC-02. An ontology helps express conditions; it does not establish permission by itself. That separation is a design inference.

[GA4GH WES][ga4gh-wes] describes workflow submission and monitoring; [GA4GH TES][ga4gh-tes] describes asynchronous execution of tasks on resources including HPC and cloud. These support an implementation-neutral UC-03. Neither API nor a particular workflow engine is mandated by the core set.

[Genomics England's export guidance][genomics-england] assesses results in context, recognises residual risk in summary data, and considers combinations with earlier exports. Its rules distinguish variant-level exports and restrict difficult file formats. This supports UC-04's separate decision and exact release scope. Its thresholds are local policy examples, not universal genomic safety thresholds.

The [GA4GH responsible sharing framework][ga4gh-framework] places scientific benefit alongside responsible governance. The [AIATSIS research ethics framework][aiatsis] recognises Indigenous self-determination and ongoing governance. Our design inference is that relevant participant and community conditions must inform authorisation, permitted use and release. A Custodian role must accommodate the required authorities rather than replace them.

## Broader omics probes

[PRIDE's submission guidance][pride] describes raw instrument data, processed results, sample metadata, protein databases and spectral libraries. [MetaboLights][metabolights] describes linked samples, assays, protocols, raw and derived data, and annotations. [Cell Ranger ARC][cell-ranger-arc] describes linked gene-expression and chromatin-accessibility analysis. These examples informed conceptual probes of provision and analysis across the broader omics scope; they are not platform tests.

## Evidence limits

The SATRE mapping above provides selective traceability only. The five-goal grouping and the allocation of supporting scenarios are design interpretations, recorded in ADRs. The local documents and examples do not establish that a particular existing product fails, that these concerns are unique to omics, or that every omics workload has been covered.

For supplier or design evaluation, define a measured workload envelope and demonstrate the relevant scenarios. Exact performance targets, disclosure criteria, delegated authorities, retention obligations and budget responses remain detailed requirements and deployment-policy work.

[satre-version]: https://satre-specification.readthedocs.io/en/v2.0.1/
[satre-spec]: https://satre-specification.readthedocs.io/en/v2.0.1/specification.html
[ga4gh-duo]: https://www.ga4gh.org/product/data-use-ontology-duo/
[ga4gh-wes]: https://ga4gh.github.io/workflow-execution-service-schemas/docs/
[ga4gh-tes]: https://ga4gh.github.io/task-execution-schemas/docs/
[genomics-england]: https://re-docs.genomicsengland.co.uk/airlock_rules/
[ga4gh-framework]: https://www.ga4gh.org/framework/
[aiatsis]: https://aiatsis.gov.au/research/ethical-research/research-ethics-framework
[pride]: https://github.com/PRIDE-Archive/pride-resources/blob/main/guidelines/pride-submission-formats-guidelines.md
[metabolights]: https://www.ebi.ac.uk/training/online/courses/metabolights-quick-tour/searching-and-visualising-data-in-metabolights/study-page/
[cell-ranger-arc]: https://www.10xgenomics.com/support/software/cell-ranger-arc/2.1/algorithms-overview/algorithms-overview
