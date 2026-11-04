# ADR 0007: Identify and publish document revisions by source commit

## Status

Accepted on 4 November 2026.

## Context

Every successful main build should leave a PDF available beyond Actions artifact retention. A manually maintained version and date can drift from edited content. The project has no defined semantic-version compatibility contract for the document, and a build is not itself a new approval decision.

## Decision

Keep the Markdown free of manually maintained version and date labels. Generate PDF revision identity from the source commit's UTC date and SHA, and preserve the full SHA in PDF metadata and release notes. Mark local exports with non-ignored uncommitted repository changes as Working copy; exports without Git metadata are unversioned working copies.

Build on branch pushes, pull requests and manual dispatches. Publish only successful pushes to `main` and manual builds of `main`. Use one release per source revision, tagged `build-YYYYMMDD-SHA` using 12 SHA characters. A repeated build of the same source reuses its published release. An incomplete draft can be repaired and resumed.

Upload and verify the PDF before publishing a release. Never replace a published asset. Serialise publication jobs and advance the stable Latest download according to source ancestry, preserving the previous published PDF when builds or uploads fail. A deliberate rollback of `main` may become latest. Keep temporary Actions artifacts for branch and PR review, and optional additional milestone tags for selected commits.

## Alternatives considered

Manual semantic versions would require a policy and maintenance for changes that currently have no defined major/minor/patch meaning. A single rolling release would replace assets and weaken revision history. Actions artifacts alone expire; GitHub Pages would add a separate site deployment for a primarily PDF deliverable.

## Consequences

Readers can identify the exact source of a downloaded PDF, and the README has a stable latest-download link. Latest means the most recent successfully published main revision, not an unbuilt commit or a formal approval. Releases accumulate as source revisions are published. GitHub contents write permission is confined to the main-only publishing job; ordinary builds remain read-only. Initial availability begins with the first successfully published revision.

## References

- [Build and publication workflow](../../.github/workflows/build-pdf.yml)
- [Export and publication tooling](../../tools/README.md)
- [GitHub release links](https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases)
- [GitHub concurrency and queuing](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
