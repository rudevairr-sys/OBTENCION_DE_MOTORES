import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('fragmentar', Path(__file__).resolve().parents[1] / 'scripts/fragmentar_activo.py')
f = importlib.util.module_from_spec(spec); spec.loader.exec_module(f)


class Fragments(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.src = self.root / 'asset.zip'; self.src.write_bytes(bytes(range(256)) * 11)
        self.digest = hashlib.sha256(self.src.read_bytes()).hexdigest()
        self.folder = self.root / 'parts'; self.output = self.root / 'recovered.zip'
        self.pin = f.split(self.src, self.digest, self.folder, 333)['manifest_sha256']

    def edit(self, transform):
        p = self.folder / 'MANIFEST.json'; m = json.loads(p.read_bytes()); transform(m)
        p.write_text(json.dumps(m)); return f.sha256(p.read_bytes())

    def test_roundtrip(self):
        result = f.join(self.folder, self.pin, self.output)
        self.assertEqual(self.output.read_bytes(), self.src.read_bytes())
        self.assertEqual(result['remote_persistence'], 'NOT_CHECKED')

    def test_wrong_original(self):
        out = self.root / 'wrong'
        with self.assertRaises(ValueError): f.split(self.src, '0'*64, out, 333)
        self.assertFalse(out.exists())

    def test_corruption(self):
        p = self.folder / 'part-000000.bin'; p.write_bytes(b'X' * 333)
        with self.assertRaises(ValueError): f.join(self.folder, self.pin, self.output)
        self.assertFalse(self.output.exists())

    def test_missing(self):
        (self.folder / 'part-000000.bin').unlink()
        with self.assertRaises(ValueError): f.join(self.folder, self.pin, self.output)

    def test_extra(self):
        (self.folder / 'extra').touch()
        with self.assertRaises(ValueError): f.read_parts(self.folder, self.pin)

    def test_traversal(self):
        pin = self.edit(lambda m: m['parts'][0].update(name='../other'))
        with self.assertRaises(ValueError): f.read_parts(self.folder, pin)

    def test_reorder(self):
        pin = self.edit(lambda m: m['parts'].reverse())
        with self.assertRaises(ValueError): f.read_parts(self.folder, pin)

    def test_manifest_pin(self):
        with self.assertRaises(ValueError): f.read_parts(self.folder, '0'*64)

    def test_symlink(self):
        p = self.folder / 'part-000000.bin'; p.unlink(); p.symlink_to(self.src)
        with self.assertRaises(ValueError): f.read_parts(self.folder, self.pin)

    def test_no_overwrite(self):
        self.output.write_bytes(b'keep')
        with self.assertRaises(FileExistsError): f.join(self.folder, self.pin, self.output)
        self.assertEqual(self.output.read_bytes(), b'keep')
        with self.assertRaises(FileExistsError): f.split(self.src, self.digest, self.folder, 333)

    def test_whole_hash(self):
        pin = self.edit(lambda m: m.update(sha256='0'*64))
        with self.assertRaises(ValueError): f.join(self.folder, pin, self.output)
        self.assertFalse(self.output.exists())


if __name__ == '__main__': unittest.main()
