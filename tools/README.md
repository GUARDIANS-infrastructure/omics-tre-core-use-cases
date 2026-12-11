# Document export

Edit the [core use-case text](../docs/core-use-cases.md) in `docs/`. The PlantUML sources for [roles and participation](../docs/diagrams/core-use-cases.puml) and [genomics annotations](../docs/diagrams/core-use-cases-annotated.puml) live in `docs/diagrams/`. A local build makes the embedded diagrams visible in the Markdown preview.

Edit the Markdown and PlantUML sources, then run the harness from the project directory:

```sh
./tools/export.sh
```

The harness reads `docs/core-use-cases.md`, discovers its local image references, rebuilds each referenced SVG with a matching `.puml` source, and also writes a PNG beside it. It converts SVGs to temporary vector PDFs and writes the final document to `output/pdf/core-use-cases.pdf`. Figures stay sharp when zoomed or printed. No source text or captions are copied into the exporter.

The script locates its own directory, so it can also be invoked from elsewhere. Relative command-line paths are interpreted from the caller's current directory. Spaces in paths are supported.

## Dependencies

Install Bash, Python 3.10 or later, Java, PlantUML with Graphviz, and `rsvg-convert` (usually packaged as `librsvg2-bin` or `librsvg2-tools`). On Debian or Ubuntu, install the build tools and PDF font with:

```sh
sudo apt-get update
sudo apt-get install -y default-jre-headless plantuml graphviz librsvg2-bin fonts-liberation
```

Create a Python environment once, from the project directory:

```sh
python3 -m venv tools/.venv
tools/.venv/bin/python -m pip install -r tools/requirements.txt
```

The harness prefers `tools/.venv/bin/python`, otherwise `python3`. Set `PYTHON` to use another interpreter that already has these packages. Set `PLANTUML` to another PlantUML executable, or `PLANTUML_JAR` to a jar to run with Java. `RSVG_CONVERT` overrides the SVG converter executable. Temporary files are removed automatically, including after a failure; the final PDF is replaced only after a successful export.

## Other inputs and outputs

```sh
./tools/export.sh path/to/document.md path/to/result.pdf
./tools/export.sh path/to/document.md
./tools/export.sh --help
```

With no output argument, the destination is `output/pdf/<input-name>.pdf` under the project. Referenced image paths are resolved relative to the Markdown source, and PDF links are resolved relative to the output location. Use one image per Markdown paragraph. An SVG without a matching `.puml` is used as supplied. Only diagrams referenced by the Markdown are rebuilt; diagram sources should each contain a single unnamed `@startuml` block. Relative PlantUML `!include` paths are resolved beside that source.

## Page layout

`core-use-cases.layout.json` preserves the current document's pagination: UC-03 begins a new page, the diagram section begins a new page, and the Figure 2 introduction begins a landscape page. The most recent level 2 heading is repeated on that page. These rules match text prefixes, so update them if you rename those headings or introductions.

The default layout is applied only to the project's `core-use-cases.md`. Other documents use automatic pagination. To override either choice:

```sh
./tools/export.sh --no-layout
./tools/export.sh other.md other.pdf --layout path/to/layout.json
```

Layout JSON accepts `page_break_before`, `landscape_before` and `portrait_before` lists of text prefixes, plus a `repeat_heading` boolean. Each rule applies once, to the first matching block. Wide vector figures automatically start a landscape page if needed. The layout file can start that page earlier, so an introductory paragraph stays with its figure.

## Calling the Python exporter directly

```sh
tools/.venv/bin/python tools/export.py \
  --input path/to/document.md \
  --output path/to/result.pdf \
  --figure /absolute/path/to/diagram.svg=/absolute/path/to/diagram.pdf
```

Repeat `--figure` for each SVG; the harness normally supplies these mappings. Direct PDF and raster image references need no mapping. `--title`, `--layout` and `--font-dir` are optional. The title otherwise comes from the Markdown; revision identity is derived from Git. Liberation Sans is detected in the standard Fedora and Ubuntu font directories; Helvetica is the fallback. Use `--font-dir` to select another directory.

Supported Markdown includes headings, paragraphs, emphasis, links, blockquotes, tables, flat ordered/unordered lists, fenced code blocks, rules and standalone local images. Nested lists, remote images and unsupported HTML produce an error instead of silently disappearing.

## Optional source links

Set `SOURCE_BASE_URL` to a URL for the Markdown source directory, ending in `/`, to make relative links in the PDF point to the repository. The core use cases document intentionally contains no editable-source links; this option is available for other documents that need them. Direct Python callers can pass `--source-base-url` instead. Without this option, links remain relative to the local PDF location.

## Revision identity

The PDF heading and footer use the source commit’s UTC date and first 12 SHA characters. PDF metadata and release notes record the full SHA. Use Git milestone tags when needed and keep revision dates and version numbers out of the Markdown.

The harness freezes Git metadata before rendering, using `revision.py`, and passes it to the exporter as `--revision-file`. Direct Python exports infer the revision from the input Markdown's repository unless this option is supplied. `REVISION_FILE` lets CI supply frozen metadata. Uncommitted staged, unstaged and untracked non-ignored repository changes produce a Working copy label. Generated and ignored files do not affect it.

Use `revision.py --input document.md --output revision.json --require-clean` to require a committed source. Adding `--pdf result.pdf` checks the PDF's source metadata and records its SHA-256 digest. The release job validates that digest before any GitHub writes.

`publish_release.py` is a CI publishing tool requiring GitHub CLI and a token with repository contents write permission. It accepts `--repo`, `--metadata` and `--pdf`. It creates a draft at the exact source commit, verifies the uploaded PDF and only then publishes. It resumes incomplete drafts and never replaces a published asset. Calls must be serialised; the workflow uses GitHub's `queue: max` concurrency mode. It checks commit ancestry before advancing Latest so a slower older build cannot replace a newer published revision.

## GitHub builds and publication

The [Build PDF workflow](../.github/workflows/build-pdf.yml) uses Python 3.12 on Ubuntu 24.04. It runs on branch pushes other than `pdf`, on pull requests and on manual dispatch. Each successful build uploads a `pdf-build` artifact containing `pdf/core-use-cases.pdf` and `revision.json`, retained for 30 days.

Successful pushes to `main` and manual builds of `main` also publish a GitHub release with the PDF attached and a source-based tag such as `build-20261104-abc123456789`. The latest successfully published PDF is copied to the `pdf` branch for GitHub preview. The preview and download become available after the first successful publication. A failed build or upload leaves the previous published PDF available. A deliberate rollback of `main` can publish the rollback revision as Latest.

## Tests

Run the tests without making any GitHub writes:

```sh
python3 -m unittest discover -s tests -v
```
