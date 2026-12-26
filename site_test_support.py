"""Build the archive reader for tests without replacing the public preview."""
from pathlib import Path
import tempfile

import build


def reader_fixture(register_cleanup):
    """Use real assets under a disposable root owned by the test suite."""
    source = Path(__file__).resolve().parent
    sandbox = tempfile.TemporaryDirectory(prefix=".dist-stage-reader-tests-", dir=source)
    register_cleanup(sandbox.cleanup)
    folder = build.guard_path(Path(sandbox.name), source)
    output = folder / "dist"
    output.mkdir()
    build.render_site(source, output)
    return output


class ReaderFixture:
    """Share one immutable reader build per test class."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.dist = reader_fixture(cls.addClassCleanup)
