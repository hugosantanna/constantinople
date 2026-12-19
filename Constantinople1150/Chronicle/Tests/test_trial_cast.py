"""The trial cast is confined to a single test server, even if its walk fails."""
import argparse
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
import trial_cast as trial


class TrialCast(unittest.TestCase):
    def test_library_scope(self):
        with tempfile.TemporaryDirectory() as path, patch.object(trial, 'WORK', Path(path)):
            candidate = Path(path) / 'Characters' / 'Versions' / 'Trial'
            candidate.mkdir(parents=True)
            with self.assertRaises(argparse.ArgumentTypeError):
                trial.cast_folder(candidate)
            for folder in [Path(path), candidate]:
                (folder / 'manifest.json').write_text('{}')
            with self.assertRaises(argparse.ArgumentTypeError):
                trial.cast_folder(candidate / '..' / '..' / '..')
            parser = argparse.ArgumentParser()
            trial.cast_argument(parser)
            trial.capture_argument(parser, Path(path))
            output = Path(path) / 'Review' / 'Trial'
            args = parser.parse_args(['--library', str(candidate), '--output', str(output)])
            self.assertEqual(args.output, output.resolve())
            self.assertFalse(output.exists())
            with self.assertRaises(argparse.ArgumentTypeError):
                trial.capture_folder(Path(path) / '..')
            key = 'assets/characters/'
            previous = trial.MOUNTS[key]
            with self.assertRaisesRegex(RuntimeError, 'camera'):
                with trial.trial_cast(args.library):
                    self.assertEqual(trial.MOUNTS[key], candidate.resolve())
                    with trial.trial_cast(None):
                        self.assertEqual(trial.MOUNTS[key], candidate.resolve())
                    raise RuntimeError('camera')
            self.assertEqual(trial.MOUNTS[key], previous)


if __name__ == '__main__':
    unittest.main()
