import re

import teif_checker


def test_version_is_semver():
    assert re.fullmatch(r"\d+\.\d+\.\d+", teif_checker.__version__)
