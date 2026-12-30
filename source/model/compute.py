"""Independent audit. Python 3 + NumPy. Run from an empty output directory."""
import math as m, numpy as np, csv,json,sys
from pathlib import Path
from collections import defaultdict
def save(name,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader()
  for q in rows:w.writerow({k:round(float(v),8) if isinstance(v,(float,np.floating)) else v for k,v in q.items()})
def arc(w,d):
 if not d:return w
 r=w*w/(8*d)+d/2
 return 2*r*m.asin(w/(2*r))
def solve():
 a,b=0,4
 for i in range(52):
  x=(a+b)/2
  if arc(23.1,x)>23.31:b=x
  else:a=x
 return x
D=solve()
# seat chart, right to left as seen by the viewer. Seat count and inferred empty slot count.
layout=[[28],[30]]+[[2,-2,24,-2,2]]*3+[[5,-2,24,-2,5]]*5+[[30,-5,3]]
Y=[8.91,10.21,12.51,13.86,15.21,16.56,17.91,19.26,20.66,22.06,23.46]
Z=[1.15,1.51,2.04,2.59,3.14,3.69,4.24,4.79,5.32,5.85,6.38]
seats=[]
for i,blocks in enumerate(layout):
 slot=(sum(map(abs,blocks))-1)/2;j=0
 for n in blocks:
  if n<0:slot+=n
  for k in range(n):
   j+=1;seats.append([i+1,j,.61*slot,Y[i]-(1.25*(slot/14)**2 if i<2 else 0),Z[i]]);slot-=1
assert len(seats)==345
r,j,x,y,z=np.array(seats).T
configs=[{},dict(d=D),dict(d=0,stretch=None,b=0),dict(stretch=0),dict(stretch=3),dict(d=D,stretch=0),dict(d=D,stretch=3),dict(shift=1.155),dict(tilt=2),dict(dz=-.08),dict(W=23),dict(unroll=True),dict(d=0)]
def surface(d=1.155,W=23.1,stretch=2,b=.05,shift=0,tilt=0,dz=0,unroll=False):
 H=16.1 if stretch is None else 15.6*(1+stretch/100)
 radius=W*W/(8*d)+d/2 if d else 1e30
 a=m.radians(tilt);ca,sa=m.cos(a),m.sin(a)
 def point(u,v):
  t=2*radius*m.sin(.5*m.asin(u/radius))**2
  return np.array([u,shift+(t-d)*ca+v*sa,7.22+dz+v*ca-t*sa])
 def frame(ar):
  cap=W-2*b
  if unroll:cap=2*radius*m.asin(cap/2/radius)
  h=min(H-2*b,cap/ar);w=h*ar
  if unroll:w=2*radius*m.sin(w/2/radius)
  return w,h
 return point,frame,dict(W=W,H=H,d=d,arc=arc(W,d),tilt=tilt,Z_min=point(W/2,-H/2)[2],Z_max=point(0,H/2)[2],y_edge_top=point(W/2,H/2)[1])
def compute(point,w,h,dx=0,dy=0,dz=0):
 eyes=np.stack((x+dx,y+dy,z+dz),axis=1)
 L,R,B,T,C=[point(a,b)-eyes for a,b in [(-w/2,0),(w/2,0),(0,-h/2),(0,h/2),(0,0)]]
 def unit(q):return q/np.linalg.norm(q,axis=1)[:,None]
 def between(a,b):return np.degrees(np.arccos((unit(a)*unit(b)).sum(axis=1).clip(-1,1)))
 def az(q):return np.degrees(np.arctan2(q[:,0],-q[:,1]))
 def el(q):return np.degrees(np.arcsin(unit(q)[:,2]))
 # Intersect the vertical centreline with the eye-height plane.
 f=-B[:,2]/(T[:,2]-B[:,2]);ly=(eyes+B+(T-B)*f[:,None])[:,1]
 out=dict(x=x+dx,y=y+dy,z=z+dz,floor=z-1.15,left=az(L),right=az(R),H=az(R)-az(L),V=el(T)-el(B),top=el(T),bottom=el(B),center_up=el(C),center_yaw=az(C),H_ray=between(L,R),V_ray=between(T,B),level_fraction=f,hit=((f>=0)&(f<=1)).astype(int),level_y=ly,level_z=z+dz)
 # At every previous eye's y plane check the bottom-centre line.
 u=(eyes[None,:,1]-eyes[:,None,1])/B[:,None,1]
 g=(r[:,None]>r[None,:])&(u>0)&(np.abs(eyes[:,0,None]+u*B[:,None,0]-eyes[None,:,0])<.1)
 gap=eyes[:,2,None]+u*B[:,None,2]-eyes[None,:,2]-.12
 out['clear_m']=np.where(g,gap,np.inf).min(axis=1)
 return out
def run():
 allrows=[];cases=[];centres=[];envelopes=[];checks=defaultdict(float)
 for s,c in enumerate(configs):
  point,frame,props=surface(**c)
  for ar in [1.43,1.9,2.39]:
   w,h=frame(ar);cases.append(dict(scenario=s,ratio=ar,**props,active_chord=w,active_height=h))
   M=compute(point,w,h)
   for k,(row,num,X,Y0,Z0) in enumerate(seats):
    rec=dict(scenario=s,ratio=ar,row=row,seat=num,**{key:(v[k] if np.isfinite(v[k]) else '') for key,v in M.items()},active_chord=w,active_height=h,blender_X=-X)
    allrows.append(rec)
    if 0<X<.31:centres.append(rec)
   if s==0 and ar==1.43:
    def strip(a,b):return [point(a*i/96,t).tolist() for i in range(-48,49) for t in [-b/2,b/2]]
    mesh=dict(screen=strip(23.1,15.912),active=strip(w,h),center=point(0,0).tolist(),seats=[[i,n,-X,Y0,Z0] for i,n,X,Y0,Z0 in seats])
    Path('mesh.json').write_text(json.dumps(mesh))
   if s!=2:
    for shift in [-.75,0,.75]:
     for eye in [-.10,0,.10]:
      q=compute(point,w,h,dy=shift,dz=eye)
      for k in np.where((x>0)&(x<.31)&(r>=8))[0]:
       envelopes.append(dict(scenario=s,ratio=ar,row=int(r[k]),dy=shift,dz=eye,**{f:q[f][k] for f in ['H_ray','V_ray','center_up','level_fraction','clear_m']}))
 save('audit',allrows);save('centres',centres);save('cases',cases);save('stress',envelopes)
 print('n',len(allrows),'arc solution',D,'5% arc',arc(23.1,1.155))
 if len(sys.argv)>1:
  original=list(csv.DictReader(open(sys.argv[1])));assert len(original)==len(allrows)
  for a,b in zip(original,allrows):
   for key,v in a.items():
    if not v:assert b[key]=='';continue
    checks[key]=max(checks[key],abs(float(v)-b[key]))
  print('max errors',dict(checks));assert max(checks.values())<5.1e-7
 for rec in centres:
  if rec['scenario']==0 and (rec['ratio']==1.43 or rec['row']>=8):
   print(*[round(rec[k],5) if rec[k]!='' else '-' for k in 'ratio row seat H H_ray V_ray center_up level_fraction top bottom clear_m'.split()])
 for row in range(8,12):
  print('stress',row,[(key,round(min(v),3),round(max(v),3)) for key in ('H_ray','V_ray','center_up','level_fraction','clear_m') for v in [[a[key] for a in envelopes if a['row']==row and a['ratio']==1.43]]])
if __name__=='__main__':run()
