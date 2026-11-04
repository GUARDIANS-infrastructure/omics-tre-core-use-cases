# Omics TRE core use-cases

Five core use cases for evaluating or designing a human omics Trusted Research Environment.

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

[Build PDF](.github/workflows/build-pdf.yml) runs on every push to any branch, on pull requests, and when started manually. There are no path filters or cancellation rules that skip newer builds. Each push builds the pushed revision; a push containing several commits builds its final revision.

After a successful run, open **Actions → Build PDF → the run → Artifacts** and download `core-use-cases.pdf`. The PDF is uploaded directly and retained for 30 days. Its editable-source links point to the exact build commit. Only source files and tooling are committed; builds do not write generated files back to the repository.

## Initialise the repository

This directory is ready for:

```sh
git init -b main
git add .
git commit -m "Add omics TRE core use cases and PDF build"
```

Use `omics-tre-core-use-cases` as the GitHub repository slug. Create the remote under your chosen account or organisation, then add its URL as `origin` and push `main` to trigger the first hosted build.
