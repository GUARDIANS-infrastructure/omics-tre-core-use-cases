#!/usr/bin/env python3
"""Publish a validated main-build PDF. CI serialises calls to this tool."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote

from revision import load_revision


class GitHub:
    def run(self, *args):
        result = subprocess.run(['gh', *args], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or result.stdout.strip())
        return result.stdout

    def api(self, path, optional=False):
        try:
            return json.loads(self.run('api', path))
        except RuntimeError as error:
            if optional and 'HTTP 404' in str(error):
                return None
            raise

    def release(self, repo, tag):
        # The REST by-tag endpoint finds published releases only. The CLI also
        # finds drafts by their pending tag, before that Git tag exists.
        try:
            found = json.loads(self.run('release', 'view', tag, '--repo', repo,
                                        '--json', 'databaseId'))
        except RuntimeError as error:
            if str(error).strip().lower() == 'release not found':
                return None
            raise
        return self.api(f'repos/{repo}/releases/{found["databaseId"]}')

    def tag_target(self, repo, tag):
        # An unpublished draft may have no Git tag yet. Check the reference
        # endpoint (404 when absent); /commits/{tag} can instead return 422.
        encoded = quote(tag, safe='')
        reference = self.api(f'repos/{repo}/git/ref/tags/{encoded}', optional=True)
        if reference is None:
            return None
        # Resolve via commits so annotated and lightweight tags both yield the
        # source commit, rather than an annotated tag object's SHA.
        return self.api(f'repos/{repo}/commits/{encoded}')['sha']


def should_promote(github, repo, commit, tag):
    latest = github.api(f'repos/{repo}/releases/latest', optional=True)
    if latest is None:
        return True
    if latest['tag_name'] == tag:
        return False
    comparison = github.api(f'repos/{repo}/compare/{quote(latest["tag_name"], safe="")}...{commit}')
    if comparison['status'] in {'ahead', 'identical'}:
        return True
    # A deliberate main rollback is publishable, but a late older build is not latest.
    head = github.api(f'repos/{repo}/commits/main')['sha']
    if head == commit:
        return True
    if comparison['status'] == 'diverged':
        current_history = github.api(f'repos/{repo}/compare/{commit}...{head}')
        return current_history['status'] in {'ahead', 'identical'}
    if comparison['status'] == 'behind':
        return False
    raise ValueError(f'Unknown commit comparison: {comparison["status"]}')


def publish(github, repo, pdf, metadata):
    from revision import validate_revision
    validate_revision(metadata, require_clean=True)
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if metadata.get('pdf_sha256') != digest:
        raise ValueError('PDF digest differs from the validated build artifact')
    commit, tag = metadata['commit'], metadata['tag']
    release = github.release(repo, tag)
    if release is None:
        notes = (f'Source commit: {commit}\n\n'
                 f'Source commit date (UTC): {metadata["commit_timestamp"]}\n\n'
                 f'PDF SHA-256: {digest}\n\n'
                 'Automatically built from a clean main revision.\n')
        with tempfile.TemporaryDirectory(prefix='pdf-release-') as directory:
            path = Path(directory) / 'notes.md'
            path.write_text(notes, encoding='utf-8')
            github.run('release', 'create', tag, '--repo', repo, '--target', commit,
                       '--draft', '--latest=false', '--title', f'Document revision {metadata["label"]}',
                       '--notes-file', str(path))
        release = github.release(repo, tag)
    target = github.tag_target(repo, tag)
    if target is not None and target != commit:
        raise ValueError(f'Release tag {tag} points to a different source commit')
    if target is None and (not release['draft'] or release.get('target_commitish') != commit):
        raise ValueError('Release has neither the expected tag nor an exact pending source commit')
    if release.get('prerelease'):
        raise ValueError('An automated document release must not be a prerelease')
    if release['draft']:
        # A retry may repair an incomplete draft; published assets are never replaced.
        github.run('release', 'upload', tag, str(pdf), '--repo', repo, '--clobber')
        release = github.release(repo, tag)
        asset = next((a for a in release['assets'] if a['name'] == pdf.name and a['state'] == 'uploaded'), None)
        if asset is None or asset.get('digest') != f'sha256:{digest}':
            raise ValueError('The uploaded release asset could not be verified')
        promote = should_promote(github, repo, commit, tag)
        github.run('release', 'edit', tag, '--repo', repo, '--target', commit,
                   '--draft=false', f'--latest={str(promote).lower()}')
    else:
        # Keep the original artifact even if a rerun produces different PDF timestamps.
        if not any(a['name'] == pdf.name and a['state'] == 'uploaded' for a in release['assets']):
            raise ValueError('The published release is missing its PDF; refusing to alter it')
        if should_promote(github, repo, commit, tag):
            github.run('release', 'edit', tag, '--repo', repo, '--latest')
    return tag


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, help='GitHub owner/repository')
    parser.add_argument('--pdf', type=Path, required=True)
    parser.add_argument('--metadata', type=Path, required=True)
    args = parser.parse_args()
    try:
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', args.repo):
            raise ValueError('Expected a GitHub owner/repository')
        if args.pdf.name != 'core-use-cases.pdf':
            raise ValueError('The stable download requires the asset name core-use-cases.pdf')
        tag = publish(GitHub(), args.repo, args.pdf, load_revision(args.metadata, require_clean=True))
        print(f'Published or reused release: {tag}')
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f'publish_release.py: {error}\n')


if __name__ == '__main__':
    main()
