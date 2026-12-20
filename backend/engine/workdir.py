from contextlib import contextmanager
from uuid import uuid4
import shutil


@contextmanager
def scratch(parent):
    path = parent.resolve() / ("work_" + uuid4().hex)
    path.mkdir()
    try:
        yield path
    finally:
        shutil.rmtree(path)
