import os
os.environ['MPLCONFIGDIR']='/tmp/mpl-minicncz'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, FancyArrowPatch, Arc
from matplotlib.colors import to_rgb
import numpy as np
from pathlib import Path
out=Path(__file__).resolve().parent
NAVY='#143044'; FIX='#708998'; DARK='#435C6D'; BLUE='#2276A9'; MOV='#DB8D38'; TEAL='#498F80'; PURPLE='#786AB0'; GOLD='#D8AF4E'; RED='#B64B4C'; PAPER='#FAFCFD'; INK='#213847'
faces=[]
def shade(c,f):return tuple(np.clip(np.array(to_rgb(c))*f,0,1))
def box(p,s,c,a=1):
 x,y,z=p;X,Y,Z=np.array(p)+s;v=np.array([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]])
 for ids,f in [([0,1,5,4],.86),([1,2,6,5],.70),([4,5,6,7],1.09)]: faces.append((v[ids],shade(c,f),a))
def cyl(p,r,l,axis,c,a=1,n=36):
 p=np.array(p,float);u=np.zeros(3);u[axis]=1;v=np.zeros(3);v[(axis+1)%3]=1;w=np.cross(u,v)
 t=np.linspace(0,2*np.pi,n,endpoint=False)
 v0=np.array([p+r*(np.cos(k)*v+np.sin(k)*w) for k in t]);v1=v0+l*u
 for j in range(n):
  k=(j+1)%n;f=.68+.39*max(0,np.cos(t[j]-1.7));faces.append((np.array([v0[j],v0[k],v1[k],v1[j]]),shade(c,f),a))
 faces.append((v0,shade(c,.90),a));faces.append((v1,shade(c,.97),a))
# Fixed low bed
box((0,0,-18),(650,370,18),DARK)
for y in (16,310):box((12,y,0),(626,44,30),FIX)
for x in (12,594):box((x,60,0),(44,250,30),FIX)
box((25,60,24),(180,250,14),DARK)
# compact fixed head: two low saddles (shown as blocks and collars)
for x in (59,150):
 box((x,128,38),(33,114,111),FIX)
 cyl((x-2,185,180),46,37,0,DARK)
# fixed motor/spindle housing, coaxial cutter
cyl((30,185,180),33,159,0,FIX)
cyl((189,185,180),24,21,0,DARK)
cyl((210,185,180),10,14,0,FIX)
cyl((224,185,180),5,24,0,BLUE)
# fixed turning tool holder offset to side (mode interchangeable)
box((155,249,38),(42,39,112),FIX)
box((187,247,143),(40,38,21),DARK)
box((227,257,148),(24,9,10),GOLD)
# X rails and supporting bed
for y in (76,294):
 box((198,y-11,13),(430,22,17),FIX)
 box((198,y-5,30),(430,10,8),BLUE)
box((337,62,38),(244,250,19),MOV)
# Y transverse rails
for x in (353,561):
 box((x-11,72,57),(22,230,18),FIX)
 box((x-5,72,75),(10,230,8),BLUE)
box((342,107,83),(229,156,15),MOV)
# short Z lift, structural guides integrated
for y in (109,239):
 box((383,y,98),(122,25,48),PURPLE,.88)
 box((376,y+6,103),(7,13,38),BLUE)
box((342,115,126),(229,140,13),MOV)
# yaw base (vertical axis) and trunnion members
cyl((433,185,139),68,15,2,PURPLE)
for y in (110,242):
 box((363,y,154),(97,19,70),TEAL,.78)
# gimbal tilt pivots along transverse axis y
cyl((384,109,180),15,24,1,DARK)
cyl((384,236,180),15,27,1,DARK)
# head assembly on tilt pivots: workpiece-facing plate, spindle bearing housing, motor behind
cyl((348,185,180),57,16,0,TEAL)
cyl((364,185,180),37,56,0,FIX)
cyl((420,185,180),23,18,0,DARK)
cyl((438,185,180),32,82,0,BLUE)
cyl((520,185,180),29,8,0,DARK)
# rotating chuck and actual piece face left
cyl((310,185,180),29,38,0,DARK)
cyl((285,185,180),11,25,0,GOLD)
# main technical projection
def proj(v):
 x,y,z=v;return np.array([x+.43*y,z+.25*y])
fig=plt.figure(figsize=(16,10),facecolor=PAPER)
ax=fig.add_axes([.035,.33,.62,.47]);ax.axis('off');ax.set_aspect('equal');ax.set_xlim(-45,850);ax.set_ylim(-28,350)
for vs,c,a in sorted(faces,key=lambda d:(d[0].mean(axis=0)[1]-.43*d[0].mean(axis=0)[0]-.25*d[0].mean(axis=0)[2]),reverse=True):
 ax.add_patch(Polygon([proj(v) for v in vs],closed=True,facecolor=c,edgecolor=INK,linewidth=.37,alpha=a))
def bullet(n,p,off):
 q=proj(p);e=q+np.array(off);ax.plot([q[0],e[0]],[q[1],e[1]],color=NAVY,lw=.9,zorder=22);ax.add_patch(Circle(e,11,facecolor='white',edgecolor=NAVY,lw=1.3,zorder=23));ax.text(*e,str(n),ha='center',va='center',fontsize=10,color=NAVY,fontweight='bold',zorder=24)
for n,p,o in [(1,(110,185,211),(-60,45)),(2,(241,185,180),(-5,62)),(3,(310,185,180),(0,-55)),(4,(355,185,230),(-25,40)),(5,(482,185,210),(50,48)),(6,(390,122,200),(30,-28)),(7,(456,107,101),(72,-32)),(8,(500,76,30),(35,-25))]:bullet(n,p,o)
ax.set_title('A  ·  Vue 3D : broche fixe et mandrin motorisé face à face',loc='left',fontsize=14,color=NAVY,fontweight='bold')
# orthographic kinematic side neutral and tilted profiles
def drawmodule(ax,c,ang):
 # 2D x-z profile, faces on left; rotation of assembly about reference pivot
 x,z=c;R=np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]])
 def rbox(x0,z0,w,h,color):
  v=np.array([[x0,z0],[x0+w,z0],[x0+w,z0+h],[x0,z0+h]])
  ax.add_patch(Polygon(v@R.T+[x,z],closed=True,facecolor=color,edgecolor=INK,lw=.8))
 rbox(-25,-43,12,86,TEAL)
 rbox(-55,-23,30,46,DARK)
 rbox(-75,-8,20,16,GOLD)
 rbox(-13,-28,43,56,FIX)
 rbox(30,-23,64,46,BLUE)
 ax.add_patch(Circle((x,z),7,facecolor='white',edgecolor=INK,lw=1.2))
 for k in [-1,1]: ax.plot([x,x],[z+7*k,z+16*k],color=INK,lw=.7)
def profile(ax,ang,title):
 ax.axis('off');ax.set_aspect('equal');ax.set_xlim(0,390);ax.set_ylim(0,200)
 ax.add_patch(Rectangle((8,13),375,14,facecolor=DARK,edgecolor=INK))
 ax.add_patch(Rectangle((25,27),58,75,facecolor=FIX,edgecolor=INK))
 ax.add_patch(Rectangle((15,95),104,40,facecolor=FIX,edgecolor=INK))
 ax.add_patch(Rectangle((119,103),28,24,facecolor=DARK,edgecolor=INK))
 ax.add_patch(Rectangle((147,111),23,8,facecolor=BLUE,edgecolor=INK))
 ax.add_patch(Rectangle((202,27),166,10,facecolor=BLUE,edgecolor=INK))
 ax.add_patch(Rectangle((221,37),140,15,facecolor=MOV,edgecolor=INK))
 ax.add_patch(Rectangle((252,52),68,42,facecolor=PURPLE,edgecolor=INK))
 ax.add_patch(Rectangle((230,79),104,15,facecolor=MOV,edgecolor=INK))
 drawmodule(ax,(275,115),ang)
 ax.set_title(title,loc='left',fontsize=11,color=NAVY,fontweight='bold')
 if ang:
  ax.add_patch(Arc((275,115),90,90,theta1=0,theta2=29,color=TEAL,lw=1.4));ax.text(323,140,'A',color=TEAL,fontweight='bold',fontsize=11)
 else:
  ax.add_patch(FancyArrowPatch((196,20),(359,20),arrowstyle='<->',mutation_scale=12,color='white',lw=1.5))
  ax.text(274,6,'X longitudinal',ha='center',fontsize=9,color=BLUE)
ax=fig.add_axes([.66,.61,.31,.21]);profile(ax,0,'B  ·  Mandrin dans l’axe (position de référence)')
ax=fig.add_axes([.66,.335,.31,.22]);profile(ax,np.deg2rad(28),'C  ·  Mandrin et moteur inclinés ensemble')
# title
fig.text(.035,.946,'MINICNCZ  /  DEUX POUPÉES FACE À FACE',fontsize=24,fontweight='bold',color=NAVY)
fig.text(.035,.913,'Banc horizontal · aucune translation de la fraiseuse · plateau orientable motorisé',fontsize=13,color=FIX)
fig.text(.97,.949,'AVANT-PROJET',ha='right',fontsize=11,fontweight='bold',color=RED)
# motion groups
fig.text(.045,.278,'Côté fixe',fontsize=12,fontweight='bold',color=DARK)
fig.text(.045,.25,'1  Broche fixe horizontale    2  Fraise',fontsize=10,color=NAVY)
fig.text(.37,.278,'Côté pièce',fontsize=12,fontweight='bold',color=TEAL)
fig.text(.37,.25,'3  Mandrin    4  Plateau    5  Moteur C    6  Berceau (inclinaison A)',fontsize=10,color=NAVY)
fig.text(.37,.218,'7  Chariot Y + Z et orientation B    8  Guidages X',fontsize=10,color=NAVY)
# simplified action diagram
ax=fig.add_axes([.04,.086,.92,.105]);ax.axis('off');ax.set_xlim(0,16);ax.set_ylim(0,2)
steps=[('Base fixe',DARK),('Translation X',MOV),('Transverse Y',MOV),('Levage Z',PURPLE),('Pivot B',TEAL),('Inclinaison A',TEAL),('Rotation C',BLUE),('Pièce',GOLD)]
for i,(l,c) in enumerate(steps):
 x=i*1.98+.15
 ax.add_patch(Rectangle((x,.68),1.65,.76,facecolor=c,edgecolor=NAVY,lw=1))
 ax.text(x+.825,1.06,l,ha='center',va='center',fontsize=9,color='white' if c in (DARK,BLUE,TEAL,PURPLE) else NAVY,fontweight='bold')
 if i<len(steps)-1: ax.add_patch(FancyArrowPatch((x+1.68,1.06),(x+1.95,1.06),arrowstyle='->',mutation_scale=9,color=NAVY))
ax.text(.15,.16,'En tournage : moteur C entraîne la pièce et le barreau reste fixe sur la poupée gauche. Aucune rotation ni coupe avant qualification.',fontsize=9,color=NAVY)
fig.text(.045,.043,'DESSIN DE PRINCIPE — les courses, la géométrie des pivots, le maintien C et la retenue Z restent à valider. Pas un plan de fabrication.',fontsize=10,color=RED,fontweight='bold')
fig.savefig(out/'MiniCNCZ_face_a_face.png',dpi=180,facecolor=PAPER)
fig.savefig(out/'MiniCNCZ_face_a_face.svg',facecolor=PAPER)
