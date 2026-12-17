import os
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'build_hero.py')).read()
exec(src.split('# Game-space height')[0]);
exec(src.split('# Game-space height')[1].split('\n',1)[1].split("P='Pelvis'")[0]);
P='Pelvis';C='Chest';H='Head'
bone('Root',(0,0,0),(0,0,.24));bone(P,(0,0,1.03),(0,0,1.34),'Root');bone(C,(0,0,1.33),(0,0,1.96),P);bone(H,(0,-.07,1.94),(0,-.10,2.49),C)
for s,k in [(-1,'L'),(1,'R')]:
    hip=(s*.246,.042,1.12);kn=(s*.317,-.071,.62);ank=(s*.352,.042,.16);toe=(s*.364,-.254,.055);sh=(s*.480,-.03,1.845);el=(s*.657,-.006,1.451);wr=(s*.717,-.142,1.043);cl=(s*.744,-.159,.844)
    for n,h,t,p in [('Thigh',hip,kn,P),('Shin',kn,ank,'Thigh.'+k),('Foot',ank,toe,'Shin.'+k),('UpperArm',sh,el,C),('Forearm',el,wr,'UpperArm.'+k),('Fist',wr,cl,'Forearm.'+k)]:bone(n+'.'+k,h,t,p)
bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False);rig.name='DOCHUL · Temple Guardian Rig';rig.data.name='Temple guardian skeleton'
stone=material('01 | Dark guardian stone','3e5754',.88);ash=material('02 | Silver basalt','6c7b70',.81);gray=material('03 | Ink between plates','273d44',.76);pale=material('04 | Jade-enamel relief','54847c',.47,.12);antique=material('05 | Oxidized bronze','89683e',.6,.33);shine=material('06 | Old gold engraving','c79b63',.6,.19);ember=material('07 | Ember eyes','f39057',.43,0,.89);vines=material('08 | Moss in the cracks','687557',.95);tusk=material('09 | Old bone · horns','ada48a',.79);inner=material('10 | Warm core','e5a878',.49,0,.33)
random.seed(716)
def rock(name,center,radii,mt,bo,spikes=0):
    c=Vector(center);o=ell(name,c,radii,mt,bo,8,5);
    for p in o.data.polygons:p.use_smooth=False
    for i,v in enumerate(o.data.vertices):
        v.co=c+(v.co-c)*(1+random.uniform(-.130,.13));
        if spikes and i%9==0:v.co.z+=spikes
    return o

def plate(name,pts,mt,b,n=(0,-1,0),depth=.064,bevel=.035):return patch(name,pts,mt,b,depth,bevel,n)
# Core boulder plates and masonry girdle.
loft('Stone core chassis',[(0,.04,.94,.34,.21),(0,.02,1.20,.42,.25),(0,.07,1.38,.44,.28),(0,.06,1.58,.57,.38),(0,-.005,1.84,.66,.42),(0,.03,1.99,.54,.36),(0,.02,2.07,.37,.27)],gray,None,10,False,[{P:1},{P:1},{P:.5,C:.5},{C:1},{C:1},{C:1},{C:1}])
for side in [-1,1]:
    for n in range(3):
        z=1.40+n*.167;x=.286+n*.077;y=.028+side*(.28+n*.029);pts=[(-x,y-side*.06,z+.058),(-x*.52,y,z+.128),(x*.56,y+side*.007,z+.132),(x,y-side*.047,z+.067),(x*.77,y+side*.009,z-.075),(0,y+side*.047,z-.11),(-x*.84,y,z-.066)]
        plate('Overlapping chest stone',pts,stone if n%2 else ash,C,(0,side,0),.063,.043)
    for s in [-1,1]:
        cord('Forebody incised lightning seam',[(s*.37,.03+side*.36,1.86),(s*.26,.026+side*.409,1.79),(s*.291,.026+side*.412,1.72),(s*.14,.029+side*.427,1.65),(s*.151,.04+side*.387,1.54)],.012,antique,C,5)
# Heavy geometric core gem with engraving around bezel.
pts=[(.0,-.436,1.885),(.171,-.415,1.717),(.01,-.429,1.535),(-.171,-.405,1.709)]
plate('Carved brass core bezel',pts,antique,C,(0,-1,0),.054,.038);rock('Ember through basalt',(0,-.463,1.712),(.092,.061,.123),inner,C)
for s,k in [(-1,'L'),(1,'R')]:
    h,t=B['Thigh.'+k];segment('Basalt thigh',h,t,[(-.05,.160,.165),(.27,.207,.187),(.67,.189,.181),(.95,.153,.142),(1.06,.144,.136)],stone,'Thigh.'+k,9)
    h,t=B['Shin.'+k];segment('Basalt shin',h,t,[(-.15,.149,.143),(.12,.182,.156),(.47,.174,.139),(.86,.133,.126),(1.05,.118,.105)],gray,'Shin.'+k,10)
    x=s*.326;rock('Knee jade tooth',(x,-.147,.592),(.169,.146,.149),ash,'Shin.'+k,.027)
    plate('Greave basalt',[(x-.115,-.159,.541),(x+.112,-.168,.523),(x+.102,-.142,.314),(x+.05,-.160,.221),(x-.12,-.147,.288)],stone,'Shin.'+k,(0,-1,0),.043,.026)
    for i in [-1,0,1]:rock('Stone talon',(s*.352+i*.084,-.239,.105),(.054,.105,.049),tusk,'Foot.'+k)
    rock('Stone feet',(s*.352,-.084,.129),(.186,.208,.122),stone,'Foot.'+k)
    h,t=B['UpperArm.'+k];segment('Heavy upper arm stone',h,t,[(-.23,.257,.254),(.08,.278,.281),(.46,.224,.220),(.78,.189,.141),(1.10,.144,.139)],stone,'UpperArm.'+k,9)
    for j in range(3):
        q=(s*(.489+j*.077),-.026+j*.038,2.05-j*.052);rock('Shoulder crest boulder',q,(.165,.220,.153),ash if j==1 else stone,'UpperArm.'+k,.04)
        rock('Moss on shoulder', (q[0],q[1]+.024,q[2]+.125),(.11,.077,.042),vines,'UpperArm.'+k)
    h,t=B['Forearm.'+k];segment('Heavy basalt forearm',h,t,[(0,.174,.168),(.25,.243,.221),(.54,.232,.209),(.84,.178,.176),(1.08,.159,.158)],stone,'Forearm.'+k,9)
    segment('Guardian wrist buckle',h,t,[(.55,.215,.215),(.69,.203,.204),(.78,.191,.186)],antique,'Forearm.'+k,9);segment('Guardian wrist rim',h,t,[(.72,.202,.200),(.75,.200,.197)],shine,'Forearm.'+k,9)
    rock('Guardian knuckles',(s*.727,-.170,.955),(.170,.158,.169),ash,'Fist.'+k)
    for j in [-1,0,1]:rock('Rubble claws',(s*.728+j*.075,-.238,.875+.025*abs(j)),(.048,.074,.071),tusk,'Fist.'+k)
    for j in range(2):
        x=s*(.33+j*.083);z=1.201-j*.136;y=-.215;rock('Bronze hip scale',(x,y,z),(.147,.114,.155),antique,'Pelvis')
        rock('Jade bas-relief',(x,y-.093,z),(.086,.035,.088),pale,'Pelvis')
# Swept mane and guardian lion-style horned mask.
rock('Stone head',(0,-.071,2.154),(.361,.298,.346),stone,H,.023)
rock('Chiseled muzzle',(0,-.306,2.065),(.231,.158,.128),pale,H)
rock('Jaw mass',(0,-.231,1.975),(.273,.210,.104),ash,H)
for s in [-1,1]:
    c=[(s*.242,-.062,2.374),(s*.334,-.046,2.503),(s*.414,.008,2.554),(s*.483,.091,2.540),(s*.512,.127,2.494)]
    for i in range(len(c)-1):
        r=[.096,.076,.058,.036,.003];segment('Tapered guardian horn',c[i],c[i+1],[(0,r[i],r[i]*.82),(1.04,r[i+1],r[i+1]*.83)],tusk,H,9)
    for j in range(5):
        z=2.305-j*.081;x=s*(.323+.046*sin(j));y=.071+.067*(j%2);rock('Jagged guardian mane',(x,y,z),(.121,.142,.137),stone if j%2==0 else ash,H,.040)
    rock('Sunken eye socket',(s*.125,-.330,2.207),(.098,.050,.068),gray,H)
    rock('Glowing ember eye',(s*.116,-.376,2.211),(.057,.024,.026),ember,H)
    pts=[(s*.037,-.401,2.274),(s*.188,-.378,2.331),(s*.267,-.304,2.308),(s*.196,-.359,2.228),(s*.061,-.374,2.232)];plate('Jagged guardian brow',pts,ash,H,(0,-1,0),.045,.032)
    rock('Tusk base',(s*.182,-.385,2.007),(.058,.049,.046),tusk,H)
    segment('Rising tusk',(s*.182,-.384,1.995),(s*.212,-.446,2.134),[(0,.057,.051),(.39,.056,.035),(.84,.027,.025),(1,.008,.007)],tusk,H,10)
    for j in range(2):
        x=s*(.047+j*.045);rock('Squared stone tooth',(x,-.418,2.026),(.025,.018,.028),tusk,H)
rock('Muzzle nose',(0,-.444,2.09),(.078,.048,.045),gray,H)
plate('Forehead seal',[(0,-.343,2.463),(.079,-.355,2.361),(0,-.384,2.258),(-.079,-.355,2.361)],antique,H,(0,-1,0),.033,.018)
rock('Forehead seal jewel',(0,-.391,2.352),(.029,.020,.043),inner,H)
# Dark back dorsal ridges make the beast distinct in silhouette.
for j in range(5):rock('Ridge basalt blocks',((j%2-.5)*.097,.334-j*.024,1.48+j*.125),(.172,.154,.113),stone,C,.04)
import bmesh
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();monster=bpy.context.object;monster.name='DOCHUL · living stone guardian';bm=bmesh.new();bm.from_mesh(monster.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(monster.data);bm.free();monster.data.update();mod=monster.modifiers.new('Guardian armature','ARMATURE');mod.object=rig;monster.parent=rig;monster.select_set(False)
exec(src[src.index('def apply_pose'):src.index('ready={')]);exec(src[src.index('def finish('):src.index("finish('yeon-vanguard'")]);
ready={C:(-11,0,-3),H:(7,0,3),'UpperArm.L':(-13,3,3),'UpperArm.R':(-11,-7,-1),'Forearm.L':(-21,0,8),'Forearm.R':(-18,0,-6)}
clip('Idle',[(1,ready),(20,blend(ready,{P:(-2,0,0,0,0,.027),C:(-7,3,-7),H:(1,-5,9),'UpperArm.R':(-17,-12,0),'Forearm.L':(-22,0,15)})),(40,ready)],True)
gait=[]
for i in range(9):
    a=i*pi/4;sn=sin(a);cs=cos(a);p={P:(4,3*cs,4*sn,0,0,-.020+.032*(1-abs(sn))),C:(-18,-4*cs,10*sn),H:(9,4*cs,-9*sn)}
    for s,k in [(-1,'L'),(1,'R')]:
        lift=max(0,s*cs);p['Thigh.'+k]=(-s*sn*25,0,s*2);p['Shin.'+k]=(4+lift*22,0,0);p['Foot.'+k]=(-5-lift*10,0,0);p['UpperArm.'+k]=(s*sn*22-8,0,s*4);p['Forearm.'+k]=(-16-lift*11,0,s*-4)
    gait.append((1+i*4,p))
clip('Walk',gait,True)
# Windup raises both stone fists. Slam has a separate downswing, weight shift and recovery.
clip('Windup',[(1,ready),(8,{P:(-2,-8,-12,0,.015,-.102),C:(11,-11,-25),H:(-12,17,25),'UpperArm.R':(-75,-22,-24),'Forearm.R':(-60,0,-15),'UpperArm.L':(-69,22,27),'Forearm.L':(-65,0,11),'Thigh.L':(-24,0,0),'Thigh.R':(-18,0,0),'Shin.L':(30,0,0),'Shin.R':(25,0,0)}),(21,{P:(6,1,-5,0,.020,.045),C:(24,0,-7),H:(-18,0,5),'UpperArm.R':(-157,-27,-18),'Forearm.R':(-23,0,-11),'UpperArm.L':(-154,23,15),'Forearm.L':(-27,0,12),'Thigh.L':(-15,0,8),'Thigh.R':(-16,0,-7),'Shin.L':(14,0,0),'Shin.R':(12,0,0)})])
wind={P:(6,1,-5,0,.020,.045),C:(24,0,-7),H:(-18,0,5),'UpperArm.R':(-157,-27,-18),'Forearm.R':(-23,0,-11),'UpperArm.L':(-154,23,15),'Forearm.L':(-27,0,12),'Thigh.L':(-15,0,8),'Thigh.R':(-16,0,-7),'Shin.L':(14,0,0),'Shin.R':(12,0,0)}
clip('Slam',[(1,wind),(4,{P:(25,0,-6,0,-.098,-.22),C:(26,0,-4),H:(-12,0,5),'UpperArm.R':(-69,-7,-14),'Forearm.R':(-10,0,4),'UpperArm.L':(-70,8,15),'Forearm.L':(-14,0,-5),'Thigh.L':(-39,0,6),'Thigh.R':(-37,0,-7),'Shin.L':(61,0,0),'Shin.R':(58,0,0)}),(8,{P:(29,0,0,0,-.120,-.30),C:(19,0,1),H:(-6,0,3),'UpperArm.R':(-47,-10,-9),'Forearm.R':(-4,0,-4),'UpperArm.L':(-49,15,10),'Forearm.L':(-7,0,2),'Thigh.L':(-40,0,7),'Thigh.R':(-41,0,-8),'Shin.L':(69,0,0),'Shin.R':(68,0,0)}),(18,ready)])
clip('Hit',[(1,ready),(4,{P:(-10,8,-9,0,.040,-.06),C:(-12,-18,-13),H:(11,12,10),'UpperArm.R':(26,-17,-21),'Forearm.R':(-26,0,-9),'UpperArm.L':(15,19,15),'Forearm.L':(-29,0,10),'Shin.R':(15,0,0),'Shin.L':(19,0,0)}),(9,ready)])
clip('Death',[(1,ready),(8,{P:(25,9,-12,0,-.021,-.285),C:(16,10,-17),H:(-17,-3,10),'UpperArm.R':(-32,-13,-24),'UpperArm.L':(-32,23,16),'Forearm.R':(-34,0,-22),'Forearm.L':(-41,0,22),'Thigh.R':(-44,0,0),'Thigh.L':(-45,0,0),'Shin.R':(63,0,0),'Shin.L':(60,0,0)}),(16,{P:(43,11,8,0,-.09,-.52),C:(30,8,9),H:(-8,11,4),'UpperArm.R':(-38,-8,-19),'UpperArm.L':(-27,25,13),'Forearm.R':(-18,0,8),'Forearm.L':(-27,0,13),'Thigh.R':(-53,0,0),'Thigh.L':(-47,0,0),'Shin.R':(73,0,0),'Shin.L':(70,0,0)}),(33,{P:(70,5,6,0,-.29,-.81),C:(11,9,12),H:(14,15,-9),'UpperArm.R':(-66,-18,12),'UpperArm.L':(-50,25,16),'Forearm.R':(-36,0,10),'Forearm.L':(-23,0,13),'Thigh.R':(-53,0,0),'Thigh.L':(-47,0,0),'Shin.R':(81,0,0),'Shin.L':(76,0,0)})])
finish('dochul-guardian',rig,monster)
