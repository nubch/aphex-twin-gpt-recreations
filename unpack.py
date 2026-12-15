"""Reassemble and verify the Renoise songs. Python 3, no dependencies."""
from pathlib import Path
import hashlib
from zipfile import ZipFile

root = Path(__file__).resolve().parent
for row in (root / 'SHA256SUMS').read_text().splitlines():
    digest, filename = row.split()
    dest = root / filename
    dest.parent.mkdir(exist_ok=True)
    parts = sorted((root / 'data').glob(dest.name + '.*'))
    song = b''.join(p.read_bytes() for p in parts)
    if hashlib.sha256(song).hexdigest() != digest:
        raise ValueError(f'Incomplete or corrupt download for {filename}')
    if dest.exists():
        if dest.read_bytes() != song:
            raise FileExistsError(f'Back up your edited copy of {filename} first')
    else:
        with dest.open('xb') as f:
            f.write(song)
    with ZipFile(dest) as z:
        if z.testzip() or 'Song.xml' not in z.namelist():
            raise ValueError(filename)
    print('Verified', filename)
