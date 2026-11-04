# Document export

Edit the Markdown and PlantUML sources, then run the harness from the project directory:

```sh
./tools/export.sh
```

The harness reads `use-cases/core-use-cases.md`, discovers its local image references, rebuilds each referenced SVG with a matching `.puml` source, and also writes a PNG beside it. It converts SVGs to temporary vector PDFs and writes the final document to `output/pdf/core-use-cases.pdf`. Figures stay sharp when zoomed or printed. No source text or captions are copied into the exporter.

The script locates its own directory, so it can also be invoked from elsewhere. Relative command-line paths are interpreted from the caller's current directory. Spaces in paths are supported.

## Dependencies

Install Python 3.10 or later, Java, PlantUML with Graphviz, and `rsvg-convert` (usually packaged as `librsvg2-bin` or `librsvg2-tools`). Create a Python environment once, from the project directory:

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

Repeat `--figure` for each SVG; the harness normally supplies these mappings. Direct PDF and raster image references need no mapping. `--title`, `--layout` and `--font-dir` are optional. Titles and version text otherwise come from the Markdown. Liberation Sans is detected in the standard Fedora and Ubuntu font directories; Helvetica is the fallback. Use `--font-dir` to select another directory.

Supported Markdown includes headings, paragraphs, emphasis, links, blockquotes, tables, flat ordered/unordered lists, fenced code blocks, rules and standalone local images. Nested lists, remote images and unsupported HTML produce an error instead of silently disappearing.

## Source links in CI

Set `SOURCE_BASE_URL` to a URL for the Markdown source directory, ending in `/`, to make relative links in the PDF point to the repository. The GitHub workflow supplies a URL pinned to the build commit. Direct Python callers can pass `--source-base-url` instead. Without this option, links remain relative to the local PDF location.
