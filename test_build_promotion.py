"""Transient Windows rename failures must not weaken recovery or isolation."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build


class PromotionTests(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.root = Path(space.name).resolve()
        self.source = self.root / 'stage'
        self.source.mkdir()
        (self.source / 'original').write_bytes(b'published')
        self.destination = self.root / 'dist'
        self.busy = PermissionError('busy')
        self.busy.winerror = 5

    def move(self):
        build._move_tree(self.source, self.destination, self.root)

    def test_transient_win32_access_denied(self):
        real_move = Path.rename
        calls = []

        def release(path, target):
            calls.append(path)
            if len(calls) == 1:
                raise self.busy
            return real_move(path, target)

        with patch.object(Path, 'rename', release), patch('build.time.sleep') as wait:
            self.move()
        self.assertEqual(len(calls), 2)
        wait.assert_called_once()
        self.assertEqual((self.destination / 'original').read_bytes(), b'published')

    def test_permanent_failure_is_bounded(self):
        with patch.object(Path, 'rename', side_effect=self.busy) as rename, patch('build.time.sleep'):
            with self.assertRaises(PermissionError):
                self.move()
            self.assertEqual(rename.call_count, 5)
        self.assertTrue(self.source.is_dir())

    def test_collision_during_wait_never_overwritten(self):
        with patch.object(Path, 'rename', side_effect=self.busy) as rename, \
                patch('build.time.sleep', side_effect=lambda _: self.destination.mkdir()):
            with self.assertRaises(FileExistsError):
                self.move()
            rename.assert_called_once()
        self.assertTrue(self.source.is_dir())
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_unrelated_permissions_are_not_retried(self):
        with patch.object(Path, 'rename', side_effect=PermissionError('forbidden')), \
                patch('build.time.sleep') as wait:
            with self.assertRaises(PermissionError):
                self.move()
            wait.assert_not_called()
