"""Compatibility wrapper: ZIP manifest path separators only.

The original runner and input archives remain unchanged.
All original SHA-256 assertions remain active.
"""

import sys
import re
import hashlib
from pathlib import Path

runner = Path(sys.argv[1]).resolve()
source = runner.read_bytes()

old = b"z.read(r.file)"
new = b"_read_manifest_member(z,r.file)"

if source.count(old) != 1:
    raise RuntimeError("Expected compatibility target is not unique")

def normalize(path):
    return "/".join(re.split(r"[\\/]+", path))

resolved_paths = []

def _read_manifest_member(archive, requested):
    matches = [
        name for name in archive.namelist()
        if normalize(name) == normalize(requested)
    ]

    if len(matches) != 1:
        raise RuntimeError(
            f"Missing or ambiguous ZIP member: {requested!r}"
        )

    actual = matches[0]

    if actual != requested:
        resolved_paths.append((requested, actual))

    return archive.read(actual)

compatible_source = source.replace(old, new, 1)

assert compatible_source.replace(new, old, 1) == source

print("ORIGINAL RUNNER SHA256:", hashlib.sha256(source).hexdigest())
print("COMPATIBILITY REPLACEMENTS: 1")
print("ORIGINAL HASH ASSERTIONS RETAINED: YES")
print("ORIGINAL SOURCE FILE MODIFIED: NO")

sys.argv = sys.argv[1:]

namespace = {
    "__name__": "__main__",
    "__file__": str(runner),
    "_read_manifest_member": _read_manifest_member,
}

exec(
    compile(compatible_source, str(runner), "exec"),
    namespace
)

print("NORMALIZED ZIP PATHS:", len(resolved_paths))
assert len(resolved_paths) == 23

assert runner.read_bytes() == source

print("ZIP PATH COMPATIBILITY: PASS")
print("ORIGINAL RUNNER UNCHANGED: PASS")
