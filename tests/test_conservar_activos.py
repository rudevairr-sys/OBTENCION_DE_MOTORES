import hashlib, json, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from conservar_activos import stage,verify,load_manifest,digest

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.src=self.root/'source';self.src.mkdir();self.dst=self.root/'stage'
        self.filename='go1.99.linux-amd64.tar.gz';self.data=b'fixture-only-not-real-go'
        (self.src/self.filename).write_bytes(self.data)
        self.m={'schema':'phoenix.asset-bundle/1','bundle_id':'go-fixture','ecosystem':'go','target':'linux-amd64','assets':[{'name':self.filename,'bytes':len(self.data),'sha256':hashlib.sha256(self.data).hexdigest(),'admission':'CANDIDATE','origin':'synthetic-test'}]}
        self.manifest=self.root/'manifest.json'; self.write()
    def write(self):
        self.manifest.write_text(json.dumps(self.m));self.h=digest(self.manifest)
    def st(self): return stage(self.manifest,self.h,self.src,self.dst)
    def test_roundtrip(self):
        self.st();self.assertEqual(verify(self.dst,self.h),self.m)
        self.assertEqual((self.dst/self.filename).read_bytes(),self.data)
        self.assertEqual(self.m['assets'][0]['admission'],'CANDIDATE')
    def test_corrupt_source(self):
        (self.src/self.filename).write_bytes(b'x'*len(self.data))
        with self.assertRaises(ValueError):self.st()
        self.assertFalse(self.dst.exists())
    def test_corrupt_readback(self):
        self.st();(self.dst/self.filename).write_bytes(b'x'*len(self.data))
        with self.assertRaises(ValueError):verify(self.dst,self.h)
    def test_wrong_manifest_pin(self):
        with self.assertRaises(ValueError):load_manifest(self.manifest,'0'*64)
    def test_no_overwrite(self):
        self.st()
        with self.assertRaises(FileExistsError):self.st()
        verify(self.dst,self.h)
    def test_missing(self):
        (self.src/self.filename).unlink()
        with self.assertRaises(ValueError):self.st()
    def test_path_escape(self):
        self.m['assets'][0]['name']='../escape';self.write()
        with self.assertRaises(ValueError):self.st()
    def test_duplicate(self):
        self.m['assets'].append(dict(self.m['assets'][0]));self.write()
        with self.assertRaises(ValueError):self.st()
    def test_extra(self):
        self.st();(self.dst/'unexpected').touch()
        with self.assertRaises(ValueError):verify(self.dst,self.h)
    def test_symlink(self):
        f=self.src/self.filename;f.unlink();f.symlink_to(self.manifest)
        with self.assertRaises(ValueError):self.st()
    def test_size_cap(self):
        self.m['assets'][0]['bytes']=2*1024**3;self.write()
        with self.assertRaises(ValueError):self.st()

if __name__=='__main__':unittest.main()
