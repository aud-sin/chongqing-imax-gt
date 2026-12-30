"""Blender 4.3.2. Arguments: R03 or R04, path to base without extension."""
import bpy,sys,math as m,csv,json,struct,collections
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ver,base=sys.argv[sys.argv.index('--')+1:]
fixed=ver=='R04'
sign=1 if fixed else -1
mesh=json.load(open('mesh.json'))
binary=Path(base+'.glb').read_bytes()
assert binary[:4]==b'glTF' and len(binary)==struct.unpack_from('<I',binary,8)[0]
g=json.loads(binary[20:20+struct.unpack_from('<I',binary,12)[0]])
assert all('uri' not in d for k in ['images','buffers'] for d in g[k])
print('TEST',ver,'GLB',len(g['images']),len(g['buffers']),'embedded')
def camera_map():
 c={'House':((0,1.29,.87),(0,17,4.29),14.3),'Gallery':((0,24.05,10.2),(0,7,4.3),12.6),'Overview':((26,37,23),(0,9,6),16),'CrossAisle':((-9.24,10.5,1.92),(2,12,1.35),14),'Detail':((1.04,14.91,3.78),(.23,16.59,3.09),29),'Stairs':((6.46,9.92,1.82),(8,14,2.04),23)}
 for n,f in [('LastWide',16.2),('LastNormal',26)]:
  c[n]=((0,23.34,6.38),(0,0,7.85),f)
 for i,j,x,y,z in mesh['seats']:
  if (i,j) in [(3,3),(8,17),(9,17),(10,17),(11,19)]:c['R%02d_S%d'%(i,j)]=((sign*x,y,z),mesh['center'],16)
 return c
def fov(lens,asp):return [m.degrees(2*m.atan(18/(lens*t))) for t in (1,asp)]
def write(tag,rows):
 with open(ver+'_'+tag+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
camlist=[];rays=[];schedule=[];obstacles=[]
for ext in ['blend','glb']:
 path=str(Path(base+'.'+ext).resolve())
 if ext=='blend':bpy.ops.wm.open_mainfile(filepath=path)
 else:bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=path)
 bpy.context.view_layer.update();s=bpy.context.scene;O=s.objects
 print('TEST',ext,len(O),collections.Counter(o.type for o in O),'collections',len(bpy.data.collections),'materials',len(bpy.data.materials))
 assert sum(o.type=='CAMERA' for o in O)==13
 weave=O['Bowl | 11 tiers + brass nosings'].data
 assert weave.uv_layers and any(n.type=='TEX_IMAGE' and tuple(n.image.size)==(1024,1182) and n.image.packed_file for mat in weave.materials for n in mat.node_tree.nodes)
 print('TEST',ext,'packed weave/UV PASS')
 errors=[];hues=[];eyes={}
 for i,j,x,y,z in mesh['seats']:
  n='%02d_%02d'%(i,j);o=O['Seat_'+n];e=Vector((sign*x,y,z));eyes[n]=e
  errors.extend([(o.matrix_world.translation+Vector((0,0,1.15))-e).length,(Vector(o['eye_world'])-e).length])
  num=O['ID_'+n]
  assert (num.matrix_world.translation-e).length<.3
  hue=o.data.materials[1].name if 'Tangerine' in [a.name for a in o.data.materials] else 'Ink leather'
  hue='orange' if any(a.name=='Tangerine' for a in o.data.materials) else 'blue'
  hues.append(hue)
  if ext=='blend':schedule.append(dict(row=i,seat=j,viewer_right=-x,X=sign*x,Y=y,Z=z,colour=hue))
 assert max(errors)<1e-5 and len(eyes)==345 and sum(o.name.startswith('Seat_') for o in O)==345
 print('TEST',ext,'345 eyes max',max(errors),collections.Counter(hues),'front view left to right',sorted(range(1,29),key=lambda j:eyes['01_%02d'%j].x)[:4])
 for key,n in [('screen','Screen'),('active','Active_143')]:
  o=O[n];v=[o.matrix_world@p.co for p in o.data.vertices]
  ideal=[Vector((x,y+(.003 if key=='active' else 0),z)) for x,y,z in mesh[key]]
  err=max(min((a-b).length for b in B) for A,B in [(v,ideal),(ideal,v)] for a in A)
  print('TEST',ext,key,len(v),'max',err,'normal Y',min(p.normal.y for p in o.data.polygons));assert err<1e-5
 for n,(pos,aim,lens) in camera_map().items():
  o=O[n];p=o.matrix_world.translation;q=o.matrix_world.to_quaternion();a=(q@Vector((0,0,-1))).angle((Vector(aim)-Vector(pos)).normalized())
  delta=(q@Vector((0,0,-1))-(Vector(aim)-Vector(pos)).normalized()).length
  err=(p-Vector(pos)).length;asp=4/3 if n.startswith('Last') and fixed else 1.5
  hf,vf=fov(lens,asp);actual=fov(o.data.lens*36/o.data.sensor_width,asp)
  gl=next(c['perspective'] for c in g['cameras'] if c['name']==n)
  assert err<1e-5 and delta<1e-5 and abs(m.degrees(gl['yfov'])-vf)<.001 and abs(gl['aspectRatio']-asp)<1e-5
  camlist.append(dict(file=ext,name=n,x=p.x,y=p.y,z=p.z,position_error=err,dir_error=delta,lens_source=lens,lens_read=o.data.lens,sensor=o.data.sensor_width,aspect=asp,hfov=hf,vfov=vf,read_h=actual[0],read_v=actual[1]))
 print('TEST',ext,'cams MAX errors',max(a['position_error'] for a in camlist),max(a['dir_error'] for a in camlist),max(abs(a['read_h']-a['hfov']) for a in camlist))
 # World-space BVH in batches to avoid copying geometry per ray.
 verts=[];faces=[];names=[]
 for obj in O:
  if obj.type!='MESH':continue
  a=len(verts);world=obj.matrix_world;d=obj.data
  verts.extend(world@v.co for v in d.vertices)
  faces.extend(tuple(a+i for i in f.vertices) for f in d.loop_triangles)
  names.extend([obj.name]*len(d.loop_triangles))
 tree=BVHTree.FromPolygons(verts,faces,all_triangles=True);del verts,faces
 print('TEST',ext,'BVH',len(names),flush=True)
 # 49 x 9 grid, 0.1% inside edges, plus exact center.
 count=collections.Counter();seats=collections.Counter()
 for n,e in eyes.items():
  bad=collections.Counter();bot=[];edge=[];center=''
  for i in range(-24,25):
   x=.998*11.30558*i/24;R=58.3275;y=R-1.155-m.sqrt(R*R-x*x)+.003
   for k in range(-4,5):
    pt=Vector((x,y,7.22+7.906*.998*k/4))
    loc,_,idx,dist=tree.ray_cast(e,(pt-e).normalized(),45)
    hit=names[idx] if idx!=None else 'miss'
    if not i and not k:center=hit
    if hit=='Active_143':continue
    if ext=="blend":
     # Sample a second ray 0.25 mm to the right to identify seam/precision misses.
     probe=pt+Vector((.00025,0,0))
     _,_,idx2,_=tree.ray_cast(e,(probe-e).normalized(),45)
     obstacles.append(dict(seat=n,ix=i,iz=k,obj=hit,hit_x=loc.x,hit_y=loc.y,hit_z=loc.z,nearby=names[idx2] if idx2!=None else "-"))
    count[hit.split('_')[0]]+=1;bad[hit]+=1
    if k==-4:bot.append(i)
    if abs(k)==4 or abs(i)==24:edge.append((i,k))
  assert center=='Active_143'
  seats[int(n[:2])]+=bool(bad)
  rays.append(dict(file=ext,row=n[:2],seat=n[-2:],center=center,blocked=sum(bad.values()),perimeter=len(edge),bottom_count=len(bot),bottom_center=int(0 in bot),corners=sum(abs(i)==24 and abs(k)==4 for i,k in edge),first_hits=json.dumps(bad)))
 print('TEST',ext,'blocked rays',count,'affected seats by row',seats,flush=True)
 del tree
write('cams',camlist);write('rays',rays);write('seats',schedule)

write('obstacles',obstacles)
