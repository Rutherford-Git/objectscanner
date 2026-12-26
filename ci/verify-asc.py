"""Verify the pinned CLI binary against its release checksum manifest."""
import hashlib
from pathlib import Path
import sys

binary, manifest = map(Path, sys.argv[1:])
checksums = {line.split()[-1].lstrip('*'): line.split()[0]
             for line in manifest.read_text().splitlines() if line.strip()}
actual = hashlib.sha256(binary.read_bytes()).hexdigest()
if checksums.get(binary.name) != actual:
    raise SystemExit('asc checksum verification failed')
print(f'Verified {binary.name}: {actual}')
