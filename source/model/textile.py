from PIL import Image,ImageDraw
import random,math
random.seed(53)
im=Image.new('RGB',(1024,1182));d=ImageDraw.Draw(im)
for x in range(1024):
 b=random.gauss(0,4)
 for y in range(1182):
  a=round(b+random.gauss(0,10));im.putpixel((x,y),(46+a,79+a,121+a))
for i in range(-1,6):
 for j in range(-1,6):
  x=256*i;y=(j+.5*(i%2))*295.5
  def path(r):return [(x+r*math.cos(a*math.pi/3),y+r*math.sin(a*math.pi/3)) for a in range(7)]
  d.line(path(169),'#e2d8bc',6);d.line(path(136),'#e6ddc6',4)
  if (i%4+j%4)%3==0:
   d.line(path(103),'#192334',6)
   d.line(path(169)[1:4],'#c55232',7)
  else:
   for a in (0,2,4):
    u,v=path(169)[a];d.line((x,y,u,v),'#d5ceba',7)
   for a in (0,2,4):
    u,v=path(136)[a];w,h=path(136)[a+2]
    d.line([(x+.14*(u+w-2*x),y+.14*(v+h-2*y)),(u,v),path(136)[a+1],(w,h),(x+.14*(u+w-2*x),y+.14*(v+h-2*y))],'#e4d9c5',4)
im.save('Weave.jpg',quality=94)
