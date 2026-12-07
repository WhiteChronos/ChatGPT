import sys,tempfile,unittest,json
from pathlib import Path
import cadquery as cq
import trimesh
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from export_model import export
class TestExport(unittest.TestCase):
 def test_obj_meters(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); step=p/'test.step'; cq.exporters.export(cq.Workplane('XY').box(100,60,40),str(step))
   md={'id':'TEST','revision':'R01','manufacturer':'TESTE','model':'FIXTURE','description':'Synthetic','source_class':'TESTE','sources':[]}
   out=p/'test.obj'; q=export(step,out,md,0.05); mesh=trimesh.load(out,force='mesh')
   self.assertTrue(mesh.is_watertight); self.assertTrue(all(abs(a-b)<1e-6 for a,b in zip(sorted(mesh.extents),[.04,.06,.1])))
   self.assertEqual(q['units'],'m'); self.assertTrue(out.with_name('test_OBJ.json').exists())
   with self.assertRaises(FileExistsError): export(step,out,md,0.05)
 def test_missing_ifc_backend(self):
  import importlib.util
  if importlib.util.find_spec('ifcopenshell') is not None: self.skipTest('backend installed')
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); out=p/'test.ifc'
   md={'id':'TEST','revision':'R01','manufacturer':'TESTE','model':'FIXTURE','description':'Synthetic','source_class':'TESTE','sources':[]}
   with self.assertRaisesRegex(RuntimeError,'IFC BLOCKED'): export(p/'no.step',out,md,.1)
   self.assertFalse(out.exists())
 def test_rfa_blocked(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); out=p/'test.rfa'
   with self.assertRaises(ValueError): export(p/'no.step',out,{},.1)
   self.assertFalse(out.exists())
if __name__=='__main__': unittest.main()
