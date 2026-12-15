import random
random.seed(38)
r=random.randint
cream='#fbf8ef'; ink='#152e3c'; red='#e4482f'
with open('assets/tokyo.svg','w') as f:
 def p(s):print(s,file=f)
 def rect(x,y,w,h,c):p(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
 def path(d,c,s='none',w=1):p(f'<path d="{d}" fill="{c}" stroke="{s}" stroke-width="{w}"/>')
 def l(x,y,u,v,c,w=1):path(f'M{x} {y}L{u} {v}','none',c,w)
 p('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 660">
 <defs><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".67" numOctaves="3" stitchTiles="stitch"/></filter></defs>
 <circle cx="510" cy="291" r="211" fill="#f04b31"/>''')
 for x,y,k in [(283,191,160),(269,200,112),(637,257,206),(666,266,136),(130,282,259),(104,290,160),(560,347,214)]:
  p(f'<rect rx="4" x="{x}" y="{y}" width="{k}" height="6" fill="{cream}"/>')
 for x,y,size in [(242,148,1),(289,119,.72),(308,154,.53),(777,145,.8),(743,165,.55)]:
  p(f'<path transform="translate({x} {y}) scale({size})" fill="{ink}" d="M-19 -7Q-6 -7 0 0Q7 -6 20 -4Q5 -3 0 5Q-6 -3 -19 -7"/>')
 path('M0 438Q156 404 245 315L291 315Q354 378 514 420L514 520H0Z','#afbec0')
 path('M179 370L245 315L291 315L373 374L307 342L330 368L284 337L278 357L264 333L238 355L243 340Z',cream)
 for i in range(14):
  x=r(163,300);l(x,388,x+42,358,'#ced5d2',1)
 def city(y,a,b,c,shadow,win,step,start=0,end=870):
  x=start
  while x<end:
   w=r(a,b);h=y+r(-29,47)
   if x<120:h+=60
   if x>720:h-=r(5,90)
   rect(x+4,h-9,w//2,10,c);rect(x,h,w,675-h,c);rect(x+w*.72,h,w*.28,675-h,shadow)
   if r(0,1):rect(x+6,h-23,2,22,c)
   for yy in range(h+7,min(658,h+223),step):
    if w%2:rect(x+3,yy,int(w*.72)-6,step//3,win)
    else:
     for xx in range(x+4,x+int(w*.72)-4,step):
      if r(0,9)>1:rect(xx,yy,step//2,step//2,win)
   x+=w+r(0,6)
 city(435,17,38,'#bac9c9','#9eb3b8','#e8e8dc',9,20)
 city(473,28,56,'#7795a1','#627e8c','#b8c6c4',10,64)
 # observation tower
 p('<g transform="translate(548 0)">')
 rect(-1.5,18,3,43,ink)
 for y in range(44,145,12):rect(-3,y,6,12,red if y%24 else cream)
 for y in [58,76,104,114,122,132]:rect(-6,y,12,3,ink)
 def deck(y,w,h):
  path(f'M{-w} {y}h{2*w}l-5 {h}h{-2*w+10}Z',red)
  rect(-w,y+3,2*w,6,ink)
  for x in range(-w+2,w,5):rect(x,y+4,2,4,cream)
  rect(-w+3,y+h-5,2*w-6,5,ink)
 levels=[(135,6),(161,8),(188,10),(217,12),(247,15),(274,18),(303,21),(330,24),(364,29),(403,37),(443,48),(478,61),(514,79),(553,104),(600,141)]
 for i,((y,a),(v,b)) in enumerate(zip(levels,levels[1:])):
  col=cream if i in [2,3,6,7] else '#cc361f'
  for side in [1,-1]:
   x=side*a;u=side*b
   for j in range(2 if i<8 else 4):
    n=2 if i<8 else 4
    l(x*j/n,y,u*(j+1)/n,v,col,1.6 if i<8 else 2.7)
    l(x*(j+1)/n,y,u*j/n,v,col,1.6 if i<8 else 2.7)
   l(x,y,u,v,ink,4 if i<9 else 8);l(x,y,u,v,col,3 if i<9 else 6)
  rect(-a,y,a*2,3,col)
  if i>=8:rect(-a,y+4,a*2,2,ink)
 deck(137,16,22);deck(323,43,31)
 path('M-125 587Q0 397 125 587L125 640H-125Z','#78949c',ink,7)
 p('</g>')
 city(537,36,66,'#385768','#254254','#97adb1',11,0)
 city(599,41,81,'#1b384a','#142e3d','#668899',11,-15)
 # train
 p('<g transform="translate(0 623) skewY(-3)">')
 rect(0,0,860,13,ink);rect(0,3,860,2,'#648391')
 for x in range(5,860,120):rect(x,10,22,85,ink)
 for x in range(280,900,145):
  path(f'M{x} -4l9 -30h129l4 30Z',cream,ink,2)
  rect(x+3,-11,137,4,red)
  for j in range(8):rect(x+11+j*16,-28,12,12,ink)
  rect(x+13,-3,116,4,ink)
 p('</g>')
 p('<rect width="100%" height="100%" filter="url(#grain)" opacity=".12" style="mix-blend-mode:multiply"/></svg>')
