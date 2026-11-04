#!/usr/bin/env python3
"""Derive document revision metadata from Git, without changing source files."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess


def revision_fields(commit, commit_timestamp, dirty):
    if commit is None:
        return dict(schema=1, commit=None, commit_timestamp=None, date=None,
                    dirty=True, label='Working copy (unversioned)', tag=None)
    if not re.fullmatch(r'[0-9a-f]{40,64}', commit):
        raise ValueError('Invalid source commit SHA')
    timestamp = datetime.fromisoformat(commit_timestamp)
    if timestamp.tzinfo is None:
        raise ValueError('The source commit timestamp must include its timezone')
    timestamp = timestamp.astimezone(timezone.utc)
    date = timestamp.date().isoformat()
    short = commit[:12]
    label = f'{date} · {short}'
    if dirty:
        label = f'Working copy · {label}'
    return dict(schema=1, commit=commit, commit_timestamp=timestamp.isoformat(),
                date=date, dirty=dirty, label=label,
                tag=f'build-{date.replace("-", "")}-{short}')


def get_revision(source):
    def git(*args):
        return subprocess.run(['git', '-C', str(source.resolve().parent), *args],
                              capture_output=True, text=True, check=True).stdout.strip()
    try:
        commit, timestamp = git('show', '-s', '--format=%H%n%cI', 'HEAD').splitlines()
        root = git('rev-parse', '--show-toplevel')
        # Include staged, unstaged and untracked files; ignored build outputs do not count.
        status = subprocess.run(
            ['git', '-C', root, 'status', '--porcelain=v1', '--untracked-files=all'],
            capture_output=True, text=True, check=True,
        ).stdout
        return revision_fields(commit, timestamp, bool(status))
    except (FileNotFoundError, subprocess.CalledProcessError):
        return revision_fields(None, None, True)


def validate_revision(data, require_clean=False):
    if not isinstance(data, dict) or data.get('schema') != 1 or type(data.get('dirty')) is not bool:
        raise ValueError('Invalid revision metadata')
    expected = revision_fields(data.get('commit'), data.get('commit_timestamp'), data['dirty'])
    if any(data.get(key) != value for key, value in expected.items()):
        raise ValueError('Revision metadata does not match its source commit')
    if require_clean and (data['dirty'] or not data['commit']):
        raise ValueError('Publishing requires a clean, committed source revision')
    if 'pdf_sha256' in data and not re.fullmatch(r'[0-9a-f]{64}', data['pdf_sha256']):
        raise ValueError('Invalid PDF digest')
    return data


def load_revision(path, require_clean=False):
    return validate_revision(json.loads(path.read_text(encoding='utf-8')), require_clean)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Source Markdown file')
    parser.add_argument('--output', type=Path, help='Write JSON metadata here')
    parser.add_argument('--require-clean', action='store_true')
    parser.add_argument('--pdf', type=Path, help='Validate a built PDF and record its SHA-256')
    args = parser.parse_args()
    try:
        if not args.input.is_file():
            raise ValueError(f'Source does not exist: {args.input}')
        data = validate_revision(get_revision(args.input), args.require_clean)
        if args.pdf:
            from pypdf import PdfReader
            metadata = PdfReader(args.pdf).metadata
            if metadata.get('/SourceCommit', '') != (data['commit'] or '') or metadata.get('/Subject') != data['label']:
                raise ValueError('The PDF was not built from this revision')
            data['pdf_sha256'] = hashlib.sha256(args.pdf.read_bytes()).hexdigest()
        text = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding='utf-8')
        else:
            print(text, end='')
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, f'revision.py: {error}\n')


if __name__ == '__main__':
    main()
