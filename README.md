# Omics TRE core use-cases

Five core use cases for evaluating or designing a human omics Trusted Research Environment.

[View latest PDF](https://github.com/GUARDIANS-infrastructure/omics-tre-core-use-cases/blob/pdf/core-use-cases.pdf) · [Download the latest PDF](https://github.com/GUARDIANS-infrastructure/omics-tre-core-use-cases/releases/latest/download/core-use-cases.pdf) · [All published revisions](https://github.com/GUARDIANS-infrastructure/omics-tre-core-use-cases/releases)

The preview and download become available after their first successful publication from `main`.

## Sources and output

Edit these sources:

- [Core use cases](use-cases/core-use-cases.md): the document text.
- [Figure 1](use-cases/core-use-cases.puml): roles and participation.
- [Figure 2](use-cases/core-use-cases-annotated.puml): genomics-specific annotations.

The build renders the PlantUML sources to SVG and PNG beside the sources, then produces `output/pdf/core-use-cases.pdf`. Generated files are ignored by Git. The Markdown's embedded diagrams become visible after a local build.

## Build locally

Use Bash and Python 3.10 or later. CI uses Python 3.12 on Ubuntu 24.04. On Ubuntu/Debian, install the system dependencies:

```sh
sudo apt-get update
sudo apt-get install -y default-jre-headless plantuml graphviz librsvg2-bin fonts-liberation
```

Create a Python environment and build:

```sh
python3 -m venv tools/.venv
tools/.venv/bin/python -m pip install -r tools/requirements.txt
./tools/export.sh
```

Re-run `./tools/export.sh` after editing either the Markdown or PlantUML. It always rebuilds referenced diagrams before exporting the PDF. See [the tooling documentation](tools/README.md) for custom inputs, output paths, page layout and dependency overrides.

## GitHub build

[Build PDF](.github/workflows/build-pdf.yml) runs on every branch push except to `pdf`, on pull requests, and when started manually. Each push builds the pushed revision; a push containing several commits builds its final revision.

Every successful build uploads a `pdf-build` Actions artifact containing `pdf/core-use-cases.pdf` and `revision.json`, retained for 30 days. Branch and pull-request builds stop there.

Successful pushes to `main`, and manual builds of `main`, also publish a GitHub release with the PDF attached. Each source commit has a tag such as `build-20261104-abc123456789`. A rerun reuses an existing published release; an interrupted draft can be resumed. The PDF is attached and verified before the release is published. Published assets are never replaced.

Publication jobs are queued separately from builds. Older builds that finish late cannot move the latest download backwards; a failed build or upload leaves the previous published PDF available. A deliberate rollback of `main` can publish that revision as latest. The download link above refers to the latest successfully published main revision. Release PDFs are independent of the temporary Actions artifact retention.

After publishing, the action copies the latest release PDF to `core-use-cases.pdf` on the dedicated `pdf` branch for viewing in GitHub. Those commits stay off `main`, and pushes to `pdf` do not trigger builds.

## Document revisions

Do not maintain a semantic version or date in the Markdown. The exporter adds a source revision to the PDF heading, footer and metadata using the Git commit's UTC date and its first 12 SHA characters. The full SHA is stored in PDF metadata and release notes. These identify a source revision, not an approval status.

Local builds with staged, unstaged or untracked non-ignored repository changes say **Working copy**. Generated images, PDFs and ignored local environments do not make a clean checkout dirty. Exports outside Git say **Working copy (unversioned)**. The date identifies the source commit, not the wall-clock time at which someone reruns the build.

Selected commits can receive additional milestone tags later, without requiring version-number edits for every change.

## Model rationale and evaluation

- [Decision records](docs/adr/README.md) capture the model boundaries and significant choices.
- [Source basis](docs/source-basis.md) records evidence and its limits.
- [Evaluation scenarios](docs/evaluation-scenarios.md) provide conceptual probes for supplier or design reviews.
