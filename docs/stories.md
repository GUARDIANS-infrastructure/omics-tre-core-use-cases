## Stories in focus

* `US-01.01` ([UC-01](core-use-cases.md#uc-01-authorise-access-to-omics-data)) *As a* **Data Custodian** *I want* to provide the **TRE Operator** a structured definition of a project as (minimally):
  * a list of controlled-access data resources
  * a list of Researcher identities
  * an expiry date

  *so that* secure, time-limited access to the data can be automatically provisioned for the specific Researchers in the project.

* `US-02.01` ([UC-02](core-use-cases.md#uc-02-make-omics-data-available-at-scale)) *As a* **Data Steward**, *I want* to make the approved subset of a large sequencing collection available to a project, with its linked sample metadata and versioned reference files, *so that* Researchers can start their analysis with the complete set of authorised inputs.
* `US-03.01` ([UC-03](core-use-cases.md#uc-03-run-omics-workflows-at-scale)) *As a* **Researcher** *I want* the TRE to provide a workflow orchestration service backed by sufficient batch computing resources *so that* I can run oncoanalyser or an equivalent cancer analysis pipeline on a cohort of 1000 T/N pairs, 60x/30x WGS fastqs or lossless bam/cram input, in "a reasonable time" e.g. 100 jobs wide.
* `US-04.01` ([UC-04](core-use-cases.md#uc-04-approve-omics-output-release)) *As an* **Authorised Reviewer Delegate**, *I want* to review a Researcher’s requested export of variant summaries and workflow logs for disclosure risk and record which files may go to the requested destination, *so that* the Data Steward can carry out the release as approved.
* `US-05.01` ([UC-05](core-use-cases.md#uc-05-fund-and-account-for-tre-resource-use)) *As a* **TRE Operator** *I want* project **Researchers** to bear the cost of the secure temporary storage and computational resources that are provisioned to their projects within the TRE *so that* operations are sustainable.

## Stories explicitly out of scope

* `OOS-01` *As a* **Researcher** I use data exploration and selection tools within the TRE to define the cohort or dataset that I want to work on within the TRE
* `OOS-02` *As a* **Data Custodian** I upload my datasets to the TRE to serve as primary storage
