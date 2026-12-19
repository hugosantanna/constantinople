"""Scope one generated cast to a temporary Chronicle review server."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from serve import MOUNTS, WORK


def cast_folder(value):
    folder = Path(value).resolve()
    base = (WORK / 'Characters').resolve()
    manifest = folder / 'manifest.json'
    if (not folder.is_relative_to(base) or not manifest.is_file()
            or manifest.resolve().parent != folder):
        raise argparse.ArgumentTypeError('Choose a generated cast under Work/Characters.')
    return folder


def cast_argument(parser):
    parser.add_argument('--library', type=cast_folder,
                        help='Use an alternate generated cast below Work/Characters for this test only.')


def capture_folder(value):
    folder = Path(value).resolve()
    if not folder.is_relative_to(WORK.resolve()):
        raise argparse.ArgumentTypeError('Choose a capture directory under Work.')
    return folder


def capture_argument(parser, default):
    parser.add_argument('--output', type=capture_folder, default=default,
                        help='Store this run’s captures in a separate directory under Work.')


@contextmanager
def trial_cast(folder):
    """Only change this process. Let the child HTTP server close before restoring."""
    if folder is None:
        yield
        return
    key = 'assets/characters/'
    previous = MOUNTS[key]
    MOUNTS[key] = cast_folder(folder)
    try:
        yield
    finally:
        MOUNTS[key] = previous
