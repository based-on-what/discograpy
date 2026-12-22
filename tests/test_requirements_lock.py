"""requirements.txt is the lock for requirements.in: they must not drift apart."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _pins(name: str) -> dict:
    pins = {}
    for line in (ROOT / name).read_text().splitlines():
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        package, sep, version = line.partition('==')
        assert sep, f"{name}: '{line}' is not pinned with =="
        # PEP 503 name normalization, plus trailing ".0" so 0.4.0 matches freeze's 0.4.
        pins[re.sub(r'[-_.]+', '-', package).lower()] = re.sub(r'(\.0)+$', '', version)
    return pins


def test_every_direct_dependency_is_locked_at_the_same_version():
    direct, locked = _pins('requirements.in'), _pins('requirements.txt')
    drift = {name: (version, locked.get(name)) for name, version in direct.items() if locked.get(name) != version}
    assert not drift, f"re-run python tools/lock_requirements.py; (in, lock) differ: {drift}"


def test_lock_pins_transitive_dependencies_too():
    assert len(_pins('requirements.txt')) > len(_pins('requirements.in'))
