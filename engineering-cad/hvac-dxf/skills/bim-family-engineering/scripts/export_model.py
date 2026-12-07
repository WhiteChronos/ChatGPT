#!/usr/bin/env python3
"""STEP to metric OBJ or optional IFC4. RFA requires a genuine Revit host."""
import argparse, hashlib, json, math, os, tempfile
from pathlib import Path

def sha(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def prepare(step,tol):
 import cadquery as cq
 import numpy as np
 import trimesh
 if not math.isfinite(tol) or tol<=0: raise ValueError('positive finite tessellation tolerance required in mm')
 shapes=cq.importers.importStep(str(step),unit='MM').vals()
 solids=[s for sh in shapes for s in sh.Solids()]
 if not solids: raise ValueError('STEP has no solids; surface-only source needs separate review')
 meshes=[]; expected=[]
 for s in solids:
  if not s.isValid(): raise ValueError('invalid source BREP')
  v,f=s.tessellate(tol,0.1); mesh=trimesh.Trimesh(vertices=np.asarray([(x.x,x.y,x.z) for x in v])*0.001,faces=f,process=True)
  mesh.remove_unreferenced_vertices()
  if not len(mesh.faces) or not np.isfinite(mesh.vertices).all() or not mesh.is_watertight or not mesh.is_winding_consistent: raise ValueError('non-closed or inconsistent mesh; inspect STEP/tessellation')
  if mesh.volume<0: mesh.invert()
  if mesh.volume<=0: raise ValueError('mesh has no positive volume')
  b=s.BoundingBox(); expected.append([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]])
  meshes.append(mesh)
 expected=np.array(expected)*.001; bbox=np.array([expected[:,0,:].min(axis=0),expected[:,1,:].max(axis=0)])
 actual=np.array([np.min([m.bounds[0] for m in meshes],axis=0),np.max([m.bounds[1] for m in meshes],axis=0)])
 delta=float(np.max(np.abs(bbox-actual)))
 if delta>max(2*tol*.001,1e-6): raise ValueError(f'mesh envelope differs by {delta} m')
 return meshes,actual,delta

def ifc_export(out,meshes,meta):
 # IFC4 authoring via documented IfcOpenShell API. Optional; not a Revit family.
 import ifcopenshell
 import ifcopenshell.api as api
 import numpy as np
 run=api.run
 f=run('project.create_file',version='IFC4')
 project=run('root.create_entity',f,ifc_class='IfcProject',name='CAD component library')
 unit=run('unit.add_si_unit',f,unit_type='LENGTHUNIT');run('unit.assign_unit',f,units=[unit])
 context=run('context.add_context',f,context_type='Model')
 body=run('context.add_context',f,context_type='Model',context_identifier='Body',target_view='MODEL_VIEW',parent=context)
 site=run('root.create_entity',f,ifc_class='IfcSite',name='Library site')
 building=run('root.create_entity',f,ifc_class='IfcBuilding',name='Library building')
 level=run('root.create_entity',f,ifc_class='IfcBuildingStorey',name='Library')
 for parent,child in ((project,site),(site,building),(building,level)): run('aggregate.assign_object',f,products=[child],relating_object=parent)
 cls=meta.get('ifc_class')
 allowed={'IfcSensor','IfcActuator','IfcController','IfcUnitaryEquipment','IfcCoil','IfcFan','IfcDamper','IfcElectricDistributionBoard','IfcBuildingElementProxy'}
 if cls not in allowed: raise ValueError('IFC entity must be explicitly selected and justified in metadata')
 if not meta.get('ifc_class_basis'): raise ValueError('missing IFC classification basis')
 obj=run('root.create_entity',f,ifc_class=cls,name=meta['description'])
 run('geometry.edit_object_placement',f,product=obj,matrix=np.eye(4),is_si=True)
 rep=run('geometry.add_mesh_representation',f,context=body,vertices=[m.vertices.tolist() for m in meshes],faces=[m.faces.tolist() for m in meshes])
 run('geometry.assign_representation',f,product=obj,representation=rep)
 run('spatial.assign_container',f,products=[obj],relating_structure=level)
 pset=run('pset.add_pset',f,product=obj,name='Pset_ManufacturerTypeInformation')
 run('pset.edit_pset',f,pset=pset,properties={'Manufacturer':meta['manufacturer'],'ModelReference':meta['model']})
 pset=run('pset.add_pset',f,product=obj,name='WhiteChronos_Provenance')
 run('pset.edit_pset',f,pset=pset,properties={'LibraryId':meta['id'],'Revision':meta['revision'],'SourceClass':meta['source_class'],'STEP_SHA256':meta['step_sha256']})
 f.write(str(out)); check=ifcopenshell.open(str(out))
 if check.schema!='IFC4' or len(check.by_type(cls))!=1 or not check.by_type('IfcShapeRepresentation'): raise ValueError('IFC readback failed')
 # Readback geometry, not just extension/header.
 import ifcopenshell.geom
 settings=ifcopenshell.geom.settings(); shape=ifcopenshell.geom.create_shape(settings,check.by_type(cls)[0]); verts=np.asarray(shape.geometry.verts).reshape(-1,3)
 expected=np.array([np.min([m.bounds[0] for m in meshes],axis=0),np.max([m.bounds[1] for m in meshes],axis=0)])
 if not len(verts) or not np.allclose(np.array([verts.min(axis=0),verts.max(axis=0)]),expected,atol=1e-6,rtol=0): raise ValueError('IFC geometry bounds mismatch')

def export(step,out,meta,tol=.1):
 step=Path(step);out=Path(out);kind=out.suffix.lower()
 if kind not in {'.obj','.ifc'}: raise ValueError('only OBJ/IFC; RFA requires Revit family authoring')
 side=out.with_name(out.stem+'_'+kind[1:].upper()+'.json')
 if out.exists() or side.exists(): raise FileExistsError('output exists; preserve original')
 for k in ('id','revision','manufacturer','model','description','source_class','sources'):
  if k not in meta: raise ValueError('missing '+k)
 if meta['source_class'] not in {'CAD_FABRICANTE','RECONSTRUCAO_FICHA','REFERENCIA_PROJETO','TESTE'}: raise ValueError('blocked/unrecognized source')
 if meta['source_class']!='TESTE' and not meta['sources']: raise ValueError('source provenance required')
 if kind=='.ifc':
  try: import ifcopenshell
  except ImportError as e: raise RuntimeError('IFC BLOCKED: IfcOpenShell unavailable; no file created') from e
 if step.suffix.lower() not in {'.step','.stp'} or not step.is_file(): raise ValueError('existing STEP required')
 import numpy as np, trimesh
 meshes,bounds,delta=prepare(step,tol); meta={**meta,'step_sha256':sha(step)};out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
  temp=Path(tmp)/out.name
  if kind=='.obj':
   # Keep independent groups and vertices, avoid boolean fusion or coordinate remapping.
   with temp.open('w',encoding='ascii') as f:
    f.write('# units=m; axes=XYZ; source STEP; unitless format\n'); offset=1
    for i,m in enumerate(meshes):
     f.write(f'o PART_{i+1:03d}\n')
     for v in m.vertices: f.write('v %.12g %.12g %.12g\n'%tuple(v))
     for face in m.faces: f.write('f %d %d %d\n'%tuple(int(x)+offset for x in face))
     offset+=len(m.vertices)
   loaded=trimesh.load(temp,force='mesh',process=False)
   if not len(loaded.faces) or not np.allclose(loaded.bounds,bounds,atol=1e-9,rtol=0) or len(loaded.faces)!=sum(len(m.faces) for m in meshes): raise ValueError('OBJ readback mismatch')
  else: ifc_export(temp,meshes,meta)
  q={**meta,'format':kind[1:].upper(),'units':'m','axis_convention':'source XYZ; Z up when source uses Z up','mesh_tolerance_mm':tol,'bounds_m':bounds.tolist(),'extents_m':(bounds[1]-bounds[0]).tolist(),'envelope_deviation_m':delta,'solid_count':len(meshes),'triangle_count':sum(len(m.faces) for m in meshes),'output_sha256':sha(temp),'qa_status':'TESTE' if meta['source_class']=='TESTE' else 'PENDENTE','visual_status':'PENDENTE','connector_status':'NOT_AUTHORED','limitations':['Mesh derived from STEP; not parametric native family','Visual and source/connection approval separate','OBJ units are declared in sidecar; importer must use meters']}
  temp_side=Path(tmp)/side.name;temp_side.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
  # Exclusive creation protects prior revisions; roll back on partial copy failure.
  created=[]
  try:
   for src,dst in ((temp,out),(temp_side,side)):
    with dst.open('xb') as f: created.append(dst);f.write(src.read_bytes())
  except Exception:
   for p in created:p.unlink(missing_ok=True)
   raise
 return q

def main():
 p=argparse.ArgumentParser();p.add_argument('step',type=Path);p.add_argument('output',type=Path);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--tol-mm',type=float,default=.1);a=p.parse_args()
 try: print(json.dumps(export(a.step,a.output,json.loads(a.metadata.read_text(encoding='utf8')),a.tol_mm),ensure_ascii=False,indent=2));return 0
 except (ValueError,OSError,RuntimeError) as e: print('ERROR:',e);return 1
if __name__=='__main__': raise SystemExit(main())
