import bpy, math, os, sys, random
from mathutils import Vector, Matrix, Quaternion
from math import sin,cos,pi
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for d in bpy.data.actions: bpy.data.actions.remove(d)
scene=bpy.context.scene;scene.render.fps=30
sRGB=lambda v:(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4)
def material(name,col,r=.59,m=0,em=None):
    h=col.lstrip('#');c=tuple(sRGB(int(h[i:i+2],16)/255) for i in [0,2,4]);o=bpy.data.materials.new(name);o.use_nodes=True;o.diffuse_color=(*c,1);p=o.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
    if em:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
    return o
jade=material('01 | Lacquer · deep jade','235656',.38,.17);sea=material('02 | Lacquer · celadon','517e73',.42,.18);gold=material('03 | Brushed brass','b99858',.39,.40);old=material('04 | Patinated bronze','695435',.55,.32)
ink=material('05 | Charcoal woven cloth','283238',.88);cloth=material('06 | Mulberry wool','63353d',.89);thread=material('07 | Warm ivory stitching','e8c796',.79);hide=material('08 | Worn black leather','383034',.71);skin=material('09 | Skin · warm umber','b57b58',.69);hair=material('10 | Jet black hair','27272a',.59);dark=material('11 | Eyebrow and pigment','332828',.76);white=material('12 | Eye ivory','d3bb9e',.56);steel=material('13 | Hardened steel','9fbdb9',.27,.52);edge=material('14 | Honed edge','cce0d3',.27,.26);gem=material('15 | Jade inlay','72cfa4',.33,.16,.23)
parts=[]
def shape(name,v,f,mt,b=None,smooth=False):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);o.data.materials.append(mt)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    if b:
        if isinstance(b,str):o.vertex_groups.new(name=b).add(list(range(len(v))),1.0,'REPLACE')
        else:
            gs={n:o.vertex_groups.new(name=n) for n in {k for d in b for k in d}};
            for i,d in enumerate(b):
                for k,w in d.items():
                    if w>.00001:gs[k].add([i],w,'REPLACE')
        parts.append(o)
    return o

def loft(name,rings,mt,b,n=12,smooth=True,weighted=None):
    vs=[];fs=[]
    for row in rings:
        x,y,z,rx,ry=row
        for j in range(n):
            a=(j/n)*2*pi;vs.append((x+rx*cos(a),y+ry*sin(a),z))
    for i in range(len(rings)-1):
        for k in range(n):
            j=(k+1)%n;fs.append((i*n+k,i*n+j,(i+1)*n+j,(i+1)*n+k))
    fs.extend([tuple(reversed(range(n))),tuple((len(rings)-1)*n+j for j in range(n))]);weights=None
    if weighted:weights=[d for d in weighted for j in range(n)]
    return shape(name,vs,fs,mt,weights or b,smooth)

def move_verts(o,fn):
    for v in o.data.vertices:v.co=fn(v.co)
    o.data.update();return o

def segment(name,a,b,profile,mt,bone,n=12):
    a,b=Vector(a),Vector(b);ab=b-a;q=Vector((0,0,1)).rotation_difference(ab.normalized());o=loft(name,[(0,0,t*ab.length,wx,wy) for t,wx,wy in profile],mt,bone,n)
    return move_verts(o,lambda p:a+q@p)

def ell(name,c,r,mt,b,n=12,k=8):
    fs=[];vs=[(c[0],c[1],c[2]-r[2])]
    for i in range(1,k):
        d=pi*i/k;z=-cos(d);rr=sin(d)
        for j in range(n):
            a=j*2*pi/n;vs.append((c[0]+r[0]*rr*cos(a),c[1]+r[1]*rr*sin(a),c[2]+r[2]*z))
    vs.append((c[0],c[1],c[2]+r[2]));nv=len(vs)-1
    for j in range(n):
        jj=(j+1)%n;fs.extend([(0,1+jj,1+j),(nv,nv-n+j,nv-n+jj)])
    for i in range(k-2):
        for j in range(n):
            jj=(j+1)%n;v=1+i*n;fs.append((v+j,v+jj,v+n+jj,v+n+j))
    return shape(name,vs,fs,mt,b,True)

def patch(name,coords,mt,bone,depth=.012,bev=.008,normal=None):
    pts=[Vector(p) for p in coords];mid=sum(pts,Vector())/len(pts)
    n=Vector(normal) if normal else (pts[1]-pts[0]).cross(pts[2]-pts[1]).normalized();vs=[tuple(mid+(p-mid)*.84+n*bev) for p in pts]+[tuple(p) for p in pts]+[tuple(p-n*depth) for p in pts];k=len(pts);f=[tuple(range(k))];f += [(j,k+j,k+(j+1)%k,(j+1)%k) for j in range(k)]+[(k+j,2*k+j,2*k+(j+1)%k,k+(j+1)%k) for j in range(k)];f.append(tuple(reversed(range(2*k,3*k))));o=shape(name,vs,f,mt,bone);return o

def cord(name,pts,r,mt,b,n=6):
    f=[];vs=[];ps=[Vector(v) for v in pts]
    for i,p in enumerate(ps):
        d=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized();u=d.cross(Vector((0,1,0)))
        if u.length<.06:u=d.cross(Vector((1,0,0)))
        u.normalize();v=d.cross(u).normalized()
        for k in range(n):
            a=k*2*pi/n;vs.append(p+(u*cos(a)+v*sin(a))*r)
    for j in range(len(pts)-1):
        for i in range(n):k=(i+1)%n;f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    f.extend([tuple(reversed(range(n))),tuple((len(pts)-1)*n+j for j in range(n))]);return shape(name,vs,f,mt,b,True)

# Game-space height just under two meters. Blender front is negative Y.
a=bpy.data.armatures.new('Jade guard skeleton');rig=bpy.data.objects.new('YEON · Vanguard Rig',a);scene.collection.objects.link(rig);rig.show_in_front=True;bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
B={}
def bone(n,h,t,p=None):
    b=rig.data.edit_bones.new(n);b.head=h;b.tail=t;b.roll=0;
    if p:b.parent=rig.data.edit_bones[p]
    B[n]=(Vector(h),Vector(t));return b
P='Pelvis';C='Chest';H='Head';bone('Root',(0,0,0),(0,0,.22));bone(P,(0,0,.86),(0,0,1.06),'Root');bone(C,(0,0,1.08),(0,0,1.50),P);bone('Neck',(0,0,1.50),(0,0,1.64),C);bone(H,(0,0,1.64),(0,0,1.95),'Neck')
for s,k in [(-1,'L'),(1,'R')]:
    hip=(s*.122,.012,.91);kn=(s*.163,-.003,.49);an=(s*.166,.016,.12);toe=(s*.166,-.185,.079);sh=(s*.255,0,1.438);el=(s*.338,.017,1.184);wr=(s*.377,-.041,.984);hand=(s*.401,-.055,.908)
    for n,h,t,p in [('Thigh',hip,kn,P),('Shin',kn,an,'Thigh.'+k),('Boot',an,toe,'Shin.'+k),('Clavicle',(s*.057,.011,1.464),sh,C),('Shoulder',sh,el,'Clavicle.'+k),('Forearm',el,wr,'Shoulder.'+k),('Glove',wr,hand,'Forearm.'+k)]:bone(n+'.'+k,h,t,p)
bone('Weapon',(.403,-.063,.936),(.622,-.872,.983),'Glove.R');bone('Mantle',(0,.151,1.45),(-.053,.176,1.14),C);bone('MantleTip',(-.053,.176,1.14),(-.073,.205,.86),'Mantle');bone('Coat.L',(-.176,.059,.985),(-.243,.072,.66),P);bone('Coat.R',(.176,.059,.985),(.243,.072,.66),P)
bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)

# Fitted wool and layered lamellar cuirass.
loft('Fitted tunic',[(0,.018,.853,.230,.119),(0,.015,.914,.251,.135),(0,.012,.991,.228,.129),(0,.006,1.076,.223,.129),(0,.010,1.197,.257,.142),(0,.010,1.337,.286,.151),(0,.007,1.431,.276,.139),(0,.002,1.497,.194,.104),(0,0,1.527,.122,.074)],ink,None,20,True,[{P:1},{P:1},{P:1},{P:.7,C:.3},{C:1},{C:1},{C:1},{C:1},{C:1}])
loft('Under belt',[(0,.009,.937,.246,.143),(0,.007,.957,.254,.151),(0,.007,1.030,.240,.143),(0,.006,1.048,.231,.136)],hide,P,20)
for z in [.953,1.027]:loft('Belt cord',[(0,.006,z-.007,.249,.149),(0,.006,z,.255,.154),(0,.006,z+.007,.249,.149)],gold,P,20)
# eight belt plaques and the brass clasp
for a0 in [-pi/2]+[i*2*pi/10 for i in range(10)]:
    da=.169 if a0==-pi/2 else .14;z=.986
    pts=[(.261*cos(a0+da),.012+.154*sin(a0+da),z+.028),(.261*cos(a0-da),.012+.154*sin(a0-da),z+.028),(.261*cos(a0-da),.012+.154*sin(a0-da),z-.028),(.261*cos(a0+da),.012+.154*sin(a0+da),z-.028)]
    patch('Belt tile',pts,old,P,.011,.009,(cos(a0),sin(a0),0))
ell('Greenstone belt clasp',(0,-.150,.987),(.043,.021,.032),gem,P)
for side in [-1,1]:
    for row in range(6):
        z=1.098+row*.058;rx=.226+min(row,4)*.013;ry=.139+min(row,4)*.007
        for col in range(8):
            a0=(col-3.5+(.12 if row%2 else -.12))*.223
            def pt(a,z0,d=0):return ((rx+d)*sin(a),.01+side*(ry+d)*cos(a),z+z0)
            v=[pt(a0-.111,.032),pt(a0+.111,.032),pt(a0+.107,-.025,.005),pt(a0+.065,-.034,.006),pt(a0-.065,-.034,.006),pt(a0-.107,-.025,.005)]
            patch('Overlapping lacquer scale',v,sea if row in (1,4) and col%3==1 else jade,C,.016,.006,(sin(a0),side*cos(a0),.06))
            if row in (0,3,5) and col%2==0:
                q=pt(a0,.02,.012);ell('Lamellar tie rivet',q,(.010,.006,.008),old,C,8,4)
    for i in [-1,1]:
        ps=[(i*.193,.010+side*.082,1.105),(i*.207,.011+side*.090,1.24),(i*.222,.012+side*.091,1.358),(i*.175,.011+side*.083,1.451)];cord('Cuirass brass edge',ps,.016,old,C)
for z,r in [(1.488,1),(1.516,.83)]:loft('High collar',[(0,.003,z-.020,.132*r,.102*r),(0,.003,z,.138*r,.109*r),(0,.003,z+.024,.134*r,.102*r)],cloth,C,18)
cord('Collar top piping',[(.112*cos(t*2*pi/30),.003+.093*sin(t*2*pi/30),1.544) for t in range(31)],.008,thread,C)
# Chest badge and crisscross binding over scales.
patch('Vanguard brass crest',[(0,-.166,1.426),(-.085,-.157,1.369),(0,-.177,1.229),(.085,-.157,1.369)],old,C,.014,.020,(0,-1,0))
patch('Diamond enamel',[(0,-.195,1.398),(-.044,-.186,1.361),(0,-.200,1.287),(.044,-.186,1.361)],gem,C,.007,.012,(0,-1,0))
for sd in [-1,1]:
    cord('Shoulder harness front',[(sd*.218,-.087,1.475),(sd*.171,-.143,1.404),(sd*.105,-.155,1.318),(sd*.040,-.154,1.208)],.023,hide,C)
    cord('Harness bevel',[(sd*.224,-.103,1.472),(sd*.177,-.161,1.399),(sd*.109,-.174,1.313),(sd*.046,-.168,1.211)],.007,gold,C)

# Split quilted battle skirt with a separately weighted mantle.
for s,k in [(-1,'L'),(1,'R')]:
    for outward in [-1,1]:
        b='Coat.'+k;r0=[(.080,.952),(.233,.984),(.289,.863),(.303,.714),(.212,.666),(.174,.704)];pts=[(s*x,.009+outward*(.154-.29*max(0,x-.15)+.018*sin(z*5)),z) for x,z in r0]
        patch('Split coat · wool panel',pts,cloth,b,.026,.013,(s*.2,outward,0));cord('Split coat bound hem',pts[1:]+[pts[0]],.009,gold,b)
        for j in range(3):
            z=.884-j*.041;cord('Stitched skirt stripe',[(s*.171,.005+outward*.164,z),(s*.215,.005+outward*.145,z-.012),(s*.273,.005+outward*.125,z)],.0032,thread,b)
    for j in range(3):
        z=.910-j*.065;x=.240+j*.010;pts=[(s*x,-.124,z+.034),(s*x,.139,z+.034),(s*(x+.030),.143,z-.026),(s*(x+.032),-.129,z-.031)];patch('Hip armor articulated lame',pts, jade if j%2==0 else sea,'Coat.'+k,.022,.012,(s,0,0));cord('Hip panel fillet',[pts[2],pts[3]],.009,old,'Coat.'+k)
# A plum travelling mantle, half-length, with visible folds and trim.
wr=[(.010,.140,1.462,.223),(-.027,.182,1.380,.240),(-.044,.204,1.249,.235),(-.052,.211,1.088,.207),(-.068,.231,.937,.187),(-.081,.250,.868,.158)]
wv=[];wf=[];ww=[];steps=11
for i,(x,y,z,w) in enumerate(wr):
    for j in range(steps):
        u=j/(steps-1)*2-1;wv.append((x+u*w,y+.013*sin(3*pi*u+i*.7)+.029*(1-u*u),z+.043*u*u-.040*u));ww.append({'Mantle':1} if i<3 else {'Mantle':.61,'MantleTip':.39} if i==3 else {'MantleTip':1})
for i in range(len(wr)-1):
    for j in range(steps-1):k=i*steps+j;wf.append((k,k+steps,k+steps+1,k+1))
# duplicate the face with a 9mm inward thickness without a separate material pass
n=len(wv);wv.extend([(x,y-.009,z) for x,y,z in list(wv)]);ww+=ww.copy();ff=list(wf);wf.extend([tuple(k+n for k in reversed(f)) for f in ff]);boundary=list(range(steps))+[i*steps+steps-1 for i in range(1,len(wr))]+list(reversed(range((len(wr)-1)*steps,(len(wr))*steps-1)))+[i*steps for i in reversed(range(1,len(wr)-1))];wf += [(boundary[i],boundary[(i+1)%len(boundary)],boundary[(i+1)%len(boundary)]+n,boundary[i]+n) for i in range(len(boundary))];shape('Vanguard mantle · weighted double cloth',wv,wf,cloth,ww,True)
for j in [0,10]:
    pts=[wv[i*steps+j] for i in range(len(wr))];cord('Mantle gold braid · upper',pts[:4],.009,gold,'Mantle');cord('Mantle gold braid · lower',pts[3:],.008,gold,'MantleTip')
cord('Mantle bottom border',[wv[(len(wr)-1)*steps+j] for j in range(steps)],.008,gold,'MantleTip')
# A lacquer medallion on the back, readable at gameplay distance.
cy=.236;cz=1.233;cx=-.042
ell('Back pendant · bezel',(cx,cy,cz),(.084,.016,.089),old,'Mantle',18,8)
patch('Back pendant jade diamond',[(cx,cy+.015,cz+.065),(cx+.050,cy+.015,cz),(cx,cy+.015,cz-.065),(cx-.050,cy+.015,cz)],gem,'Mantle',.010,.010,(0,1,0))
for ss in [-1,1]:
    pts=[(cx+ss*.015,cy+.031,cz-.044),(cx+ss*.024,cy+.031,cz+.012),(cx+ss*.018,cy+.030,cz+.042)];cord('Emblem chased line',pts,.0046,gold,'Mantle')
# Legs, laced boots and hands.
for s,k in [(-1,'L'),(1,'R')]:
    for n in ['Thigh','Shin','Shoulder','Forearm','Glove']:
        bo=n+'.'+k;h,t=B[bo]
        if n=='Thigh':
            segment('Quilted thigh',h,t,[(-.06,.118,.112),(.17,.113,.118),(.59,.098,.100),(.87,.090,.090),(1.13,.083,.080)],ink,bo,16)
        if n=='Shin':
            segment('Fitted shin boot',h,t,[(-.06,.083,.086),(.21,.089,.100),(.54,.086,.093),(.86,.073,.077),(1.09,.067,.074)],hide,bo,14)
            x=s*.165
            for j in range(4):
                z=.422-j*.072;w=.082-j*.006;y=-.098
                pts=[(x-w,y+.026,z+.024),(x+w,y+.026,z+.024),(x+w*.79,y+.012,z-.039),(x,y-.012,z-.050),(x-w*.79,y+.012,z-.039)]
                patch('Shin lacquer plates',pts,jade if j%2==0 else sea,bo,.019,.013,(0,-1,0));cord('Inset plate border',[pts[0],(x,y-.008,z+.019),pts[1]],.006,gold,bo)
            ell('Knee cap',(x,-.076,.485),(.092,.059,.079),old,bo,12,7);ell('Knee greenstone',(x,-.126,.484),(.055,.023,.049),jade,bo,10,6)
        if n=='Shoulder':
            segment('Padded brocade sleeve',h,t,[(-.08,.100,.107),(.21,.112,.113),(.51,.095,.096),(.84,.083,.089),(1.1,.086,.083)],cloth,bo,14)
            for j in range(3):
                x=s*(.245+j*.026);z=1.471-j*.052;w=.112-j*.007;mid=[(x-s*w*.85,-.102,z+.021),(x+s*w*.58,-.127,z+.045),(x+s*w,-.052,z+.012),(x+s*w,.067,z+.006),(x+s*w*.55,.123,z+.042),(x-s*w*.84,.103,z+.031),(x-s*w*.88,0,z+.025)]
                patch('Shingled shoulder guard',mid,gold if j==0 else (sea if s==1 else jade),bo,.034,.016,(s*.43,0,.90));cord('Pauldron lacing',mid[1:5],.010,old,bo)
            ell('Pauldron boss',(s*.302,.016,1.523),(.063,.064,.025),old,bo,11,6);ell('Pauldron bead',(s*.302,.016,1.542),(.031,.035,.012),gem,bo,11,6)
        if n=='Forearm':
            segment('Fitted bracer',h,t,[(-.01,.079,.079),(.20,.086,.085),(.75,.077,.070),(.91,.071,.065),(1.05,.060,.059)],hide,bo,14)
            segment('Jade wrist sleeve',h,t,[(.16,.088,.086),(.28,.087,.082),(.70,.081,.077),(.81,.074,.071)],jade,bo,12)
            for j in [.24,.70]:segment('Bracer brass band',h,t,[(j-.025,.090-j*.01,.09-j*.01),(j+.023,.089-j*.01,.090-j*.01)],gold,bo,14)
        if n=='Glove':
            ell('Leather glove',tuple(h.lerp(t,.53)),(.064,.068,.079),hide,bo,12,7)
            ell('Protective knuckle plate',(s*.411,-.096,.936),(.053,.035,.037),old,bo,10,6)
    x=s*.166;bo='Boot.'+k
    loft('Pointed battle boot',[(x,-.065,.024,.094,.143),(x,-.069,.047,.101,.153),(x,-.071,.101,.096,.143),(x,-.040,.145,.080,.100),(x,.004,.175,.073,.065)],hide,bo,16)
    loft('Welt and sole',[(x,-.067,.019,.097,.146),(x,-.067,.042,.104,.153),(x,-.067,.050,.100,.148)],ink,bo,16)
    ell('Carved boot toes',(x,-.155,.077),(.093,.063,.048),jade,bo,14,7)

# Stylised face and court-warrior topknot.
loft('Neck',[(0,.001,1.477,.072,.065),(0,.003,1.601,.074,.066),(0,.013,1.684,.081,.072)],skin,'Neck',16)
loft('Face · sculpted profile',[(0,-.026,1.578,.032,.034),(0,-.030,1.599,.068,.062),(0,-.020,1.647,.094,.080),(0,-.018,1.707,.113,.092),(0,-.007,1.767,.111,.105),(0,.006,1.825,.112,.101),(0,.010,1.865,.079,.075),(0,.013,1.874,.035,.046)],skin,H,24)
# Sloped bridge and small carved nose; lips and eyes hold up in the Blender preview.
patch('Nose',[(0,-.105,1.762),(-.018,-.106,1.707),(-.021,-.119,1.687),(0,-.146,1.686),(.021,-.119,1.687),(.018,-.106,1.707)],skin,H,.012,.014,(0,-1,0));ell('Nose tip',(0,-.120,1.692),(.025,.030,.019),skin,H,12,6)
cord('Lip seam',[(-.028,-.096,1.645),(0,-.111,1.646),(.026,-.095,1.645)],.003,dark,H)
for s in [-1,1]:
    ell('Ear',(s*.107,-.001,1.693),(.027,.033,.047),skin,H,12,7)
    ell('Eye crease',(s*.046,-.102,1.727),(.034,.015,.013),dark,H,14,7);ell('Eye white',(s*.048,-.113,1.725),(.026,.0071,.0074),white,H,12,6);ell('Iris',(s*.044,-.119,1.727),(.008,.003,.007),hair,H,9,6)
    cord('Brow',[(s*.022,-.102,1.748),(s*.043,-.111,1.748),(s*.074,-.094,1.753)],.008,dark,H)
    for j in range(3):
        pts=[(s*(.071+j*.013),-.054+j*.024,1.818),(s*.107,-.029+j*.024,1.770),(s*.089,-.006+j*.023,1.699)];cord('Temple hair strand',pts,.016,hair,H)
# Sweep back, topknot, small collar and bronze hairpin.
loft('Swept hair crown',[(0,.040,1.655,.092,.056),(0,.048,1.711,.112,.070),(0,.044,1.771,.122,.078),(0,.018,1.827,.121,.103),(0,.015,1.865,.107,.094),(0,.025,1.902,.073,.069),(0,.048,1.915,.039,.047)],hair,H,22)
for s in [-1,1]:
    cord('Front hairline',[(0,-.085,1.866),(s*.057,-.080,1.856),(s*.090,-.058,1.841),(s*.103,-.031,1.811)],.012,hair,H)
ell('Topknot',(.005,.058,1.944),(.059,.061,.067),hair,H,20,9);loft('Topknot tie',[(0,.056,1.905,.054,.049),(0,.056,1.910,.057,.050),(0,.056,1.922,.057,.050),(0,.056,1.927,.054,.049)],gold,H,18)
cord('Hairpin',[(-.070,.050,1.939),(0,.057,1.938),(.086,.070,1.929)],.007,old,H);ell('Hairpin amber bead',(.082,.069,1.929),(.017,.015,.017),gold,H,10,7)
# Leather head band wraps behind the temples, leave the face open.
for u in [1.0,1.01]:
    cord('Temple band trim',[(.119*cos(-.34+t/26*3.82),.018+.106*sin(-.34+t/26*3.82),1.790+(u-1)*3.2) for t in range(27)],.010 if u==1 else .005,gold if u==1 else old,H)

# Articulated sword, with a steel core, honed edges and jade fuller. All geometry belongs to Weapon.
g=Vector((.404,-.064,.937));fw=Vector((.240,-.966,.087)).normalized();sd=Vector((.970,.240,0)).normalized();up=fw.cross(sd).normalized()
def sword(u,v=0,w=0):return g+fw*u+sd*v+up*w
segment('Leather sword grip',sword(-.115),sword(.123),[(0,.030,.030),(.1,.031,.031),(.9,.027,.027),(1,.025,.025)],hide,'Weapon',12)
for j in range(8):
    pts=[]
    for i in range(13):
        a=i/12*2*pi;pts.append(sword(-.096+j*.027+.026*i/12,.032*cos(a),.031*sin(a)))
    cord('Wrapped silk grip',pts,.0051,cloth,'Weapon')
for u in [-.124,.119]:ell('Sword handle collar',sword(u),(.036,.035,.031),gold,'Weapon',12,7)
for s in [-1,1]:
    cord('Quillon crossguard',[sword(.132,0),sword(.130,s*.090),sword(.150,s*.128),sword(.191,s*.133)],.019,gold,'Weapon',9);ell('Guard bead',sword(.192,s*.133),(.020,.020,.020),gem,'Weapon',10,6)
# Convex full-length blade sections that curve towards the cutting edge.
trace=[(.139,.000,.056,.023),(.192,.000,.060,.025),(.337,.007,.055,.021),(.640,.033,.045,.014),(.883,.078,.034,.010),(1.055,.119,.024,.0075),(1.162,.145,.010,.004),(1.211,.149,.0006,.0006)]
vs=[];faces=[]
for u,c,w,h in trace:
    for v,z in [(-w,0),(c*0+.002,h),(w,0),(.002,-h)]:vs.append(sword(u,c+v,z))
for j in range(len(trace)-1):
    for k in range(4):q=(k+1)%4;faces.append((j*4+k,j*4+q,(j+1)*4+q,(j+1)*4+k))
faces.extend([(3,2,1,0),tuple(range((len(trace)-1)*4,len(trace)*4))]);sw=shape('Forged moonsteel cutting profile',vs,faces,steel,'Weapon');sw.data.materials.append(edge)
for p in sw.data.polygons:
    if p.index%4 in [1,2]:p.material_index=1
for f in [-1,1]:
    line=[sword(u,c-.008,h*f*1.01) for u,c,w,h in trace[1:-1]];cord('Jade sword fuller',line,.0038,gem,'Weapon',5)
# Named socket bones keep web trails attached to animation instead of an approximate pose.
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bone('FX_Tip',sword(1.211,.149,0),sword(1.211,.149,.05),'Weapon');bone('FX_Heel',sword(.938,.09,0),sword(.938,.09,.05),'Weapon');bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
# A naming-safe single deforming mesh exports as a few material primitives.
import bmesh
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();hero=bpy.context.object;hero.name='YEON · model, armour and moonsteel';bm=bmesh.new();bm.from_mesh(hero.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(hero.data);bm.free();hero.data.update();mod=hero.modifiers.new('Vanguard armature','ARMATURE');mod.object=rig;hero.parent=rig;hero.select_set(False)
# Bone motion poses use world-like rest axes and authored time curves.
def apply_pose(track):
    for n,p in rig.pose.bones.items():
        p.rotation_mode='QUATERNION';p.rotation_quaternion=Quaternion();p.location=(0,0,0)
        v=track.get(n)
        if not v:continue
        if len(v)==6: rx,ry,rz,dx,dy,dz=v
        else: rx,ry,rz=v;dx=dy=dz=0
        from mathutils import Euler
        qc=Euler(tuple(math.radians(k) for k in (rx,ry,rz)),'XYZ').to_quaternion();q=p.bone.matrix_local.to_quaternion();p.rotation_quaternion=q.inverted()@qc@q;p.location=q.inverted()@Vector((dx,dy,dz))
def clip(name,keys,loop=False):
    ad=rig.animation_data_create();act=bpy.data.actions.new(name);ad.action=act
    prev={}
    for f,pose in keys:
        apply_pose(pose)
        for b in rig.pose.bones:
            q=b.rotation_quaternion.copy()
            if b.name in prev and q.dot(prev[b.name])<0:q.negate();b.rotation_quaternion=q
            prev[b.name]=q
            b.keyframe_insert('rotation_quaternion',frame=f,group=b.name);b.keyframe_insert('location',frame=f,group=b.name)
    for c in act.fcurves:
        c.extrapolation='CONSTANT'
        for p in c.keyframe_points:p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    ad.action=None;act.use_fake_user=True;tr=ad.nla_tracks.new();tr.name=name;st=tr.strips.new(name,1,act);st.name=name;tr.mute=True
    return act

def blend(d,e):return {**d,**e}
ready={C:(-3,0,-8),'Head':(2,0,8),'Shoulder.L':(-7,-6,-5),'Forearm.L':(-20,0,4),'Shoulder.R':(-9,-6,2),'Forearm.R':(-20,0,-8),'Weapon':(-11,0,2),'Mantle':(3,0,0)}
clip('Idle',[(1,ready),(25,blend(ready,{P:(0,0,0,0,0,.018),C:(-6,2,-5),'Head':(3,-2,6),'Shoulder.R':(-11,-8,4),'Mantle':(5,4,-2),'MantleTip':(6,-4,3)})),(50,ready)],True)
def gait(name,frame,amp):
    keys=[];fast=amp>1
    for i in range(9):
        a=i*2*pi/8;sn=sin(a);cn=cos(a);bob=(.020 if fast else .012)*(1-abs(sn));p={P:(-7 if fast else -2,4*cn,2*sn,0,-.006,-.027+bob),C:(-6 if fast else -1,-3*cn,-8*sn),H:(6 if fast else 3,1*sn,3*sn),'Mantle':(16 if fast else 7,4*sn,8*cn),'MantleTip':(10+9*cn,6*sn,2*sn)}
        for s,k in [(-1,'L'),(1,'R')]:
            wave=s*sn;lifting=max(0,s*cn);p['Thigh.'+k]=(-wave*34*amp,2*s,0);p['Shin.'+k]=(7+lifting*(42 if fast else 25),1*s,0);p['Boot.'+k]=(-7-lifting*12,0,0);p['Shoulder.'+k]=(wave*(26 if fast else 18)-4,s*2,0);p['Forearm.'+k]=(-17-lifting*9,0,s*-6);p['Coat.'+k]=(-wave*10,4*s,0)
        p['Weapon']=(-4,0,2);keys.append((1+round(i*(frame-1)/8),p))
    clip(name,keys,True)
gait('Walk',31,.77);gait('Run',23,1.25)
clip('Slash',[(1,ready),(4,blend(ready,{P:(1,0,-19,0,.007,-.035),C:(5,-6,-37),'Head':(1,0,21),'Shoulder.R':(-107,-21,-39),'Forearm.R':(-58,8,-15),'Shoulder.L':(-39,19,16),'Weapon':(-22,-11,-11),'Mantle':(10,-7,-21)})),(8,{P:(-6,-10,24,0,-.072,-.055),C:(-11,-14,70),H:(5,9,-46),'Shoulder.R':(-86,-32,12),'Forearm.R':(-16,4,44),'Weapon':(6,0,25),'Shoulder.L':(16,10,-28),'Forearm.L':(-44,0,-8),'Thigh.L':(-15,0,0),'Shin.L':(12,0,0),'Mantle':(10,17,-33),'MantleTip':(12,0,-17)}),(11,blend(ready,{P:(-9,2,12,0,-.057,-.038),C:(-9,-11,45),'Shoulder.R':(-29,-32,36),'Forearm.R':(-34,0,21),'Weapon':(-10,0,18),'Mantle':(12,17,-24)})),(15,ready)])
clip('Crescent',[(1,ready),(5,blend(ready,{P:(-6,4,-60,0,.03,-.10),C:(-4,-16,-38),'Head':(0,0,44),'Shoulder.R':(-56,21,-51),'Forearm.R':(-32,0,-8),'Thigh.L':(-19,0,13),'Shin.L':(27,0,0),'Thigh.R':(-11,0,-7),'Shin.R':(31,0,0),'Mantle':(21,-12,27),'MantleTip':(32,-7,12)})),(10,{P:(-20,-9,-147,0,-.092,-.035),C:(-18,-12,-25),H:(16,3,18),'Shoulder.R':(-91,-40,39),'Forearm.R':(-9,10,3),'Weapon':(-9,6,8),'Shoulder.L':(-27,20,-19),'Thigh.R':(-34,0,0),'Shin.R':(34,0,0),'Thigh.L':(25,-4,2),'Shin.L':(32,0,0),'Mantle':(26,0,48),'MantleTip':(31,-14,24)}),(15,{P:(-9,-5,109,0,-.14,.018),C:(-8,10,39),H:(6,-8,-26),'Shoulder.R':(-64,-30,24),'Forearm.R':(-8,-10,4),'Weapon':(10,7,5),'Shoulder.L':(-13,10,-22),'Thigh.L':(-36,0,0),'Shin.L':(35,0,0),'Thigh.R':(29,0,1),'Shin.R':(24,0,0),'Mantle':(25,6,40),'MantleTip':(17,15,26)}),(21,blend(ready,{P:(-11,4,34,0,-.05,-.065),C:(-14,3,30),'Shoulder.R':(-34,-27,18),'Forearm.R':(-25,3,17),'Mantle':(20,-16,32)})),(26,ready)])
clip('Breaker',[(1,ready),(6,blend(ready,{P:(-8,0,-9,0,.030,-.092),C:(9,7,-23),'Shoulder.R':(-123,-13,-38),'Forearm.R':(-64,0,-18),'Weapon':(-24,-7,-18),'Shoulder.L':(-30,13,5),'Thigh.L':(-20,0,0),'Thigh.R':(-18,0,0),'Shin.L':(36,0,0),'Shin.R':(25,0,0)})),(12,{P:(4,-9,-14,0,-.048,.108),C:(15,14,-18),H:(-9,-9,10),'Shoulder.R':(-169,-19,-30),'Forearm.R':(-62,0,-15),'Weapon':(-12,0,-13),'Shoulder.L':(34,35,28),'Thigh.L':(-25,0,9),'Shin.L':(27,0,0),'Thigh.R':(10,0,-6),'Shin.R':(38,0,0),'Mantle':(19,17,-12),'MantleTip':(22,4,12)}),(17,{P:(-32,0,16,0,-.15,-.15),C:(-22,-7,23),H:(27,6,-21),'Shoulder.R':(-34,-18,12),'Forearm.R':(-12,-5,14),'Weapon':(56,13,21),'Shoulder.L':(-35,27,-24),'Forearm.L':(-42,0,0),'Thigh.L':(-43,0,-5),'Shin.L':(61,0,0),'Thigh.R':(-7,0,7),'Shin.R':(39,0,0),'Mantle':(20,-8,-13),'MantleTip':(31,9,-12)}),(21,blend(ready,{P:(-21,0,11,0,-.082,-.096),C:(-19,-3,23),'Shoulder.R':(-29,-13,12),'Forearm.R':(-19,-2,14),'Weapon':(26,7,11),'Thigh.L':(-25,0,0),'Shin.L':(42,0,0)})),(30,ready)])
clip('Hit',[(1,ready),(3,blend(ready,{P:(8,-9,8,0,.08,-.076),C:(21,-13,-11),H:(-14,13,15),'Shoulder.R':(31,-25,16),'Forearm.R':(-24,0,0),'Shoulder.L':(-25,16,-23),'Shin.L':(26,0,0),'Mantle':(14,-12,14)})),(8,ready)])
clip('Dodge',[(1,ready),(4,{P:(-22,0,0,0,0,-.155),C:(-26,-9,23),H:(14,1,-11),'Shoulder.R':(34,-24,27),'Forearm.R':(-27,0,0),'Thigh.L':(-63,0,0),'Shin.L':(76,0,0),'Thigh.R':(35,0,0),'Shin.R':(52,0,0),'Mantle':(27,0,20),'MantleTip':(27,-10,-10)}),(10,ready)])
clip('Death',[(1,ready),(8,{P:(17,-9,9,0,.12,-.19),C:(28,-18,12),H:(-29,8,-10),'Shoulder.R':(28,-25,20),'Shoulder.L':(27,32,-21),'Thigh.L':(-41,0,6),'Shin.L':(73,0,0),'Thigh.R':(17,0,18),'Shin.R':(24,0,0),'Mantle':(24,-10,20)}),(19,{P:(39,-73,9,0,.16,-.60),C:(-12,-11,13),H:(11,16,9),'Shoulder.R':(25,-52,32),'Forearm.R':(-31,0,9),'Shoulder.L':(-23,41,10),'Thigh.L':(-23,0,-7),'Shin.L':(38,0,0),'Thigh.R':(17,0,19),'Shin.R':(32,0,0)}),(33,{P:(28,-91,7,0,.20,-.74),C:(-10,-9,-8),H:(15,16,6),'Shoulder.R':(29,-54,28),'Forearm.R':(-31,0,9),'Shoulder.L':(-24,43,10),'Thigh.L':(-15,0,-5),'Shin.L':(30,0,0),'Thigh.R':(13,0,18),'Shin.R':(21,0,0)})])

def finish(label,arm,model,end=90):
    ad=arm.animation_data
    ad.action=bpy.data.actions['Idle'];apply_pose(ready);scene.frame_start=1;scene.frame_end=end;scene.frame_set(13)
    bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);model.select_set(True);bpy.context.view_layer.objects.active=arm
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                r=area.spaces.active.region_3d;r.view_distance=3.65;r.view_location=(0,0,1.02)
                dv=Vector((2,-4,2.25))-r.view_location;r.view_rotation=dv.to_track_quat('Z','Y');area.spaces.active.shading.color_type='MATERIAL'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,label+'.blend'))
    # All actions are saved as single-strip tracks. ACTIONS exports each matching track as its own clip.
    ad.action=None
    bpy.ops.export_scene.gltf(filepath=os.path.join(out,label+'.glb'),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=True)
    print('ASSET',label,len(model.data.vertices),len(model.data.polygons))
finish('yeon-vanguard',rig,hero)
