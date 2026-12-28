import re

import minesweeper


def test_version_format():
    assert re.fullmatch(r"\d+\.\d+", minesweeper.VERSION)
