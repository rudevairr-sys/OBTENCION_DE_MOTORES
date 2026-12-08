#!/usr/bin/env python3
"""Conservacion local y verificacion de activos opacos. No red ni ejecucion de activos."""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

SCHEMA = 'phoenix.asset-bundle/1'
MAX_FILE = 2 * 1024**3
MAX_ASSETS = 999  # un asset adicional: MANIFEST.json
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,199}\Z')
SHA = re.compile(r'[0-9a-f]{64}\Z')


def digest(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'No es un archivo regular: {path}')


def load_manifest(path, expected):
    regular(path)
    if not SHA.fullmatch(expected) or digest(path) != expected:
        raise ValueError('SHA-256 del manifiesto no coincide con referencia fijada')
    m = json.loads(path.read_text(encoding='utf-8'))
    if m.get('schema') != SCHEMA or not isinstance(m.get('assets'), list):
        raise ValueError('Esquema de manifiesto incorrecto')
    for key in ('ecosystem', 'bundle_id', 'target'):
        if not isinstance(m.get(key), str) or not m[key].strip():
            raise ValueError(f'Falta {key}')
    if not 1 <= len(m['assets']) <= MAX_ASSETS:
        raise ValueError('Numero de activos fuera de limite')
    names = set()
    for a in m['assets']:
        n = a.get('name', '')
        if not isinstance(n, str) or not NAME.fullmatch(n) or n.casefold() in names | {'manifest.json'}:
            raise ValueError(f'Nombre invalido o duplicado: {n!r}')
        names.add(n.casefold())
        if type(a.get('bytes')) is not int or not 0 < a['bytes'] < MAX_FILE:
            raise ValueError(f'Tamano fuera de limite: {n}')
        if not isinstance(a.get('sha256'), str) or not SHA.fullmatch(a['sha256']):
            raise ValueError(f'Hash invalido: {n}')
        if a.get('admission') not in ('CANDIDATE', 'APPROVED_REFERENCE'):
            raise ValueError(f'Estado de admision invalido: {n}')
        if not isinstance(a.get('origin'), str) or not a['origin'].strip():
            raise ValueError(f'Falta procedencia: {n}')
    return m


def check_assets(m, directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f'Directorio no valido: {directory}')
    for a in m['assets']:
        path = directory / a['name']
        regular(path)
        if path.stat().st_size != a['bytes'] or digest(path) != a['sha256']:
            raise ValueError(f'Integridad incorrecta: {a["name"]}')


def verify(directory, expected):
    manifest = directory / 'MANIFEST.json'
    m = load_manifest(manifest, expected)
    check_assets(m, directory)
    if {p.name for p in directory.iterdir()} != {'MANIFEST.json', *(a['name'] for a in m['assets'])}:
        raise ValueError('Archivos adicionales o ausentes en el paquete')
    return m


def stage(manifest, expected, source, destination):
    m = load_manifest(manifest, expected)
    check_assets(m, source)
    # No sobrescribir una carpeta previa; tampoco eliminar fuentes.
    destination.mkdir(parents=False, exist_ok=False)
    try:
        shutil.copyfile(manifest, destination / 'MANIFEST.json')
        for a in m['assets']:
            shutil.copyfile(source / a['name'], destination / a['name'])
        verify(destination, expected)
    except BaseException:
        # Solo se elimina la carpeta nueva creada por esta operacion.
        shutil.rmtree(destination)
        raise
    return m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    s = sub.add_parser('stage'); s.add_argument('--manifest', type=Path, required=True)
    s.add_argument('--source', type=Path, required=True); s.add_argument('--destination', type=Path, required=True)
    s.add_argument('--manifest-sha256', required=True)
    v = sub.add_parser('verify'); v.add_argument('--directory', type=Path, required=True)
    v.add_argument('--manifest-sha256', required=True)
    args = p.parse_args()
    try:
        if args.command == 'stage':
            m = stage(args.manifest, args.manifest_sha256, args.source, args.destination)
        else:
            m = verify(args.directory, args.manifest_sha256)
        print(json.dumps({'status': 'INTEGRITY_VERIFIED_LOCAL', 'bundle_id': m['bundle_id'],
                          'assets': len(m['assets']), 'manifest_sha256': args.manifest_sha256,
                          'remote_persistence': 'NOT_CHECKED', 'admission_changed': False}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        print(f'BLOCKED: {e}', file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
