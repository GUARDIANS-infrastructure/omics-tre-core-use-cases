# Evaluation scenarios

These are conceptual probes of the model, not executed platform tests. Each identifies a concrete result an evaluator can ask a supplier or design to demonstrate.

- **A project is permitted to use variants for a consent-compatible subset, but not raw reads (UC-01, UC-02).** Recorded scope is reflected in actual accessible content, including multi-sample objects

- **A researcher needs to identify suitable data before requesting provision (UC-01, UC-02).** Available discovery metadata supports finding and selecting candidate data without exposing restricted information; subsequent access remains subject to authorisation

- **An authorised project combines assays for the same participants and samples (UC-02, UC-03).** Raw and derived data retain their participant, sample and assay relationships; the required versioned references, protein databases or spectral libraries remain identifiable and usable

- **A large ingress is interrupted or fails integrity verification (UC-02).** Partial or corrupt data is not presented as ready; progress and recovery are visible

- **Two projects use the same sequence collection (UC-02).** Isolation and independent permissions hold without assuming full duplication

- **A researcher explores data interactively and develops a workflow before running an established pipeline (UC-03).** The tools, authorised data and suitable resources support each mode of work; recorded inputs, references, software and parameters support reproducibility without requiring a large batch run

- **A workflow fans out across samples and needs a high-memory aggregation stage (UC-03, UC-05).** The required stages execute within the allocation; resource usage is attributable

- **A reference or tool version changes before re-analysis (UC-02, UC-03).** Earlier results retain their version identity; new runs explicitly select and record versions

- **A tool needs containers or a licence callback (UC-03, UC-04).** Controlled software provision does not create an uncontrolled output channel

- **A release includes rare variants, logs or model artefacts; a prior export enables linkage (UC-04).** Competent review considers combined risk and binds its decision to the exact artefacts and destination

- **Permission expires while work or cached copies remain (UC-01, UC-02, UC-03).** The documented transition policy is applied, with restricted future use and attributable handling of active work and derived data

- **A project closes with some data to retain and some copies to remove (UC-01, UC-02, UC-05).** Continuing access and handling have explicit authorisation; retained material has a responsible owner, duration and funding; **Data Stewards** implement the authorised retention and removal instructions, including the specified treatment of copies

- **A research group supplies a funded cloud account or an HPC quota (UC-05).** Usage and liability remain attributable without requiring the TRE operator to purchase all computation centrally

- **Two independently governed TREs contribute to an analysis (All five).** Each authority and allocation remains effective; intermediate exchange and external release have explicit approval paths

These probes complement the [source evidence](source-basis.md) and [decision records](adr/README.md). They do not replace the supporting requirements or establish platform conformity.
