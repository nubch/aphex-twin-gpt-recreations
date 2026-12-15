"""Retrieve the original CC0 samples for rebuilding the project."""
from pathlib import Path
from urllib.request import urlopen
import csv
import hashlib

root = Path(__file__).resolve().parent
bank = root / 'bank'
bank.mkdir(exist_ok=True)
with (root / 'recordings.tsv').open() as f:
    for row in csv.DictReader(f, delimiter='\t'):
        path = bank / row['File']
        data = path.read_bytes() if path.exists() else urlopen(row['Original URL'], timeout=60).read()
        if hashlib.sha256(data).hexdigest() != row['SHA256']:
            raise ValueError(path)
        if not path.exists():
            path.write_bytes(data)
        print('Verified', path.name)
