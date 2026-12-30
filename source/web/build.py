import json,struct,csv,zipfile,numpy as np,pathlib
P=pathlib.Path
# 从同一仓库的最终模型和座位表重新生成网页。
ROOT=P(__file__).resolve().parents[2]
g=(ROOT/'models/CQ-GT-R04-House.glb').read_bytes()
rows=list(csv.DictReader((ROOT/'data/R04_seats.csv').open()))
n=struct.unpack_from('<I',g,12)[0];j=json.loads(g[20:20+n]);data=g[28+n:]
def read(k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']]
 return np.frombuffer(data,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*(3 if a['type']=='VEC3' else 1))
seats=[];instances=[]
for o in j['nodes']:
 m=o.get('mesh')
 if m in (3,18,5,20):
  assert 'rotation' not in o
  x,h,b=o['translation'];scale=o.get('scale',[1,1,1])[1]
  instances.append([3 if m in (3,18) else 5,round(x,5),round(-b,6),round(h,4),round(scale,4),int(m in (18,20))])
  if m in (3,18):
   r,s=map(int,o['name'].split('_')[1:]);e=o['extras']['eye_world']
   a=next(a for a in rows if int(a['row'])==r and int(a['seat'])==s)
   assert np.allclose(e,[float(a[t]) for t in 'XYZ']) and np.allclose(e,[x,-b,h+1.15])
   seats.append([r,s,*e,int(m==18)])
assert len(seats)==345
meshes={}
for m in [0,2,3,5,41,42,43]:
 groups=[]
 for p in j['meshes'][m]['primitives']:
  mat=p['material']
  if mat==4:continue
  v=read(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
  if m==0:assert np.max(abs(v[:,1]+1.155-58.3275+np.sqrt(58.3275**2-v[:,0]**2)))<1e-4
  q=.043 if m in (3,5) else .001
  pts,inv=np.unique(np.round(v/q).astype(int),axis=0,return_inverse=True)
  if m in (3,5):
   pts=np.array([v[inv.flatten()==i].mean(0) for i in range(len(pts))])
  else:pts=pts*q
  f=inv.flatten()[read(p['indices'])].reshape(-1,3)
  a,b,c=pts[f].transpose(1,0,2);normal=np.cross(b-a,c-a);size=np.linalg.norm(normal,axis=1)
  ok=size>1e-7
  light=(normal[ok]/size[ok,None])@np.array([.25,-.53,.81])
  shade=np.rint(100+light*46).astype(int) if mat not in (11,12,17,19) else np.full(len(light),100)
  groups.append([mat,np.rint(pts*1000).astype(int).flatten().tolist(),np.column_stack([f[ok],shade]).flatten().tolist()])
 meshes[m]=groups
 if m not in (3,5):instances.insert(0,[m,0,0,0,1,0])
print([(m,sum(len(x[2])//4 for x in gr)) for m,gr in meshes.items()])
P('GT345.html').write_text((ROOT/'source/web/page.in').read_text().replace('__DATA__',json.dumps([sorted(seats),instances,meshes],separators=(',',':'))))
