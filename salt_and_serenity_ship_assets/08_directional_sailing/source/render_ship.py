import bpy, math, os, sys, random
from mathutils import Vector
from math import sin,cos,pi,sqrt
random.seed(24)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != 'Collection': bpy.data.collections.remove(c)
scene=bpy.context.scene
base=bpy.data.collections.get('Collection');base.name='base'
collections={'base':base}
for key in ('hull','sail','cabin','fishing','livewell','lighting','providence'):
    c=bpy.data.collections.new(key);scene.collection.children.link(c);collections[key]=c
group='base'
def place(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    collections[group].objects.link(o)
    return o
def mat(name,color,rough=.65,metal=0,tex=False,emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emission:
        p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
    if tex:
        coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(8,2,28) if name.startswith('wood') else (7,7,7)
        noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.2;noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.7
        ramp=n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(*[v*.48 for v in color],1)
        ramp.color_ramp.elements[1].position=.8;ramp.color_ramp.elements[1].color=(*[min(1,v*1.25+.018) for v in color],1)
        l.new(coord.outputs['Generated'],mapping.inputs[0]);l.new(mapping.outputs[0],noise.inputs['Vector']);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.035;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
    return m
green=mat('painted deep jade',(.024,.15,.087),tex=True);green2=mat('painted dark forest',(.012,.065,.040),tex=True);green3=mat('weathered jade roof',(.036,.135,.077),tex=True)
wood=mat('wood honey walnut',(.27,.107,.033),tex=True);wood_dark=mat('wood dark walnut',(.078,.023,.008),tex=True);wood_light=mat('wood golden edge',(.44,.191,.050),tex=True)
planks=[mat('wood deck '+str(i),(.25+i*.025,.108+i*.009,.034+i*.006),tex=True) for i in range(5)]
brass=mat('antiqued brass',(.52,.25,.046),.35,.48,True);brass_dark=mat('bronze',(.22,.10,.023),.5,.45);iron=mat('blackened metal',(.085,.10,.095),.52,.6)
cream=mat('weathered ivory canvas',(.76,.55,.30),.85,0,True);cream_light=mat('canvas seam',(.32,.18,.063),.8);teal=mat('teal jellyfish dye',(.024,.43,.43),.75,0,True);teal_light=mat('aquamarine dye',(.14,.63,.60),.7)
rope=mat('hemp rope',(.28,.14,.043),.92,0,True);amber=mat('amber lantern glass',(.98,.44,.055),.3,0,False,1.6);glow=mat('amber window',(.95,.33,.035),.4,0,False,.75)
crystal=mat('Providence crystal',(.075,.69,.63),.26,.18,False,1.15);crystal_dark=mat('crystal facets',(.02,.31,.35),.35,.25,False,.35);water=mat('livewell water',(.035,.32,.38),.25,.15)
black=mat('interior shadow',(.035,.023,.018),.9);white=mat('cream paint',(.8,.67,.45),.75)
def mesh(name,verts,faces,m,bevel=0,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);collections[group].objects.link(o)
    if m: o.data.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    if bevel:
        mod=o.modifiers.new('soft hand-crafted edge','BEVEL');mod.width=bevel;mod.segments=2
        mod=o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o
def cube(name,loc,dim,m,bevel=.025,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=place(bpy.context.object);o.name=name;o.dimensions=dim
    if rot: o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('rounded edges','BEVEL');mod.width=bevel;mod.segments=2
        mod=o.modifiers.new('normals','WEIGHTED_NORMAL')
    return o
def sphere(name,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc);o=place(bpy.context.object);o.name=name;o.scale=scale;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def tube(name,a,b,r,m,r2=None,vertices=12):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)*.5)
    o=place(bpy.context.object);o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def curve(name,points,r,m,cyclic=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=12;c.bevel_depth=r;c.bevel_resolution=2
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for p,co in zip(s.points,points):p.co=(*co,1)
    s.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);collections[group].objects.link(o);o.data.materials.append(m);return o
# Boat shape longitudinal stations bow at +Y.
stations=[(-2.88,.35,.93),(-2.65,.77,.88),(-2.30,1.02,.84),(-1.60,1.17,.80),(-.80,1.23,.78),(0,1.24,.78),(.80,1.17,.82),(1.55,1.01,.88),(2.20,.74,.98),(2.65,.40,1.13),(2.99,.065,1.26)]
def ir(t):
    for (a,w,z),(b,w2,z2) in zip(stations,stations[1:]):
        if a<=t<=b:
            f=(t-a)/(b-a);return w+(w2-w)*f,z+(z2-z)*f
    return (stations[0] if t<stations[0][0] else stations[-1])[1:]
# ring side hull, with separate horizontal courses
def ring(fr):
    return [(s*w*(.51+.49*fr),y*(.82+.18*fr),-.30+(z+.30)*fr+.23*(abs(y)/3)**3*(1-fr)) for s in (1,-1) for y,w,z in (stations if s==1 else stations[::-1])]
rings=[ring(f) for f in [0,.16,.37,.60,.82,1]]
for i in range(len(rings)-1):
    aa,bb=rings[i:i+2];n=len(aa);mesh('curved hull plank course '+str(i),aa+bb,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],green2 if i<2 else green if i%2 else green3,0,True)
mesh('keel underside',rings[0],[tuple(range(len(rings[0])))],wood_dark)
for f in [.20,.43,.67,.94]:
    curve('hull seams',ring(f),.018,wood_dark if f!=.94 else brass,True)
curve('upper carved rail',ring(1),.075,wood_light,True);curve('green bulwark rim',ring(.87),.043,green2,True);curve('brass accent',ring(.78),.018,brass,True)
# deck flat inset
deck=[(s*w*.91,y,z-.12) for s in (1,-1) for y,w,z in (stations if s==1 else stations[::-1])]
mesh('deck underside',deck,[tuple(range(len(deck)))],wood_dark)
for i in range(12):
    x1=-1.12+i*.19;x2=x1+.175
    for j in range(6):
        y1=-2.77+j*.95;y2=min(2.90,y1+.925)
        # clip plank to hull station widths by slice polygon in each interval
        vals=[y1]+[y for y,w,z in stations if y1<y<y2]+[y2]
        seg=[]
        for y in vals:
            w,z=ir(y);lo=max(x1,-w*.9);hi=min(x2,w*.9)
            if lo<hi:seg.append((y,lo,hi,z-.10))
        if len(seg)>1:
            a=[(lo,y,z) for y,lo,hi,z in seg]+[(hi,y,z) for y,lo,hi,z in seg[::-1]]
            mesh('deck plank',a,[tuple(range(len(a)))],random.choice(planks))
# rail stanchions and wooden upper rail
for s in (-1,1):
    for y in [-2.65,-2.10,-1.55,-1,-.45,.1,.65,1.2,1.75,2.25,2.63]:
        w,z=ir(y);x=s*w*.95;tube('rail stanchion',(x,y,z-.06),(x,y,z+.24),.041,wood_dark);sphere('brass stanchion cap',(x,y,z+.24),(.051,.051,.035),brass)
    curve('gunwale upper handrail',[(s*w*.95,y,z+.23) for y,w,z in stations],.054,wood_light)
curve('stern handrail',[(.35,-2.88,1.16),(0,-2.89,1.18),(-.35,-2.88,1.16)],.055,wood_light)
tube('prow stem',(0,2.87,.28),(0,3.13,1.62),.07,wood_dark,.078)
curve('bow brass curl',[(0,2.93,.40),(0,3.02,.9),(0,3.11,1.35),(0,3.08,1.60)],.03,brass)
sphere('prow cap',(0,3.08,1.61),(.11,.11,.07),brass)
# beams and rivets
for y in [-2.37,-1.82,-1.23,-.64,0,.63,1.22,1.79,2.32]:
    w,z=ir(y)
    for s in (-1,1):
        sphere('gunwale rivet',(s*w*.988,y,z-.15),(.042,.05,.045),brass)
# cabin
cab_y=-1.55;cab_w=1.47;cab_l=1.39;floor=.76
cube('cabin wood body',(0,cab_y,1.32),(cab_w,cab_l,1.12),wood_dark,.045)
# individual siding
for k in range(7):
    z=.83+k*.15
    for s in (-1,1):
        cube('cabin side boards',(s*.748,cab_y,z),(.05,1.35,.12),wood,.012)
        cube('cabin front rear boards',(0,cab_y+s*.705,z),(1.45,.046,.12),wood,.012)
for x in [-.75,.75]:
    for y in [cab_y-.70,cab_y+.70]:
        cube('cabin upright',(x,y,1.35),(.10,.10,1.16),wood_light,.02)
# side windows with panes
def side_window(side,y,z,w=.39,h=.37):
    x=side*.782
    cube('window frame',(x,y,z),(.085,w+.10,h+.10),wood_light,.035)
    cube('lit window',(x+side*.047,y,z),(.022,w,h),glow,.025)
    cube('window mullion',(x+side*.065,y,z),(.022,.045,h),wood_dark,.01)
    cube('window crossbar',(x+side*.065,y,z),(.022,w,.042),wood_dark,.01)
def end_window(side,x,z,w=.34,h=.36):
    y=cab_y+side*.735
    cube('window frame',(x,y,z),(w+.09,.084,h+.09),wood_light,.025)
    cube('lit window',(x,y+side*.047,z),(w,.025,h),glow,.018)
    cube('window mullion',(x,y+side*.065,z),(.039,.025,h),wood_dark,.008)
    cube('window crossbar',(x,y+side*.065,z),(w,.025,.04),wood_dark,.008)
for s in (-1,1):
    side_window(s,cab_y-.24,1.42,.37,.38); side_window(s,cab_y+.24,1.42,.35,.38)
    end_window(s,-.44,1.45,.30,.34);end_window(s,.44,1.45,.30,.34)
# stern door
cube('stern door',(0,cab_y-.76,1.26),(.40,.09,.84),wood_light,.025)
cube('door recessed panel',(0,cab_y-.815,1.30),(.29,.018,.66),wood_dark,.014)
sphere('door latch',(.12,cab_y-.842,1.25),(.035,.025,.035),brass)
# slanted cabin roof, wood green panels
for s in (-1,1):
    for j in range(8):
        y=cab_y-.82+j*.215
        vs=[(0,y,2.11),(s*.91,y,1.90),(s*.91,y+.205,1.90),(0,y+.205,2.11)]
        ob=mesh('green roof planks',vs,[(0,1,2,3)],green3,.015)
        mod=ob.modifiers.new('roof board thickness','SOLIDIFY');mod.thickness=.065
    curve('brass eaves',[(s*.925,cab_y-.87,1.91),(s*.925,cab_y+.87,1.91)],.04,brass)
    for y in (cab_y-.87,cab_y+.87):
        curve('roof gable trim',[(0,y,2.13),(s*.93,y,1.91)],.044,wood_light)
curve('roof ridge',[(0,cab_y-.89,2.13),(0,cab_y+.89,2.13)],.045,brass)
# mast and spar
mast_y=.67
tube('main mast',(0,mast_y,.73),(0,mast_y,4.63),.102,wood,.062,16)
for z in [.85,1.04,3.95,4.49]:
    tube('mast bronze bands',(0,mast_y,z),(0,mast_y,z+.085),.110 if z<2 else .086,brass)
sphere('mast top',(0,mast_y,4.67),(.115,.115,.105),brass)
# fore-aft square lug sail with billow and trapezoid
# u=horizontal from stern to bow, v bottom to top.
def sail(u,v,off=0):
    ymin=-.39+.25*v;ymax=2.15-.70*v
    y=ymin+(ymax-ymin)*u
    z=1.53+2.50*v+.20*(u-.5)+.08*sin(pi*u)*(1-v)
    x=.24*sin(pi*u)*sin(pi*v)+.095*(u-.5)*(1-v)+off
    return (x,y,z)
def sail_strip(name,coords,r,m,off=0):
    return curve(name,[sail(u,v,off) for u,v in coords],r,m)
verts=[sail(i/22,j/20) for j in range(21) for i in range(23)]
faces=[(j*23+i,j*23+i+1,(j+1)*23+i+1,(j+1)*23+i) for j in range(20) for i in range(22)]
o=mesh('ivory canvas billowing sail',verts,faces,cream,0,True);mod=o.modifiers.new('canvas thickness','SOLIDIFY');mod.thickness=.014
for v in [0,1,.33,.67]:
    sail_strip('canvas sewn seams',[(i/30,v) for i in range(31)],.011 if v in [0,1] else .006,cream_light,.009)
for u in [0,1]:
    sail_strip('bound edge',[(u,i/30) for i in range(31)],.016,rope,.001)
tube('sail yard',(0,-.25,4.02),(0,1.75,4.24),.065,wood_light,.045)
for y in [-.25,1.75]:sphere('yard brass cap',(0,y,4.02+(y+.25)*.11),(.072,.072,.072),brass)
# logo dome and tentacles, both sides
for side in (-1,1):
    off=.021*side
    coords=[(.50,.56)]+[(.50+.155*cos(a),.56+.14*sin(a)) for a in [pi*i/28 for i in range(29)]]
    # make a smoothly triangulated dome
    dome=[sail(u,v,off) for u,v in coords]
    mesh('teal jellyfish emblem',dome,[(0,i,i+1) for i in range(1,len(dome)-1)],teal)
    sail_strip('jellyfish dome rim',[(.50+.155*cos(a),.56+.14*sin(a)) for a in [pi*i/40 for i in range(41)]],.014,teal_light,off*1.25)
    sail_strip('jellyfish frill',[(.345+i*.31/40,.56+.012*sin(i*pi/5)) for i in range(41)],.013,teal,off*1.3)
    for i in range(6):
        u=.385+i*.046
        sail_strip('jellyfish tendril',[(u+.022*sin(t*2*pi+i*.8)*t,.55-.24*t) for t in [j/25 for j in range(26)]],.012,teal,off*1.4)
# mast pennant
verts=[]
for i in range(17):
    f=i/16
    for k in range(4):
        verts.append((.02+.10*sin(f*pi*3),mast_y-.78*f,4.54-(.20*(1-f))*k/3+.05*sin(f*pi*2)))
faces=[(i*4+j,(i+1)*4+j,(i+1)*4+j+1,i*4+j+1) for i in range(16) for j in range(3)]
o=mesh('green mast pennant',verts,faces,green,0,True);mod=o.modifiers.new('pennant thickness','SOLIDIFY');mod.thickness=.012
# rope riggings with sag, from spar and mast to bow & stern
def sag(name,a,b,sag=.12,r=.018,m=rope):
    a,b=Vector(a),Vector(b);return curve(name,[tuple(a.lerp(b,i/28)-Vector((0,0,sag*sin(pi*i/28)))) for i in range(29)],r,m)
sag('bow stay',(0,mast_y,4.50),(0,2.92,1.44),.14,.022)
sag('stern stay',(0,mast_y,4.42),(0,-2.65,1.19),.18,.018)
for side in [-1,1]:
    sag('shroud',(0,mast_y,4.25),(side*1.13,.18,1.04),.09,.017)
    sag('sheet',sail(0,0),(side*.95,-.62,1.0),.11,.021)
# props
def barrel(x,y,z,scale=1):
    a=.21*scale;h=.47*scale;N=16
    vs=[(x+a*q*cos(i*2*pi/N),y+a*q*sin(i*2*pi/N),z+h*t) for t,q in [(0,.82),(.15,.97),(.5,1),(.85,.97),(1,.82)] for i in range(N)]
    fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for i in range(N) for j in range(4)]
    fs.append(tuple(range(4*N,5*N)));mesh('wood provision barrel',vs,fs,wood,0,True)
    for t,q in [(.17,.97),(.82,.97)]:
        curve('barrel hoops',[(x+a*q*cos(i*2*pi/24),y+a*q*sin(i*2*pi/24),z+h*t) for i in range(24)],.023*scale,brass_dark,True)
    curve('barrel rim',[(x+a*.82*cos(i*2*pi/24),y+a*.82*sin(i*2*pi/24),z+h) for i in range(24)],.018*scale,wood_light,True)
barrel(-.68,1.61,.78,.84);barrel(.69,-.40,.69,.85)
cube('forward storage crate',(.63,1.39,.94),(.43,.58,.37),wood_dark,.031)
for z in [.80,1.06]:
    cube('crate slat',(.63,1.39,z),(.47,.61,.064),wood_light,.015)
# rope fender near stern base
for s in (-1,1):
    y=-1.12;w,z=ir(y)
    curve('hanging rope loop',[(s*(w+.025),y+.19*cos(a),z-.13+.31*sin(a)) for a in [2*pi*i/40 for i in range(40)]],.025,rope,True)
# upgrade additive categories
group='hull'
for s in (-1,1):
    curve('heavy bronze waterline band',[(s*w*(.51+.49*.53),y*(.82+.18*.53),-.30+(z+.30)*.53+.23*(abs(y)/3)**3*(1-.53)) for y,w,z in stations],.053,brass)
    for y in [-2.28,-1.50,-.65,.25,1.10,1.86,2.40]:
        w,z=ir(y)
        curve('vertical brass reinforcement',[(s*w*(.51+.49*f),y*(.82+.18*f),-.30+(z+.30)*f+.23*(abs(y)/3)**3*(1-f)) for f in [.25,.43,.61,.79,.89]],.037,brass_dark)
        for f in [.39,.72]:
            sphere('plating bolt',(s*(w*(.51+.49*f)+.032),y*(.82+.18*f),-.30+(z+.30)*f+.23*(abs(y)/3)**3*(1-f)),(.038,.038,.038),brass)
    for y in [-1.95,.15,1.76]:
        w,z=ir(y)
        sphere('protective rope fender',(s*(w+.05),y,z-.28),(.12,.095,.30),rope)
        for zz in [z-.42,z-.18]:
            curve('fender wrap',[(s*(w+.05)+.12*cos(a),y+.10*sin(a),zz) for a in [i*2*pi/20 for i in range(20)]],.016,wood_dark,True)
group='sail'
# extra ivory bow jib: changes sailing silhouette
def jib(u,v):
    # a triangular pennant-like foresail, one edge extends along bow stay
    y=2.75-1.97*v-(.69*(1-v))*u
    z=1.47+2.8*v+.10*sin(pi*u)*(1-v)
    x=.17*sin(pi*u)*sin(pi*v)+.13*(1-v)*u
    return x,y,z
v=[jib(i/16,j/18) for j in range(19) for i in range(17)]
f=[(j*17+i,j*17+i+1,(j+1)*17+i+1,(j+1)*17+i) for j in range(18) for i in range(16)]
ob=mesh('fore jib upgrade',v,f,cream,0,True);so=ob.modifiers.new('canvas thickness','SOLIDIFY');so.thickness=.014
for u in [0,1]:curve('jib edge',[jib(u,i/32) for i in range(33)],.022,rope)
for side in [-1,1]:
    for u in [.055,.945]:
        sail_strip('upgraded teal sail embroidery',[(u+.014*sin(i*pi/6),i/45) for i in range(46)],.018,teal,side*.023)
    for v in [.045,.955]:
        sail_strip('upgraded gold sail embroidery',[(i/45,v+.013*sin(i*pi/6)) for i in range(46)],.014,brass,side*.022)
group='cabin'
# extensions: raised skylight and bronze chimney, side overhangs, stern canopy
cube('upgraded raised roof skylight',(0,cab_y+.08,2.19),(.54,.72,.22),wood_dark,.04)
cube('green skylight cap',(0,cab_y+.08,2.32),(.62,.81,.08),green3,.025)
for s in [-1,1]:
    cube('skylight amber panes',(s*.283,cab_y+.08,2.20),(.025,.46,.11),glow,.02)
    cube('cabin side storage bumpout',(s*.81,cab_y-.12,1.03),(.31,.69,.44),wood,.03)
    cube('storage compartment lid',(s*.82,cab_y-.12,1.29),(.37,.75,.085),green3,.03)
    cube('storage brass latch',(s*.994,cab_y-.12,1.05),(.035,.14,.10),brass,.02)
tube('upgraded chimney',(.48,cab_y-.47,2.01),(.48,cab_y-.47,2.69),.13,iron)
for z in [2.08,2.62]:
    tube('chimney collar',(.48,cab_y-.47,z),(.48,cab_y-.47,z+.095),.16,brass_dark)
tube('chimney rain cap',(.48,cab_y-.47,2.69),(.48,cab_y-.47,2.75),.19,brass)
group='fishing'
# compact stern crane, extend up/over stern
x=.69;y=-2.28
tube('crane support',(x,y,.76),(x,y,2.45),.085,wood_dark)
for z in [1.02,1.28,2.33]:tube('crane bands',(x,y,z),(x,y,z+.09),.10,brass)
tube('crane boom',(x,y,2.37),(x,-3.36,2.72),.075,wood_light,.055)
tube('boom support',(x,y,1.82),(x,-2.98,2.54),.039,wood_dark)
sphere('crane pulley',(x,-3.36,2.72),(.107,.11,.11),brass)
sag('crane hauling rope',(x,-3.36,2.72),(x,-3.36,1.83),0,.02)
# net bag
for i in range(10):
    a=2*pi*i/10
    pts=[(x+.24*sin(pi*t)*cos(a),-3.36+.24*sin(pi*t)*sin(a),1.83-.48*t) for t in [j/15 for j in range(16)]]
    curve('net mesh hanging strands',pts,.014,rope)
for t in [.22,.40,.58,.76]:
    rr=.24*sin(pi*t);curve('net mesh rings',[(x+rr*cos(a),-3.36+rr*sin(a),1.83-.48*t) for a in [2*pi*i/24 for i in range(24)]],.012,rope,True)
# rod holder opposite midship
cube('fishing rod rack',(-.95,.06,1.00),(.19,.62,.28),wood_dark,.027)
for i in range(3):
    y=-.15+i*.21
    tube('visible fishing rod',(-.95,y,1.0),(-1.18,y-.22,2.02+i*.12),.025,wood_light,.015)
    sphere('reel',(-1.03,y-.05,1.28),(.075,.07,.075),brass)
group='livewell'
# midship port-side tank, no fish
x=.70;y=.20
cube('livewell reinforced housing',(x,y,.98),(.75,.76,.48),green2,.06)
cube('livewell empty blue water',(x,y,1.205),(.56,.57,.026),water,.035)
for xx in [x-.334,x+.334]:cube('livewell brass framed sides',(xx,y,1.24),(.09,.76,.105),brass,.023)
for yy in [y-.334,y+.334]:cube('livewell brass framed ends',(x,yy,1.24),(.68,.09,.105),brass,.023)
for t in [-.17,.14]:
    curve('empty livewell water ripple',[(x+.20*cos(a),y+t+.065*sin(a),1.224) for a in [2*pi*i/24 for i in range(24)]],.009,teal_light,True)
group='lighting'
def lantern(name,x,y,z):
    cube(name+' warm glass',(x,y,z),(.22,.22,.29),amber,.04)
    for xx in [-.12,.12]:
        for yy in [-.12,.12]:
            tube('lantern bronze corner',(x+xx,y+yy,z-.16),(x+xx,y+yy,z+.16),.021,brass_dark)
    cube('lantern cap',(x,y,z+.17),(.31,.31,.062),brass,.023)
    cube('lantern base',(x,y,z-.17),(.28,.28,.06),brass,.026)
    sphere('lantern top finial',(x,y,z+.22),(.058,.058,.055),brass)
for s in [-1,1]:
    x=s*.95;y=-1.96;tube('stern lantern post',(x,y,.87),(x,y,2.66),.055,wood_dark)
    tube('post top arm',(x,y,2.60),(x+s*.20,y,2.60),.04,brass)
    lantern('stern gold lamp',x+s*.20,y,2.39)
# bow lantern
x=0;y=2.58;tube('bow lamp stem',(x,y,1.10),(x,y,1.57),.047,wood_dark);lantern('bow lantern',x,y,1.79)
group='providence'
# green and gold focus on port bow with crystal
x=-.65;y=1.33
cube('crystal bronze pedestal',(x,y,.99),(.44,.44,.34),wood_dark,.04)
cube('focus copper setting',(x,y,1.17),(.53,.50,.095),brass,.038)
for i in range(6):
    a=i*pi/3;xx=x+.23*cos(a);yy=y+.23*sin(a)
    tube('rising brass prong',(xx,yy,1.19),(x+.17*cos(a),y+.17*sin(a),1.48),.027,brass)
# facets
vs=[(x,y,1.12),(x,y,1.90)]+[(x+.23*cos(i*pi/3),y+.23*sin(i*pi/3),1.44) for i in range(6)]
faces=[(0,2+i,2+(i+1)%6) for i in range(6)]+[(1,2+(i+1)%6,2+i) for i in range(6)]
ob=mesh('six facet magical turquoise crystal',vs,faces,crystal)
ob.data.materials.append(crystal_dark)
for i,p in enumerate(ob.data.polygons):p.material_index=1 if i%3==0 else 0
for z,r in [(1.45,.35),(1.54,.31)]:
    curve('magical armillary ring',[(x+r*cos(a),y+r*sin(a),z+.09*sin(a)) for a in [i*2*pi/36 for i in range(36)]],.025,brass,True)
# lighting and camera in world collection
group='base'
world=bpy.data.worlds.new('Ocean daylight world');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.38,.52,.59,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48
def area(name,loc,power,color,size):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1.4))-o.location).to_track_quat('-Z','Y').to_euler()
area('warm key',(-4,-5,8),920,(1,.77,.52),5)
area('sky blue fill',(5,2,7),320,(.50,.72,1),6)
area('gold rim',(-3,6,7),780,(1,.82,.54),4)
camd=bpy.data.cameras.new('orthographic camera');cam=bpy.data.objects.new('orthographic camera',camd);scene.collection.objects.link(cam);scene.camera=cam;camd.type='ORTHO';camd.ortho_scale=8.5
scene.render.engine='CYCLES';scene.cycles.samples=64;scene.cycles.use_denoising=False
scene.render.resolution_x=384;scene.render.resolution_y=384;scene.render.resolution_percentage=100;scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8';scene.render.image_settings.compression=75
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - High Contrast';scene.view_settings.exposure=-.14
# outputs by camera orientation; render holdout base for overlay masks.
dirs=['n','ne','e','se','s','sw','w','nw']
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'renders')
light_positions={obj.name:obj.location.copy() for obj in scene.objects if obj.type=='LIGHT'}
def camera(i):
    th=i*pi/4;cam.location=(9*sin(th),-9*cos(th),6.7);cam.rotation_euler=(Vector((0,0,1.70))-cam.location).to_track_quat('-Z','Y').to_euler()
    # A consistent art-directed light rig follows the camera; this avoids a flash/dark shift at heading changes.
    delta=(i-6)*pi/4
    for name,p in light_positions.items():
        o=bpy.data.objects[name];o.location=(p.x*cos(delta)-p.y*sin(delta),p.x*sin(delta)+p.y*cos(delta),p.z);o.rotation_euler=(Vector((0,0,1.4))-o.location).to_track_quat('-Z','Y').to_euler()
def set_layer(active):
    for k,c in collections.items():
        lc=bpy.context.view_layer.layer_collection.children.get(c.name)
        lc.exclude=(active not in (k,'all') and k!='base')
        lc.holdout=(k=='base' and active not in ('base','all'))
def render(active,i):
    set_layer(active);camera(i)
    p=os.path.join(out,active,dirs[i]+'.png');os.makedirs(os.path.dirname(p),exist_ok=True)
    scene.render.filepath=p
    bpy.ops.render.render(write_still=True)
    print('RENDERED',active,dirs[i],flush=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args and args[0]=='preview':
    scene.render.resolution_x=640;scene.render.resolution_y=640;scene.cycles.samples=96
    render('all',6)
    render('base',1)
else:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'../sailing_master.blend'))
    for a in ['base','hull','sail','cabin','fishing','livewell','lighting','providence']:
        for i in range(8):
            render(a,i)
    for i in range(8):render('all',i)
