"""Exercise provenance and release failure/retry behaviour without GitHub writes."""

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
from revision import get_revision, revision_fields, validate_revision
from publish_release import GitHub, publish, should_promote


COMMIT = 'a' * 40
OTHER = 'b' * 40
TIMESTAMP = '2026-11-04T00:30:00+11:00'


class RevisionTests(unittest.TestCase):
    def test_identity_uses_commit_date_in_utc(self):
        data = revision_fields(COMMIT, TIMESTAMP, False)
        self.assertEqual(data['date'], '2026-11-03')
        self.assertEqual(data['tag'], 'build-20261103-aaaaaaaaaaaa')
        self.assertEqual(data['label'], '2026-11-03 · aaaaaaaaaaaa')

    def test_metadata_cannot_claim_a_different_identity(self):
        data = revision_fields(COMMIT, TIMESTAMP, False)
        data['tag'] = 'build-something-else'
        with self.assertRaises(ValueError):
            validate_revision(data)

    def test_dirty_and_unversioned_sources_are_not_publishable(self):
        for data in [revision_fields(COMMIT, TIMESTAMP, True), revision_fields(None, None, True)]:
            self.assertIn('Working copy', data['label'])
            with self.assertRaises(ValueError):
                validate_revision(data, require_clean=True)

    def test_real_git_detects_staged_unstaged_and_untracked_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def git(*args):
                return subprocess.run(['git', '-C', folder, *args], check=True, capture_output=True)
            git('init', '-b', 'main')
            git('config', 'user.name', 'Revision Test')
            git('config', 'user.email', 'test@example.invalid')
            source = root / 'document.md'
            source.write_text('# Document\n')
            (root / '.gitignore').write_text('output/\n')
            git('add', '.')
            git('commit', '-m', 'Initial source')
            self.assertFalse(get_revision(source)['dirty'])
            (root / 'output').mkdir()
            (root / 'output/result.pdf').write_bytes(b'ignored output')
            self.assertFalse(get_revision(source)['dirty'])
            source.write_text('# Edited source\n')
            self.assertTrue(get_revision(source)['dirty'])
            git('add', 'document.md')
            self.assertTrue(get_revision(source)['dirty'])
            git('commit', '-m', 'Edited source')
            self.assertFalse(get_revision(source)['dirty'])
            (root / 'new-source.puml').write_text('@startuml\n@enduml\n')
            self.assertTrue(get_revision(source)['dirty'])

    def test_no_repository_is_a_working_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'document.md'
            source.write_text('# Standalone document\n')
            self.assertEqual(get_revision(source)['label'], 'Working copy (unversioned)')


class GitHubLookupTests(unittest.TestCase):
    def test_pending_tag_lookup_fetches_release_by_id(self):
        github = GitHub()
        with patch.object(github, 'run', side_effect=[
            '{"databaseId": 42}', '{"draft": true, "target_commitish": "pending"}',
        ]) as run:
            self.assertTrue(github.release('owner/repo', 'build-pending')['draft'])
            self.assertEqual(run.call_args.args, ('api', 'repos/owner/repo/releases/42'))

    def test_missing_release_can_be_created(self):
        with patch.object(GitHub, 'run', side_effect=RuntimeError('release not found')):
            self.assertIsNone(GitHub().release('owner/repo', 'new-tag'))

    def test_lookup_failure_is_not_treated_as_missing(self):
        with patch.object(GitHub, 'run', side_effect=RuntimeError('Network unavailable')):
            with self.assertRaises(RuntimeError):
                GitHub().release('owner/repo', 'new-tag')

    def test_missing_tag_checks_reference_without_resolving_a_commit(self):
        github = GitHub()
        with patch.object(github, 'run', side_effect=RuntimeError('gh: Not Found (HTTP 404)')) as run:
            self.assertIsNone(github.tag_target('owner/repo', 'pending-tag'))
            run.assert_called_once_with('api', 'repos/owner/repo/git/ref/tags/pending-tag')

    def test_existing_annotated_tag_resolves_to_commit(self):
        github = GitHub()
        with patch.object(github, 'run', side_effect=[
            '{"object": {"type": "tag", "sha": "annotated-tag-object"}}',
            '{"sha": "' + COMMIT + '"}',
        ]):
            self.assertEqual(github.tag_target('owner/repo', 'existing-tag'), COMMIT)

    def test_reference_errors_are_not_treated_as_missing_tags(self):
        for message in ['HTTP 403', 'HTTP 422', 'Network unavailable']:
            with self.subTest(message=message):
                with patch.object(GitHub, 'run', side_effect=RuntimeError(message)):
                    with self.assertRaises(RuntimeError):
                        GitHub().tag_target('owner/repo', 'pending-tag')


class FakeGitHub:
    def __init__(self, digest, *, existing=None, latest=None, comparison='ahead', head=OTHER, fail_upload=False):
        self.digest = digest
        self.release_data = existing
        self.latest = latest
        self.comparison = comparison
        self.head = head
        self.fail_upload = fail_upload
        self.calls = []
        self.tag_commit = COMMIT

    def release(self, repo, tag):
        return self.release_data

    def tag_target(self, repo, tag):
        return self.tag_commit

    def api(self, path, optional=False):
        if '/releases/tags/' in path:
            return self.release_data
        if path.endswith('/releases/latest'):
            return self.latest
        if path.endswith('/commits/main'):
            return {'sha': self.head}
        if '/commits/' in path:
            return {'sha': self.tag_commit} if self.tag_commit else None
        if '/compare/' in path:
            return {'status': self.comparison}
        raise AssertionError(path)

    def run(self, *args):
        self.calls.append(args)
        operation = args[1]
        if operation == 'create':
            self.release_data = {'draft': True, 'prerelease': False, 'assets': [], 'tag_name': args[2], 'target_commitish': args[args.index('--target') + 1]}
        elif operation == 'upload':
            if self.fail_upload:
                raise RuntimeError('Upload failed')
            self.release_data['assets'] = [{'name': 'core-use-cases.pdf', 'state': 'uploaded', 'digest': 'sha256:' + self.digest}]
        elif operation == 'edit' and '--draft=false' in args:
            self.release_data['draft'] = False
        return ''


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.pdf = Path(self.directory.name) / 'core-use-cases.pdf'
        self.pdf.write_bytes(b'%PDF-test artifact')
        self.digest = hashlib.sha256(self.pdf.read_bytes()).hexdigest()
        self.data = revision_fields(COMMIT, TIMESTAMP, False)
        self.data['pdf_sha256'] = self.digest

    def test_upload_is_verified_before_publication(self):
        github = FakeGitHub(self.digest)
        tag = publish(github, 'owner/repo', self.pdf, self.data)
        self.assertEqual(tag, self.data['tag'])
        self.assertEqual([c[1] for c in github.calls], ['create', 'upload', 'edit'])
        self.assertIn('--draft', github.calls[0])
        self.assertIn('--target', github.calls[0])
        self.assertIn(COMMIT, github.calls[0])
        self.assertIn('--latest=true', github.calls[-1])

    def test_failed_upload_cannot_publish_or_replace_latest(self):
        github = FakeGitHub(self.digest, fail_upload=True)
        with self.assertRaises(RuntimeError):
            publish(github, 'owner/repo', self.pdf, self.data)
        self.assertEqual([c[1] for c in github.calls], ['create', 'upload'])
        self.assertTrue(github.release_data['draft'])

    def test_existing_draft_can_be_resumed(self):
        draft = {'draft': True, 'prerelease': False, 'assets': [], 'tag_name': self.data['tag']}
        github = FakeGitHub(self.digest, existing=draft)
        publish(github, 'owner/repo', self.pdf, self.data)
        self.assertEqual([c[1] for c in github.calls], ['upload', 'edit'])

    def test_new_draft_without_a_git_tag_can_be_published(self):
        github = FakeGitHub(self.digest)
        github.tag_commit = None
        publish(github, 'owner/repo', self.pdf, self.data)
        self.assertFalse(github.release_data['draft'])
        self.assertIn(COMMIT, github.calls[-1])

    def test_resume_draft_when_commit_endpoint_would_return_422(self):
        github = GitHub()
        draft = dict(draft=True, prerelease=False, target_commitish=COMMIT, assets=[])
        uploaded = dict(draft, assets=[dict(name=self.pdf.name, state='uploaded',
                                            digest='sha256:' + self.digest)])
        def cli(*args):
            if args[0] == 'api':
                if '/commits/' in args[1]:
                    raise RuntimeError(f'gh: No commit found for SHA: {self.data["tag"]} (HTTP 422)')
                if '/git/ref/tags/' in args[1] or args[1].endswith('/releases/latest'):
                    raise RuntimeError('gh: Not Found (HTTP 404)')
                self.fail(f'Unexpected API call: {args}')
            return ''
        with patch.object(github, 'release', side_effect=[draft, uploaded]), \
                patch.object(github, 'run', side_effect=cli) as run:
            self.assertEqual(publish(github, 'owner/repo', self.pdf, self.data), self.data['tag'])
        writes = [call.args for call in run.call_args_list if call.args[0] == 'release']
        self.assertEqual([args[1] for args in writes], ['upload', 'edit'])
        self.assertIn('--draft=false', writes[-1])

    def test_mismatched_remote_digest_leaves_release_draft(self):
        github = FakeGitHub('0' * 64)
        with self.assertRaises(ValueError):
            publish(github, 'owner/repo', self.pdf, self.data)
        self.assertTrue(github.release_data['draft'])
        self.assertFalse(any(c[1] == 'edit' for c in github.calls))

    def test_rerun_reuses_published_asset_without_overwriting(self):
        existing = {'draft': False, 'prerelease': False,
                    'assets': [{'name': self.pdf.name, 'state': 'uploaded'}],
                    'tag_name': self.data['tag']}
        github = FakeGitHub(self.digest, existing=existing, latest=existing)
        publish(github, 'owner/repo', self.pdf, self.data)
        self.assertEqual(github.calls, [])

    def test_late_older_build_does_not_replace_latest(self):
        github = FakeGitHub(self.digest, latest={'tag_name': 'newer-release'}, comparison='behind')
        publish(github, 'owner/repo', self.pdf, self.data)
        self.assertIn('--latest=false', github.calls[-1])

    def test_newer_source_can_advance_latest(self):
        github = FakeGitHub(self.digest, latest={'tag_name': 'older-release'})
        self.assertTrue(should_promote(github, 'owner/repo', COMMIT, self.data['tag']))

    def test_deliberate_main_rollback_can_be_latest(self):
        github = FakeGitHub(self.digest, latest={'tag_name': 'newer-release'}, comparison='behind', head=COMMIT)
        self.assertTrue(should_promote(github, 'owner/repo', COMMIT, self.data['tag']))

    def test_wrong_artifact_and_wrong_tag_are_rejected(self):
        bad = dict(self.data, pdf_sha256='0' * 64)
        github = FakeGitHub(self.digest)
        with self.assertRaises(ValueError):
            publish(github, 'owner/repo', self.pdf, bad)
        self.assertEqual(github.calls, [])
        github = FakeGitHub(self.digest)
        github.tag_commit = OTHER
        with self.assertRaises(ValueError):
            publish(github, 'owner/repo', self.pdf, self.data)
        self.assertFalse(any(c[1] == 'upload' for c in github.calls))


if __name__ == '__main__':
    unittest.main()
