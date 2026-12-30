import bpy,bmesh,json,math,os,sys
from mathutils import Vector,Matrix
from math import pi,sin,cos
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
p=json.load(open('params.json'));s=json.load(open('mesh.json'))
def group(n):
 global C
 C=bpy.data.collections.new(n);S.collection.children.link(C)
def put(n,m,pos=(0,0,0)):
 o=bpy.data.objects.new(n,m);C.objects.link(o);o.location=pos;return o
def mat(n,c,e=0,metal=0,rough=.5):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 b=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*c,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*c,1)),('Emission Strength',e)]:b.inputs[k].default_value=v
 return m
blue=mat('Ink leather',(.054,.098,.19),rough=.4);orange=mat('Tangerine',(.91,.19,.022),rough=.39)
black=mat('Graphite',(.012,.016,.024));steel=mat('Gunmetal',(.038,.042,.052),0,.6,.29)
white=mat('Embroidery',(.78,.76,.67));gold=mat('Brass',(.54,.36,.15),0,.6)
V=[];F=[];M=[];A=[]
def poly(v,f,m,sm=False):
 k=len(V);V.extend(v)
 if m not in A:A.append(m)
 for q in f:F.append(tuple(k+i for i in q));M.append((A.index(m),sm))
def emit(n):
 d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);d.update()
 for m in A:d.materials.append(m)
 for t,(i,b) in zip(d.polygons,M):t.material_index=i;t.use_smooth=b
 V.clear();F.clear();M.clear();A.clear()
 return d
def finish(n):return put(n,emit(n))
def box(m,x,y,z,a,b,c,r=0,t=0):
 if r:
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:v.co=Vector((v.co.x*a,v.co.y*b,v.co.z*c))
  bmesh.ops.bevel(bm,geom=list(bm.edges),offset=r,segments=3,profile=.55,affect='EDGES')
  bm.verts.index_update()
  poly([(x+u,y+v*cos(t)+w*sin(t),z+w*cos(t)-v*sin(t)) for u,v,w in [j.co for j in bm.verts]],[[v.index for v in f.verts] for f in bm.faces],m,True);bm.free()
 else:poly([(x+i*a/2,y+j*b/2,z+l*c/2) for l in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def rod(m,a,b,r):
 a=Vector(a);b=Vector(b);q=(b-a).to_track_quat('Z','Y')
 poly([p+q@Vector((r*cos(i*pi/4),r*sin(i*pi/4),0)) for p in (a,b) for i in range(8)],[(i,(i+1)%8,8+(i+1)%8,i+8) for i in range(8)],m,True)
def logo(m,org,U,H):
 for q in [[(0,0),(0,1),(.21,1),(.21,0)],[(.34,0),(.34,1),(.65,1),(.94,.39),(1.23,1),(1.54,1),(1.54,0),(1.31,0),(1.31,.66),(1.02,0),(.86,0),(.57,.66),(.57,0)],[(1.61,0),(2.04,1),(2.36,1),(2.8,0),(2.53,0),(2.19,.79),(1.88,0)],[(1.88,.2),(1.93,.39),(2.46,.39),(2.52,.2)],[(2.78,0),(3.19,.52),(2.8,1),(3.11,1),(3.35,.69),(3.59,1),(3.9,1),(3.51,.52),(3.92,0),(3.61,0),(3.35,.34),(3.09,0)]]:
  poly([Vector(org)+Vector(U)*(u/3.92-.5)+Vector(H)*(h-.5) for u,h in q],[tuple(reversed(range(len(q))))],m)
group('01 | R04 installed simulation')
for key,n,m in [('screen','Screen',mat('Border',(.026,.03,.04))),('active','Active_143',mat('Pearl • blank',(.63,.69,.78),.57))]:
 poly(s[key],[(i,i+1,i+3,i+2) for i in range(0,192,2)],m);finish(n).location.y=.003 if key=='active' else 0
for sign in (-1,1):
 box(black,sign*11.59,0,7.22,.08,.12,16.1);box(black,0,0,7.22+sign*8.09,23.26,.12,.08)
finish('Frame_proxy')
chairs={}
for m in [blue,orange]:
 box(black,0,0,.22,.39,.43,.4,.025)
 box(m,0,.16,.76,.51,.16,.87,.069,.107)
 box(m,0,-.224,.425,.51,.644,.165,.076)
 box(m,0,.05,.666,.42,.135,.34,.066,.12)
 for i in range(4):box(m,(i-1.5)*.076,.082,.916,.084,.132,.277,.033,.12)
 for d in [-1,1]:
  box(m,.19*d,.043,.966,.122,.202,.451,.057,.15)
  rod(m,(d*.132,-.536,.459),(d*.132,-.495,.499),.002)
  rod(m,(d*.132,-.495,.507),(d*.132,.014,.507),.0015)
 box(m,0,-.024,1.113,.286,.18,.197,.078,.11)
 logo(white if m==blue else blue,(0,-.116,1.123),(.21,0,0),(0,.005,.045))
 box(m,0,.247,.91,.39,.047,.52,.021,.108)
 for d in [-1,1]:box(black,d*.214,.244,.9,.022,.024,.528,.01,.108)
 V[:]=[(x,y+.152,z) for x,y,z in V]
 chairs[m]=emit(m.name+' / seat')
 box(m,0,-.085,.379,.098,.725,.548,.043)
 box(m,0,-.012,.664,.099,.452,.089,.04)
 box(black,0,-.359,.624,.107,.2,.089,.027)
 for d in [-1,1]:
  box(steel,d*.048,-.374,.673,.012,.143,.02,.005)
  box(steel,0,-.374+d*.07,.673,.106,.012,.02,.005)
 box(black,0,-.258,.68,.108,.052,.036,.01)
 chairs[m.name]=emit(m.name+' / shared console')
rows={r:[q for q in s['seats'] if q[0]==r] for r in range(1,12)}
nums={}
thread=mat('Seat ID',(.99,.68,.17),.31)
for j in range(1,35):
 f=bpy.data.curves.new('Number %02d'%j,'FONT');f.body=str(j);f.size=.042;f.align_x='CENTER';f.align_y='CENTER'
 tmp=put('Font source',f);bpy.context.view_layer.update()
 nums[j]=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()));nums[j].materials.append(thread)
 C.objects.unlink(tmp)
for r,row in rows.items():
 group('Row %02d | seating'%r)
 for i,(_,j,x,y,z) in enumerate(row):
  k=round(abs(x)/.61+.5);m=orange if k in ({1} if r==1 else {1,2} if r==2 else {r,r+1} | ({r-6,r-5} if r>=6 else set())) else blue
  o=put('Seat_%02d_%02d'%(r,j),chairs[m],(x,y,z-p['eye']))
  o.scale.z=.969;o['eye_world']=[x,y,z];o['slot']=k
  num=put('ID_%02d_%02d'%(r,j),nums[j],(x+.19,y+.112,z-p['eye']+1.074))
  num.rotation_euler.x=pi/2-.15
  for d in [-1,1]:
   if d==-1 and i and x-row[i-1][2]<.7:continue
   yy=(y+row[i+1][3])/2 if d>0 and i+1<len(row) and row[i+1][2]-x<.7 else y
   put('Arm_%02d_%02d_%s'%(r,j,d),chairs[m.name],(x+.305*d,yy+.092,z-p['eye']))
group('02 | Optical stations')
def camera(n,pos,target,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_start=.045;o=put(n,d,pos)
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
for r in [3,8,9,10,11]:
 j={3:3,11:19}.get(r,17);camera('R%02d_S%d'%(r,j),rows[r][j-1][2:],s['center'],16)
camera('Overview',(26,37,23),(0,9,6),16)
S.camera=camera('House',(0,1.29,.87),(0,17,4.29),14.3)
if 'draft' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('../draft.blend'),compress=True);sys.exit()
group('03 | Terraces and aisles')
car=mat('Hex weave',(.07,.13,.25));nt=car.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('Weave.jpg'));tex.image.pack();nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
def textile(n):
 o=finish(n);d=o.data;uv=d.uv_layers.new()
 for i,l in enumerate(d.loops):
  x,y,z=d.vertices[l.vertex_index].co;uv.data[i].uv=(x/1.68,y/1.94+z*.15)
cyan=mat('Stair LEDs',(.012,.61,1),4);warm=mat('Light line',(1,.81,.62),3)
def deck(x1,x2,a,b,z):
 box(black,(x1+x2)/2,(a+b)/2,(z-1.24)/2,x2-x1,b-a,z+1.21)
 box(car,(x1+x2)/2,(a+b)/2,z-.015,x2-x1,b-a,.03)
def Y(r):return p['rear']-sum(p['pitch'][r-1:])
def Z(r):return sum(p['rise'][:r-1])
def bow(x):return p['frontBow']*(min(abs(x)/.61,14.5)/14)**2
deck(-12,12,-2,25,-1.15)
logo(mat('Gold inlay',(.95,.69,.22)),(0,3.64,-1.147),(-7,0,0),(0,-1.67,0))
for k in range(-15,15):
 x=(k+.5)*.61;a=Y(1)-.82-bow(x);b=a+1.3
 deck(x-.305,x+.305,a,b,0);deck(x-.305,x+.305,b,Y(3)-.82,.36)
 for j in range(4):
  u=x+(j-1.5)*.1525;v=Y(1)-.84-bow(u)
  rod(steel,(u,v,-1.15),(u,v,.76),.015)
  for h in (.76,.06):rod(steel,(u-.07625,Y(1)-.84-bow(u-.07625),h),(u+.07625,Y(1)-.84-bow(u+.07625),h),.026)
for r in range(3,12):
 a=Y(r)-.82;b=Y(r+1)-.82 if r<11 else 24.6
 deck(-7.32,7.32,a,b,Z(r))
 for d in [-1,1]:
  w=9.76 if r<6 else 11.92
  deck(*sorted((8.54*d,w*d)),a,b,Z(r))
  if r==11:deck(*sorted((7.32*d,8.54*d)),a+(.8 if d>0 else .32),b,Z(r))
def flight(x,w,a,b,h,H,N,num=0):
 for i in range(N):
  z=h+(H-h)*(i+1)/N;y=a+i*(b-a)/N
  deck(x-w/2,x+w/2,y,y+(b-a)/N,z)
  for j in range(4):box(gold,x,y+.009*j,z+.002,w,.007,.006)
  for j in range(21):box(cyan,x+(j-10)*w/22,y-.003,z-.039,.026,.009,.012)
  if num and i==N-1:
   box(steel,x,y-.009,z-.07,.155,.016,.118)
   for k,ch in enumerate(str(num)):
    for l in ['abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg'][int(ch)]:
     u,v,hor=[(0,1,1),(1,.5,0),(1,-.5,0),(0,-1,1),(-1,-.5,0),(-1,.5,0),(0,0,1)]['abcdefg'.index(l)]
     box(warm,x+.056*(k-(len(str(num))-1)/2)+u*.019,y-.019,z-.067+v*.039,.04 if hor else .006,.004,.006 if hor else .04)
for d in [-1,1]:
 flight(d*9.86,1.42,6.45,9.5,-1.15,.36,9)
 deck(*sorted([d*9.15,d*10.57]),9.5,11.69,.36)
 for j in range(4):
  y=6.45+j*3.05/3;z=-.99+j*1.35/3
  rod(steel,(10.55*d,y,z-.18),(10.55*d,y,z+.9),.029)
 for h in (.34,.62,.9):rod(steel,(10.55*d,6.45,-.99+h),(10.55*d,9.5,.36+h),.025)
 for r in range(3,12):
  b=Y(r)-.82;a=b-(Y(r)-Y(r-1) if r>3 else 1.09)
  if r==3:
   # the flight starts on the cross aisle
   a=b
   flight(d*7.93,1.22,a,a+.96,.36,Z(3),3,3)
   deck(*sorted([d*7.32,d*8.54]),a+.96,Y(4)-.82,Z(3))
  elif d<0 and r>=10:
   # The last row spans the viewer-right aisle. End steps before chair bases.
   start=b if r==10 else b-.48
   flight(d*7.93,1.22,start,start+.80,Z(r-1),Z(r),3,r)
   if r==10:deck(-8.54,-7.32,b+.80,b+.92,Z(10))
   continue
  else:flight(d*7.93,1.22,b,b+(.96 if r<11 else .8),Z(r-1),Z(r),3,r)
  if 3<r<11:deck(*sorted([d*7.32,d*8.54]),b+.96,Y(r+1)-.82,Z(r))
 for r in range(3,6):
  a=Y(r)-.82;box(gold,d*9.8,a+.675,Z(r)+.21,.099,1.35,1.22)
textile('Bowl | 11 tiers + brass nosings')
group('04 | Faceted acoustic walls')
copper=mat('Sienna',(.28,.115,.064));grey=mat('Taupe',(.16,.145,.15));indigo=mat('Indigo',(.023,.026,.075))
sign=mat('Cobalt channel letters',(.004,.149,1),4)
exit=mat('Egress',(.006,1,.26),3)
seam=mat('Reveal',(.062,.047,.04))
def light(n,pos,target,power,rgb,size,kind='AREA'):
 l=bpy.data.lights.new(n,kind);l.energy=power;l.color=rgb
 if kind=='AREA':l.shape='DISK';l.size=size
 else:l.shadow_soft_size=size
 o=put(n,l,pos);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for d in [-1,1]:
 box(copper,d*12.05,11.4,7.5,.24,26.6,17.6)
 def panel(m,x,q):
  poly([(x*d,y,z) for y,z in q],[list(range(len(q)))[::(-d)]],m)
 top=[(0,4.65),(10.9,4.65),(13,7.27),(15,7.27),(17.2,9.87),(24.6,9.87)]
 low=[(0,1.05),(6,1.05),(21.7,7.52),(24.6,7.52)]
 for q,x,m in [(top,11.91,grey),(low,11.89,black)]:
  panel(m,x,[(0,-1.2),(24.6,-1.2)]+q[::-1])
  for a,b in zip(q,q[1:]):rod(warm,(d*(x-.021),*a),(d*(x-.021),*b),.024)
 panel(indigo,11.91,[(0,6.51),(11.3,6.51),(14.3,11.52),(8.3,11.52),(7.6,10.16),(0,10.16)])
 for i in range(1,13):
  box(seam,d*11.902,2*i,8.5,.012,.011,14.1)
  box(seam,d*11.902,12.3,1.2*i,.012,24.6,.011)
 box(black,d*11.825,-.72,7.4,.45,1.46,17)
 box(black,d*11.84,3.9,.087,.15,1.93,2.46)
 for a in [-1,1]:
  box(steel,d*11.74,3.9+.457*a,.043,.065,.891,2.34)
  box(gold,d*11.68,3.9+.12*a,.01,.047,.048,.46)
 box(exit,d*11.72,3.9,1.56,.08,.44,.143)
 for i in range(11):
  logo(sign if i==10 else indigo,(d*(11.87-i*.022),7.52,7.48),(0,-d*7.32,0),(0,0,1.39))
 for y in (4.6,7,9):
  light('Halo',(d*11.3,y,8.17),(d*12,y,8.17),85,(.008,.075,1),1.7)
 for y in (1.4,13.2,22.9):
  if y==1.4:
   # Keep front speaker proxies outside the sight cone. Placement is illustrative.
   box(black,d*11.69,y,14.19,.42,1.32,1.64,.08)
   box(steel,d*11.45,y,14.14,.05,1.12,1.37)
   box(steel,d*11.69,y,15.25,.12,.15,.9)
   continue
  box(black,d*11.39,y,14.19,.97,1.32,1.64,.12)
  box(steel,d*10.89,y,14.14,.07,1.12,1.37)
  box(steel,d*11.42,y,15.25,.12,.15,.9)
 for y in (6,12,18,22):
  light('Wall wash',(9.2*d,y,15.26),(12*d,y,8),460,(1,.69,.47),3.25)
box(black,0,-1.78,7.53,24,.25,17.6)
box(copper,0,24.75,10.7,24,.29,11)
box(grey,0,24.55,6.77,24,.056,3.11)
for j in range(8):box(seam,0,24.51,6.06+j*1.27,24,.01,.013)
for j in range(-6,7): box(seam,1.84*j,24.51,10.77,.012,.012,10.32)
for x,w,h in [(.38,2.36,1.06),(-2.25,.65,.66),(7.94,1.85,2.36)]:
 z=10.56 if x<5 else 6.41
 box(black,x,24.47,z,w,.13,h);box(steel,x,24.39,z,w-.15,.05,h-.13)
 if x>5:box(exit,x,24.36,7.75,.38,.066,.136)
 else:
  for dx in (-.22,.22):box(black,x+w*dx,24.35,z,w*.45,.05,h*.82)
for x in range(-10,11,4):light('Booth wash',(x,22.76,15.32),(x,24.6,10),490,(1,.67,.39),2.45)
finish('Side panels | stepped cove + booth')
group('05 | House lighting')
box(black,0,11.5,15.94,24.2,27,.34)
bulb=mat('Downlight',(1,.85,.65),19)
for i in range(-4,5):
 for j in range(8):
  x=i*2.49;y=.85+j*3.19
  box(steel,x,y,15.725,.34,.34,.096)
  box(bulb,x,y,15.653,.151,.151,.05)
  if i%2==0 and j%2:
   light('House warm',(x,y,15.53),(x,y,0),1290,(1,.865,.74),3.4)
  if i%2 and j%2==0:
   for l in range(10):box(steel,x+1.17,y+l*.067,15.737,.71,.036,.085)
finish('Recessed grid + returns')
light('Screen bounce',(0,.58,7),(0,18,4),2450,(.62,.78,1),12)
light('Front fill',(0,7,9),(0,18,3),1800,(.79,.87,1),9)
for d in (-1,1):
 for y in (7.8,12,15,18,21):
  light('Blue guide',(d*(9.84 if y<10 else 7.93),y,.36+(y-9)*.38),(0,0,0),6,(.02,.38,1),.31,'POINT')
camera('LastWide',(0,23.34,6.38),(0,0,7.85),16.2)
camera('LastNormal',(0,23.34,6.38),(0,0,7.85),26)
camera('Gallery',(0,24.05,10.2),(0,7,4.3),12.6)
camera('CrossAisle',(-9.24,10.5,1.92),(2,12,1.35),14)
camera('Detail',(1.04,14.91,3.78),(.23,16.59,3.09),29)
camera('Stairs',(6.46,9.92,1.82),(8,14,2.04),23)
S.render.engine='CYCLES';S.cycles.samples=5;S.cycles.max_bounces=2;S.cycles.use_denoising=False
S.render.resolution_percentage=100;S.render.resolution_x=1200;S.render.resolution_y=800
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=bpy.data.worlds.new('Night');S.world.color=(.015,.018,.025)
S.use_nodes=True;nt=S.node_tree;nt.nodes.clear()
r=nt.nodes.new('CompositorNodeRLayers');g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.threshold=1.5;g.size=7
nt.links.new(r.outputs[0],g.inputs[0]);nt.links.new(g.outputs[0],nt.nodes.new('CompositorNodeComposite').inputs[0])
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.shading.color_type='MATERIAL';a.overlay.show_overlays=False
S.cycles.max_bounces=0
S.cycles.samples=32
for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
for l in bpy.data.lights:l.energy*=.102 if l.name.startswith(('House','Booth','Wall')) else .32
S.view_layers[0].use_pass_normal=True
S.view_layers[0].use_pass_diffuse_color=True
mix=nt.nodes.new('CompositorNodeMixRGB');mix.blend_type='ADD';mix.inputs[0].default_value=.52
nt.links.new(r.outputs['DiffCol'],mix.inputs[1]);nt.links.new(r.outputs['Normal'],mix.inputs[2])
bb=nt.nodes.new('CompositorNodeBilateralblur');bb.iterations=1;bb.sigma_color=.15;bb.sigma_space=3
nt.links.new(r.outputs[0],bb.inputs[0]);nt.links.new(mix.outputs[0],bb.inputs[1]);nt.links.new(bb.outputs[0],g.inputs[0])
name=sys.argv[-1]
for cam in bpy.data.cameras:
 cam["render_aspect"]="4:3" if cam.name.startswith("Last") else "3:2"
S["coordinates"]="At screen looking back +X is right. At seat looking forward -X is right."
S["screen"]="scenario 0, simulated. mesh.json is authoritative."
assert name=="CQ-GT-R04-House"
assert not any(os.path.exists(name+"."+ext) for ext in ("blend","glb"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(name+'.blend'),compress=True)
if name=='CQ-GT-R04-House':
 # glTF has no area source. Substitute softened point sources only in the export.
 for l in bpy.data.lights:
  if l.type=='AREA':
   energy=l.energy;l.type='POINT';l.energy=energy*1.2
 bpy.ops.export_scene.gltf(filepath=os.path.abspath(name+'.glb'),export_format='GLB',export_extras=True,export_cameras=True,export_lights=True)

 # Blender uses a single render aspect. Persist the 4:3 previews in glTF camera metadata.
 import struct
 from pathlib import Path
 fn=Path(name+'.glb');data=fn.read_bytes();size=struct.unpack_from('<I',data,12)[0]
 scene=json.loads(data[20:20+size])
 for c in scene['cameras']:
  if c['name'].startswith('Last'):
   p=c['perspective'];p['aspectRatio']=4/3
   p['yfov']=2*math.atan(13.5/bpy.data.cameras[c['name']].lens)
 raw=json.dumps(scene,separators=(',',':')).encode()
 raw+=b' '*((-len(raw))%4)
 body=struct.pack('<I',len(raw))+b'JSON'+raw+data[20+size:]
 fn.write_bytes(data[:8]+struct.pack('<I',12+len(body))+body)
