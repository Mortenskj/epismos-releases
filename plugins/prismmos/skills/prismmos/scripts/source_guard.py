#!/usr/bin/env python3
"""Read-only byte identity check. Not a signature, semantic judge, or host attestation."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
LOCK_NAME = 'payload-lock.json'
MAX_FILE = 4 * 1024 * 1024

def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('Duplicate lock key: ' + key)
        out[key] = value
    return out

def verify(root: Path = ROOT) -> dict:
    """Check only against the provided lock. Caller must establish trust in the lock."""
    root = Path(root)
    checked = 0
    errors = []
    try:
        if root.is_symlink() or not root.is_dir():
            raise ValueError('Input must be an ordinary directory')
        root = root.resolve(strict=True)
        lp = root / LOCK_NAME
        if lp.is_symlink() or not lp.is_file():
            raise ValueError('Missing or symlinked payload lock')
        if lp.stat().st_size > MAX_FILE:
            raise ValueError('Lock exceeds budget')
        lock = json.loads(lp.read_bytes().decode('utf-8'), object_pairs_hook=unique_object)
        if not isinstance(lock, dict) or lock.get('schema_version') != 1:
            raise ValueError('Unsupported lock schema')
        files = lock.get('files')
        if not isinstance(files, dict) or not files or len(files) > 1000:
            raise ValueError('Empty, invalid or oversized lock file set')
        for rel, expected in files.items():
            if (not isinstance(rel, str) or not rel or '\\' in rel or ':' in rel
                    or any(ord(c) < 32 for c in rel) or PurePosixPath(rel).is_absolute()
                    or any(p in ('', '.', '..') for p in rel.split('/')) or rel == LOCK_NAME):
                raise ValueError('Unsafe or self-referential lock path')
            if not isinstance(expected, str) or not re.fullmatch('[a-f0-9]{64}', expected):
                raise ValueError('Invalid SHA-256 value')
            p = root.joinpath(*rel.split('/'))
            if any(q.is_symlink() for q in [p, *p.parents] if q != root and q.is_relative_to(root)):
                errors.append(rel + ': symlink not permitted'); continue
            if not p.is_file():
                errors.append(rel + ': missing file'); continue
            if p.stat().st_size > MAX_FILE:
                errors.append(rel + ': file exceeds budget'); continue
            with p.open('rb') as handle:
                raw = handle.read(MAX_FILE + 1)
            if len(raw) > MAX_FILE or hashlib.sha256(raw).hexdigest() != expected:
                errors.append(rel + ': byte mismatch')
            checked += 1
        actual = {p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and '__pycache__' not in p.parts and p.name != LOCK_NAME}
        for rel in sorted(actual - set(files)):
            errors.append(rel + ': untracked file')
    except (ValueError, OSError, UnicodeError, RecursionError) as error:
        errors.append(str(error))
    return {'status': 'FAIL' if errors else 'PASS', 'scope': 'BYTE_IDENTITY_ONLY',
            'files_checked': checked, 'errors': errors,
            'native_load': 'NOT_RUN', 'semantic_acceptance': 'NOT_RUN'}

if __name__ == '__main__':
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result['status'] == 'PASS' else 2)
