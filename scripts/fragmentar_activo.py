#!/usr/bin/env python3
"""Split/join opaque assets with pinned SHA-256; no networking or execution."""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

SCHEMA = 'phoenix.asset-fragments/1'
MIB = 1024 * 1024
MAX_CHUNK = 64 * MIB
MAX_PARTS = 100000
MAX_MANIFEST = 32 * MIB
SHA = re.compile(r'[0-9a-f]{64}\Z')
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,199}\Z')


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Not a regular file: {path}')


def directory(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f'Not a regular directory: {path}')


def check_sha(value):
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise ValueError('Invalid SHA-256')
    return value


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def split(source, expected, out, chunk_bytes):
    regular(source)
    check_sha(expected)
    if not NAME.fullmatch(source.name):
        raise ValueError('Invalid asset filename')
    if type(chunk_bytes) is not int or not 1 <= chunk_bytes <= MAX_CHUNK:
        raise ValueError('Invalid chunk size')
    size = source.stat().st_size
    if not 0 < size <= chunk_bytes * MAX_PARTS:
        raise ValueError('Asset size or fragment count out of bounds')
    directory(out.parent)
    out.mkdir(exist_ok=False)
    try:
        h = hashlib.sha256()
        parts = []
        total = 0
        with source.open('rb') as f:
            for i, block in enumerate(iter(lambda: f.read(chunk_bytes), b'')):
                if i >= MAX_PARTS:
                    raise ValueError('Too many fragments')
                name = f'part-{i:06d}.bin'
                (out / name).write_bytes(block)
                parts.append({'name': name, 'bytes': len(block), 'sha256': sha256(block)})
                h.update(block)
                total += len(block)
        if total != size or h.hexdigest() != expected:
            raise ValueError('Original SHA-256 or size mismatch')
        m = {'schema': SCHEMA, 'name': source.name, 'bytes': total,
             'sha256': expected, 'chunk_bytes': chunk_bytes, 'parts': parts}
        raw = (json.dumps(m, sort_keys=True, indent=2) + '\n').encode('utf-8')
        if len(raw) > MAX_MANIFEST:
            raise ValueError('Manifest too large')
        (out / 'MANIFEST.json').write_bytes(raw)
        # Verify the staged parts, not just the input buffers.
        read_parts(out, sha256(raw))
        return {'status': 'INTEGRITY_VERIFIED_LOCAL', 'manifest_sha256': sha256(raw),
                'parts': len(parts), 'bytes': total, 'sha256': expected,
                'remote_persistence': 'NOT_CHECKED'}
    except BaseException:
        shutil.rmtree(out)
        raise


def load_manifest(folder, expected):
    directory(folder)
    check_sha(expected)
    path = folder / 'MANIFEST.json'
    regular(path)
    if path.stat().st_size > MAX_MANIFEST:
        raise ValueError('Manifest too large')
    raw = path.read_bytes()
    if sha256(raw) != expected:
        raise ValueError('Manifest hash mismatch')
    m = json.loads(raw)
    if not isinstance(m, dict) or m.get('schema') != SCHEMA:
        raise ValueError('Invalid manifest schema')
    if not isinstance(m.get('name'), str) or not NAME.fullmatch(m['name']):
        raise ValueError('Invalid asset name')
    check_sha(m.get('sha256'))
    size, chunk, parts = m.get('bytes'), m.get('chunk_bytes'), m.get('parts')
    if type(size) is not int or type(chunk) is not int or not 1 <= chunk <= MAX_CHUNK or not 0 < size <= chunk * MAX_PARTS:
        raise ValueError('Invalid total or chunk size')
    if not isinstance(parts, list) or not 1 <= len(parts) <= MAX_PARTS or len(parts) != (size + chunk - 1) // chunk:
        raise ValueError('Invalid number of fragments')
    for i, p in enumerate(parts):
        if not isinstance(p, dict) or p.get('name') != f'part-{i:06d}.bin':
            raise ValueError('Invalid fragment name/order')
        expected_size = min(chunk, size - i * chunk)
        if type(p.get('bytes')) is not int or p['bytes'] != expected_size:
            raise ValueError('Invalid fragment size')
        check_sha(p.get('sha256'))
    if {p.name for p in folder.iterdir()} != {'MANIFEST.json', *(p['name'] for p in parts)}:
        raise ValueError('Missing or unexpected file')
    return m


def read_parts(folder, expected, dest=None):
    m = load_manifest(folder, expected)
    h = hashlib.sha256()
    total = 0
    for p in m['parts']:
        path = folder / p['name']
        regular(path)
        if path.stat().st_size != p['bytes']:
            raise ValueError(f'Fragment size mismatch: {path.name}')
        with path.open('rb') as f:
            data = f.read(p['bytes'] + 1)
        if len(data) != p['bytes'] or sha256(data) != p['sha256']:
            raise ValueError(f'Fragment SHA-256 mismatch: {path.name}')
        h.update(data)
        total += len(data)
        if dest is not None:
            dest.write(data)
    if total != m['bytes'] or h.hexdigest() != m['sha256']:
        raise ValueError('Reconstructed original hash mismatch')
    return {'status': 'INTEGRITY_VERIFIED_LOCAL', 'parts': len(m['parts']),
            'manifest_sha256': expected, 'sha256': h.hexdigest(), 'bytes': total,
            'remote_persistence': 'NOT_CHECKED'}


def join(folder, expected, out):
    directory(out.parent)
    # Exclusive creation; never overwrite. Delete only our own incomplete output.
    f = out.open('xb')
    try:
        with f:
            result = read_parts(folder, expected, f)
        # Read back actual output bytes from disk.
        with out.open('rb') as f:
            h = hashlib.sha256()
            for block in iter(lambda: f.read(MIB), b''):
                h.update(block)
        if out.stat().st_size != result['bytes'] or h.hexdigest() != result['sha256']:
            raise ValueError('Output readback mismatch')
        return result
    except BaseException:
        out.unlink()
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    s = sub.add_parser('split'); s.add_argument('source', type=Path)
    s.add_argument('--sha256', required=True); s.add_argument('--out', type=Path, required=True)
    s.add_argument('--chunk-mib', type=int, default=16)
    j = sub.add_parser('join'); j.add_argument('folder', type=Path)
    j.add_argument('--manifest-sha256', required=True); j.add_argument('--out', type=Path, required=True)
    v = sub.add_parser('verify'); v.add_argument('folder', type=Path)
    v.add_argument('--manifest-sha256', required=True)
    a = p.parse_args()
    try:
        if a.command == 'split': result = split(a.source, a.sha256, a.out, a.chunk_mib * MIB)
        elif a.command == 'join': result = join(a.folder, a.manifest_sha256, a.out)
        else: result = read_parts(a.folder, a.manifest_sha256)
        print(json.dumps(result, sort_keys=True)); return 0
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(f'BLOCKED: {e}', file=sys.stderr); return 1


if __name__ == '__main__':
    sys.exit(main())
