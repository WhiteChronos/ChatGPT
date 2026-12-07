import sys,tempfile,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from catalog import register,verify,find,restore
class TestCatalog(unittest.TestCase):
 def test_revision_hash_and_restore(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); root=p/'db'; src=p/'DEMO.step'; src.write_bytes(b'fixture')
   meta={'id':'DEMO','revision':'R01','manufacturer':'TESTE','model':'FIXTURE','description':'Synthetic','source_class':'TESTE','qa_status':'TESTE','sources':[]}
   r=register(root,meta,[src]); self.assertEqual(len(find(root,'fixture')),1); self.assertEqual(verify(root),[])
   self.assertEqual(register(root,meta,[src]),r)
   restore(root,'DEMO','R01',p/'out'); self.assertEqual((p/'out'/src.name).read_bytes(),b'fixture')
   src.write_bytes(b'changed')
   with self.assertRaises(ValueError): register(root,meta,[src])
   (root/r['files'][0]['path']).write_bytes(b'bad'); self.assertTrue(verify(root))
 def test_bad_meta_and_empty(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); src=p/'DEMO.step'; src.touch()
   with self.assertRaises(ValueError): register(p/'db',{'id':'../bad'},[src])
   meta={'id':'DEMO','revision':'R01','manufacturer':'TESTE','model':'FIXTURE','description':'Synthetic','source_class':'TESTE','qa_status':'TESTE','sources':[]}
   with self.assertRaises(ValueError): register(p/'db',meta,[src])
if __name__=='__main__': unittest.main()
