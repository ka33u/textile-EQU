"""Two complete selected automatic roving frames, checked 2026-11-25.

FT70D: OEM 192 positions, 16 sections, 8 separately driven 24-position zones.
Autospeed: OEM 24-position minimum, 260 mm, automatic doffer. Its precise
section-motor count is unpublished: one functional drive per rotating system
is explicitly inferred for this small selected configuration. Not OEM CAD.
Exec contract is blender/build_expansion.py. No file/export side effects.
"""

def ri_tag(o, **kw):
    for k,v in kw.items():o[k]=v
    return o


def ri_materials():
    for k,c,m,r in [('rv_mint',(.35,.66,.48),.18,.42),('rv_white',(.78,.81,.81),.24,.42),
                   ('rv_red',(.62,.055,.045),.2,.43),('rv_blue',(.035,.25,.43),.25,.40),
                   ('rv_yarn',(.92,.74,.30),0,.70),('rv_guard',(.33,.39,.43),.1,.3)]:
        if k not in M:M[k]=mat(k,c,m,r)
    guard=M['rv_guard'];guard.diffuse_color=(*guard.diffuse_color[:3],.16)
    for n in guard.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':n.inputs['Alpha'].default_value=.16
    if hasattr(guard,'surface_render_method'):guard.surface_render_method='DITHERED'


def ri_finish(g):
    for c in list(g.children):
        if c.type=='EMPTY':ri_finish(c)
    _s3_unit_finish(g)


def ri_clone(source,parent,oldkey,key,loc,index,side):
    mapping={}
    for old in [source,*source.children_recursive]:
        new=old.copy();new.data=old.data if old.type=='MESH' else None
        new.name=old.name.replace(oldkey,key);bpy.context.collection.objects.link(new);mapping[old]=new
        if old.get('driveAnchorId'):new['driveAnchorId']=old['driveAnchorId'].replace(oldkey,key)
        for tag in ['rovingFlyerIndex','rovingBobbinIndex','rovingDraftIndex','doffPositionIndex']:
            if tag in old:new[tag]=index
        if 'machineSide' in old:new['machineSide']=side
    for old,new in mapping.items():new.parent=parent if old==source else mapping[old.parent]
    g=mapping[source];g.location=loc
    return g


def ri_lathe(parent,key,loc,profile,material,label,n=32):
    cache=getattr(ri_lathe,'cache',{});ri_lathe.cache=cache;tag=(tuple(profile),material,n)
    if tag not in cache:
        vs=[(r*math.cos(j*math.tau/n),r*math.sin(j*math.tau/n),z) for z,r in profile for j in range(n)]
        fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(profile)-1) for j in range(n)]
        fs.extend([tuple(reversed(range(n))),tuple((len(profile)-1)*n+j for j in range(n))])
        me=bpy.data.meshes.new(key+'_shared');me.from_pydata(vs,[],fs);me.materials.append(M[material]);me.update()
        for f in me.polygons:f.use_smooth=len(f.vertices)==4
        cache[tag]=me
    return _s3_obj(key,cache[tag],loc,parent,label,'material')


def ri_hollow(parent,key,loc,profile,inner=.007):
    # Open annular profile: the fibre passage is actual geometry, not a label.
    n=32;path=list(profile)+[(profile[-1][0],inner),(profile[0][0],inner)]
    cache=getattr(ri_hollow,'cache',{});ri_hollow.cache=cache;tag=tuple(path)
    if tag not in cache:
        vs=[(r*math.cos(j*math.tau/n),r*math.sin(j*math.tau/n),z) for z,r in path for j in range(n)]
        fs=[(k*n+j,k*n+(j+1)%n,((k+1)%len(path))*n+(j+1)%n,((k+1)%len(path))*n+j) for k in range(len(path)) for j in range(n)]
        me=bpy.data.meshes.new(key+'_shared');me.from_pydata(vs,[],fs);me.materials.append(M['steel']);me.update()
        for f in me.polygons:f.use_smooth=abs(path[f.index//n][0]-path[(f.index//n+1)%len(path)][0])>.00001
        cache[tag]=me
    return _s3_obj(key,cache[tag],loc,parent,'保留贯通纱孔的锭翼颈及头罩','roller')


def ri_motor(root,key,label,loc,axis='x',r=.11,length=.30,power=None):
    m=motor(root,key,label,loc,axis,r,length,'industrial')
    ri_tag(m,motorLayoutEvidence='inferred_public_reference_layout',driveRevision='8.0')
    if power is not None:m['ratedPowerKW']=power
    # Flange/back plate reaches a structural bearing shelf; not a free-floating motor.
    if axis=='z':
        B(root,key+'_flange_support',(loc[0],loc[1],loc[2]+length*.47),(.32,.34,.035),'steel','竖轴电机安装托板')
        B(root,key+'_support_web',(loc[0],loc[1]+.17,loc[2]/2),(.10,.05,loc[2]),'dark','电机托架至机座')
    else:
        bottom=loc[2]-.86*r
        if loc[2]>2.2:
            B(root,key+'_stand',(loc[0],loc[1],bottom-.035),(.36,.28,.07),'steel','上部驱动承台')
            for dy in [-.10,.10]:B(root,key+'_stand_leg',(loc[0],loc[1]+dy,(bottom-.07)/2),(.05,.05,bottom-.07),'rv_white','上部驱动承台支柱')
        else:B(root,key+'_stand',(loc[0],loc[1],bottom/2),(.36,.28,bottom),'dark','电机承台')
    return m


def ri_pulley(parent,key,loc,r=.036,length=.026):
    g=load(parent,key,'同步带轮外形',loc,'rotate:y',1.3)
    C(g,key+'_hub',(0,0,0),r,length,'steel','z','齿形带轮节圆示意','roller',32)
    for z in [-length*.55,length*.55]:C(g,key+'_lip',(0,0,z),r+.004,.003,'dark','z','带轮挡边','roller',32)
    return g


def ri_belt(parent,key,pts,label):
    g=load(parent,key,label,(0,0,0));e5_strip(g,key+'_ribbon',pts,.016,.002,True,label)
    ri_tag(g,driveRole='transmission',transmissionEvidence='belt_type_verified_route_and_dimensions_inferred')
    return g


def ri_two_pulley_belt(parent,key,c1,c2,r,z,label):
    a=math.atan2(c2[1]-c1[1],c2[0]-c1[0]);pts=[]
    for c,t0 in [(c1,a+math.pi/2),(c2,a-math.pi/2)]:
        for j in range(17):
            t=t0+j*math.pi/16;pts.append((c[0]+r*math.cos(t),c[1]+r*math.sin(t),z))
    return ri_belt(parent,key,pts,label)


def ri_zone_belt(parent,key,x0,x1,y0,y1,z,r=.036):
    pts=[]
    for cx,cy,t0 in [(x1,y1,0),(x0,y1,math.pi/2),(x0,y0,math.pi),(x1,y0,math.pi*1.5)]:
        for j in range(9):
            a=t0+j*math.pi/16;pts.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    return ri_belt(parent,key,pts,'双排锭位闭合齿形带；张紧及实际绕法待装配图')


def ri_flyer(parent,key,index,side,loc,radius=.105):
    g=load(parent,key,'旋转锭翼：空心导纱臂与压掌',loc,'rotate:y',1.7)
    ri_tag(g,rovingFlyerIndex=index,machineSide=side,componentRole='roving_flyer')
    ri_hollow(g,key+'_neck',(0,0,0),[(-.15,.018),(0,.018)])
    # Annular flyer entry retains an actual through hole.
    T(g,key+'_entry',(0,0,.012),.009,.0035,'steel','z','空心锭翼入纱口','roller')
    ri_hollow(g,key+'_entry_cone',(0,0,-.05),[(-.045,.027),(0,.018),(.044,.010)])
    for s in [-1,1]:
        P(g,key+'_leg_'+str(s),[(s*.014,0,-.145),(s*.070,0,-.20),(s*radius,0,-.26),(s*radius,0,-.59)],.0095,'steel','空心导纱臂' if s==1 else '锭翼平衡臂','roller')
    P(g,key+'_presser_arm',[(radius,0,-.55),(radius,.040,-.55),(.066,.055,-.55)],.006,'steel','压掌连接臂','roller')
    B(g,key+'_presser_paddle',(.060,.053,-.55),(.035,.012,.042),'steel','与卷绕表面相邻的压掌','roller',.004)
    C(g,key+'_pulley',(0,0,-.17),.036,.026,'steel','z','锭翼同步带轮','roller',32)
    ri_finish(g);return g


def ri_bobbin(parent,key,index,side,loc,radius=.083,height=.406):
    g=load(parent,key,'旋转筒管与粗纱卷装',loc,'rotate:y',1.95)
    ri_tag(g,rovingBobbinIndex=index,machineSide=side,componentRole='roving_bobbin',
           windingPrinciple='bobbin_flyer_differential_speed',animationRatesAreIllustrative=True)
    C(g,key+'_spindle',(0,0,.24),.009,.57,'steel','z','筒管支承锭杆','roller',24)
    C(g,key+'_tube',(0,0,.24),.024,height+.08,'rv_red','z','粗纱筒管','material',28)
    ri_lathe(g,key+'_roving',(0,0,.245),[(-height/2,.036),(-height/2+.065,radius),(height/2-.065,radius),(height/2,.036)],'cloth','粗纱锥端卷装')
    C(g,key+'_collar',(0,0,.018),.038,.030,'rv_red','z','筒管驱动底座','roller',28)
    C(g,key+'_pulley',(0,0,-.11),.036,.026,'steel','z','筒管同步带轮','roller',32)
    ri_finish(g);return g


def ri_draft(parent,key,index,side,loc,make):
    g=E(key,loc,parent,'三罗拉双皮圈牵伸工位','roller')
    ri_tag(g,rovingDraftIndex=index,machineSide=side)
    for nm,yy,zz,r,speed in [('front',0,0,.018,1.1),('middle',.095,.033,.016,.40),('back',.18,.065,.018,.15)]:
        if make=='FT':r=.016
        rnode=load(g,key+'_'+nm,{'front':'前罗拉','middle':'中罗拉','back':'后罗拉'}[nm],(0,yy,zz),'rotate:x',speed)
        C(rnode,key+'_'+nm+'_lower',(0,0,0),r,.105,'steel','x','牵伸下罗拉','roller',28)
        top=load(g,key+'_'+nm+'_top','随动加压胶辊',(0,yy,zz+2*r),'rotate:x',-speed)
        C(top,key+'_'+nm+'_cot',(0,0,0),r,.096,'black','x','牵伸胶辊','roller',28)
    B(g,key+'_apron',(0,.073,.052),(.068,.09,.012),'black','双皮圈牵伸接触带','roller',.004)
    P(g,key+'_pressure_arm',[(0,-.035,.065),(0,.12,.126),(0,.215,.12)],.011,'rv_mint' if make=='FT' else 'rv_white','牵伸加压摇架','frame')
    for yy,zz in [(0,0),(.095,.033),(.18,.065)]:
        for xx in [-.055,.055]:B(g,key+'_bearing',(xx,yy,zz),(.012,.045,.047),'dark','罗拉轴承支座','frame',.003)
    B(g,key+'_trumpet',(0,.218,.066),(.035,.020,.025),'steel','喂入集束口','frame',.003)
    ri_finish(g);return g


def ri_cabinet(parent,key,x,length,height,color,front=-.86,back=.30):
    g=E(key,(x,0,0),parent,'分层电气及主传动机头','shell');width=back-front
    B(g,key+'_base',(0,(front+back)/2,.12),(length,width,.24),'dark','机头基础','frame')
    for yy in [front,back]:
        B(g,key+'_door',(0,yy,height/2),(length-.025,.032,height-.15),color,'独立检修门','shell',.008)
        B(g,key+'_handle',(length*.30,yy-.025,height*.54),(.020,.035,.16),'dark','门锁把手','shell',.003)
        for zz in [.34,height-.27]:B(g,key+'_hinge',(-length*.42,yy-.02,zz),(.028,.025,.07),'steel','门铰链','shell',.003)
    for xx in [-length/2+.016,length/2-.016]:B(g,key+'_end',(xx,(front+back)/2,height/2),(.032,width,height-.08),'rv_white','机头端面','shell')
    B(g,key+'_roof',(0,(front+back)/2,height),(length,width,.045),'rv_white','机头顶盖','shell')
    for j in range(11):B(g,key+'_vent',(length/2-.004,(front+back)/2,.25+j*.035),(.008,width*.75,.011),'dark','电气柜通风格栅','shell',.001)
    B(g,key+'_screen',(0,front-.025,1.33),(.26,.055,.22),'dark','操作显示器','shell',.006)
    B(g,key+'_screen_glass',(0,front-.055,1.33),(.22,.006,.17),'glass','触控面板','shell',.002)
    C(g,key+'_stop',(.22,front-.05,1.15),.025,.03,'rv_red','y','急停按钮','shell',24)
    ri_finish(g);return g


def ri_can(parent,key,loc,d=.508):
    g=E(key,loc,parent,'对应一锭的熟条筒','material')
    C(g,key+'_body',(0,0,.585),d/2-.012,1.08,'rv_white','z','圆形熟条筒','material',40)
    for z in [.08,1.13]:T(g,key+'_rim',(0,0,z),d/2-.012,.012,'steel','z','条筒加强口圈','material')
    C(g,key+'_cotton',(0,0,1.13),d*.46,.015,'cloth','z','筒内熟条','material',32)
    for x,y in [(-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)]:C(g,key+'_caster',(x,y,.035),.035,.032,'dark','x','条筒脚轮','frame',16)
    ri_finish(g);return g


def ri_frame(root,prefix,n,work,height,sections,make):
    section=work/sections
    outer=-1.37 if make=='FT' else -.9575
    # Separate feet and beams: no giant floor slab beneath the creel.
    for y in [-.88,.33]:B(root,prefix+'_longitudinal_base',(0,y,.13),(work+.1,.12,.20),'dark','纵向机座梁')
    for j in range(sections+1):
        x=-work/2+j*section
        for yy in [-.84,.29]:B(root,prefix+'_section_frame',(x,yy,.74),(.065,.075,1.22),'rv_white','留出锭翼工作腔的节段立柱')
        B(root,prefix+'_section_sill',(x,-.275,.23),(.065,1.2,.10),'rv_white','节段机座横梁')
        for y in [-.86,.31]:C(root,prefix+'_level_foot',(x,y,.025),.065,.05,'dark','z','调平机脚','frame',24)
        # Clear outer doffing travel volume and support both overhead rails.
        if make=='FT' or j%2==0 or j==sections:
            for y in [outer,.31]:B(root,prefix+'_doff_column',(x,y,height/2),(.075,.075,height),'rv_white','自动落纱门形立柱')
            B(root,prefix+'_doff_crosshead',(x,(outer+.31)/2,height-.08),(.08,.31-outer+.075,.16),'rv_white','落纱上横梁')
    for y in [outer,.31]:B(root,prefix+'_overhead_rail',(0,y,height-.07),(work+.08,.075,.14),'rv_white','上部纵向落纱轨')
    for j in range(sections):
        x=-work/2+(j+.5)*section
        deck=E(prefix+'_perforated_deck_'+str(j+1),parent=root,label='保留锭翼颈通孔的上台板',group='shell')
        for a,b in [(-.665,-.605),(-.535,-.305),(-.235,.345)]:
            B(deck,prefix+'_deck_strip',(x,(a+b)/2,1.43),(section-.07,b-a,.06),'rv_white','锭翼台板条','shell',.002)
        for k in range(n//sections):
            xx=-work/2+j*section+(k+.5)*work/n
            for yy in [-.57,-.27]:
                for sx in [-1,1]:B(deck,prefix+'_neck_hole_edge',(xx+sx*(work/n+.070)/4,yy,1.43),((work/n-.070)/2,.070,.06),'rv_white','锭翼颈穿板孔边','shell',.001)
        ri_finish(deck)
        B(root,prefix+'_rear_door',(x,.31,.90),(section-.08,.035,.93),'rv_mint' if make=='FT' else 'rv_white','机后独立传动检修门','shell')
        B(root,prefix+'_lower_guard',(x,-.88,.31),(section-.08,.04,.19),'rv_red','下部安全防护边梁','shell')
        if make=='AS':
            B(root,prefix+'_smoke_guard',(x,-.89,1.04),(section-.09,.006,.63),'rv_guard','透明锭翼区安全罩','shell',.001)
            for z in [.73,1.35]:B(root,prefix+'_window_frame',(x,-.90,z),(section-.08,.026,.024),'dark','透明护罩边框','shell',.002)
        else:
            for z in [.70,1.30]:B(root,prefix+'_open_guard_rail',(x,-.89,z),(section-.08,.035,.035),'steel','锭翼区安全横栏','shell',.003)
    return section


def ri_build(root,prefix,n,work,total,height,make):
    ri_materials();is_ft=make=='FT';sections=16 if is_ft else 2
    ri_tag(root,spindleCount=n,rovingFlyerCount=n,rovingBobbinCount=n,
           selectedLengthM=total,selectedHeightM=height,structuralCompleteness=False,
           selectedGaugeMM=130 if is_ft else 260,positionArrangement='two_staggered_rows',
           motorCountEvidence='21 motors from OEM table' if is_ft else '6 illustrative functional motors; OEM section count unpublished')
    section=ri_frame(root,prefix,n,work,height,sections,make)
    head=1.085 if is_ft else 1.2;tail=1.120 if is_ft else .925
    ri_cabinet(root,prefix+'_head',-work/2-head/2,head,1.92,'rv_mint' if is_ft else 'rv_white')
    ri_cabinet(root,prefix+'_tail',work/2+tail/2,tail,1.72,'rv_mint' if is_ft else 'rv_white')
    outward=load(root,prefix+'_rail_outward','自动落纱时龙筋移出滑台',(0,0,0),'translate:z',.30,.20)
    rail=load(outward,prefix+'_bobbin_rail','龙筋升降与粗纱成形',(0,0,0),'translate:y',.38,.08)
    for y in [-.57,-.27]:B(rail,prefix+'_rail_beam',(0,y,.765),(work,.11,.09),'rv_red','双排筒管龙筋')
    for j in range(sections+1):
        x=-work/2+j*section
        P(rail,prefix+'_rail_carriage',[(x,-.61,.76),(x,-.61,.43),(x,-.04,.43)],.024,'steel','龙筋支承滑架')
        B(outward,prefix+'_linear_guide',(x,-.02,.77),(.04,.06,.77),'steel','升降导轨')
        B(root,prefix+'_outward_slide',(x,-.55 if is_ft else -.30,.28),(.07,1.4 if is_ft else 1.36,.07),'steel','落纱外移直线导轨')
    doff=load(root,prefix+'_doffing_board','上方双排自动落纱梁',(0,0,0),'translate:y',.27,.16)
    hanger=load(doff,prefix+'_tube_carrier','空管吊挂输送与夹持位',(0,0,0),'translate:x',.3,.045)
    for y in [-.57,-.27]:
        B(doff,prefix+'_doff_beam',(0,y,2.94),(work,.10,.09),'rv_white','落纱横梁')
        B(hanger,prefix+'_hanger_track',(0,y,2.88),(work,.038,.035),'steel','吊管输送导轨')
    proto={};positions=[];pitch=work/n
    for i in range(n):
        ix=i+1;side='A' if i%2==0 else 'B';x=-work/2+(i+.5)*pitch;y=-.57 if side=='A' else -.27
        positions.append((x,y))
        for kind,par,loc,creator in [
            ('flyer',root,(x,y,1.55),lambda key:ri_flyer(root,key,ix,side,(x,y,1.55),.107 if is_ft else .098)),
            ('bobbin',rail,(x,y,.82),lambda key:ri_bobbin(rail,key,ix,side,(x,y,.82),.083 if is_ft else .071)),
            ('draft',root,(x,.08,1.67),lambda key:ri_draft(root,key,ix,side,(x,.08,1.67),make))]:
            key=f'{prefix}_{kind}_{ix:03d}'
            if kind not in proto:proto[kind]=creator(key)
            else:ri_clone(proto[kind],par,prefix+'_'+kind+'_001',key,loc,ix,side)
        # A separate tube for every position, mounted at the automatic doffing rail.
        h=load(hanger,f'{prefix}_doff_grip_{ix:03d}','逐锭落纱夹持及备用空管',(x,y,2.80))
        ri_tag(h,doffPositionIndex=ix,machineSide=side)
        C(h,'grip',(0,0,0),.032,.07,'dark','z','吊管夹头','roller',24)
        C(h,'empty_tube',(0,0,-.22),.024,.406,'rv_red','z','对应锭位备用空管','material',24)
        # Four complete can rows, one can per spindle. Pitch along a row is .52 m.
        row=i%4;col=i//4;canx=-work/2+(col+.5)*work/(n//4)
        cany=(1.481+row*.52) if is_ft else (1.64+row*.70)
        cankey=f'{prefix}_can_{ix:03d}'
        if 'can' not in proto:proto['can']=ri_can(root,cankey,(canx,cany,0),.508 if is_ft else .500)
        else:ri_clone(proto['can'],root,prefix+'_can_001',cankey,(canx,cany,0),ix,side)
        yarn=load(root,f'{prefix}_sliver_{ix:03d}','熟条筒至牵伸、锭翼与压掌的连续工艺路径',(0,0,0))
        pts=[(canx,cany,1.14),(canx,cany,1.93),(x,.48,1.93),(x,.298,1.751 if is_ft else 1.753),
             (x,.26,1.751 if is_ft else 1.753),(x,.175,1.719),(x,.08,1.686 if is_ft else 1.688),(x,y,1.565),
             (x,y,1.405),(x+.07,y,1.35),(x+(.107 if is_ft else .098),y,1.29),
             (x+(.107 if is_ft else .098),y,1.0),(x+.070,y+.05,1.0),(x+.060,y+.043,1.0)]
        P(yarn,f'{prefix}_sliver_surface',pts,.0024,'rv_yarn','纤维路径，空心锭翼臂内段为示意','material')
        yarn['stationYarnPath']=[v for p in pts for v in (p[0],p[2],-p[1])]
        ri_finish(h)
    # Creel supports and real hexagonal rollers, not floating sliver lines.
    for j in range(sections+1):
        x=-work/2+j*section
        for yy in [.48,3.04 if is_ft else 3.74]:B(root,prefix+'_creel_post',(x,yy,.965),(.04,.04,1.93),'steel','导条架落地支柱')
        B(root,prefix+'_creel_transverse',(x,1.78 if is_ft else 2.10,1.91),(.035,2.65 if is_ft else 3.30,.035),'steel','导条架横梁')
    for row in range(4):
        yy=(1.481+row*.52) if is_ft else (1.64+row*.70)
        C(root,prefix+'_hex_roller',(0,yy,1.90),.025,work,'steel','x','六角导条辊' if is_ft else '导条架横向导辊','roller',6 if is_ft else 24)
    # Full spindle/bobbin drive populations. Number is sourced for FT70D only.
    zones=8 if is_ft else 1;per=n//zones
    for j in range(zones):
        first=j*per;last=(j+1)*per-1;x0=positions[first][0];x1=positions[last][0];xm=x1
        for kind,par,z,pow,mc in [('flyer',root,1.38,1.8,'锭翼'),('bobbin',rail,.71,3.0,'筒管')]:
            key=f'{prefix}_{kind}_motor_{j+1:02d}'
            m=ri_motor(par,key,f'{mc}节段驱动：'+('每24锭' if is_ft else '全24锭功能示意，节段数量未公开'),(xm,.20,z-.23),'z',.095,.30,pow if is_ft else None)
            m['drivePositionCount']=per;m['assignmentEvidence']='OEM_every_24' if is_ft else 'inferred_minimum_configuration'
            ri_pulley(par,key+'_input',(xm,.20,z),.036)
            ri_two_pulley_belt(par,key+'_transfer',(xm,.20),(xm,-.27),.036,z,'节段电机到齿形带的传力示意')
            ri_zone_belt(par,f'{prefix}_{kind}_belt_{j+1:02d}',x0,x1,-.57,-.27,z)
            for q,(xx,yy) in enumerate([(x0,-.27),(x1,-.57)]):
                idler=ri_pulley(par,key+'_idler_'+str(q+1),(xx,yy,z),.036)
                idler['label']='端部导向张紧轮；位置推定'
    # Drafting has a distinct source motor and real continuous lower-roller shafts.
    dx=-work/2-.36
    ri_motor(root,prefix+'_draft_motor','电子牵伸罗拉驱动',(dx,.08,1.67),'x',.13,.38,5.5 if is_ft else None)
    for k,yy,zz in [('front',.08,1.67),('middle',.175,1.703),('back',.26,1.735)]:
        sh=load(root,prefix+'_draft_shaft_'+k,'牵伸'+k+'纵向传动轴',(0,yy,zz),'rotate:x',1 if k=='front' else .3)
        C(sh,'draft_shaft_surface',(0,0,0),.009,work+.25,'steel','x','连续罗拉传力轴','roller',24)
    # No additional suction motor: selected FT70D suction is optional and unselected.
    ri_motor(root,prefix+'_rail_motor','龙筋独立升降驱动',(-work/2-.48,-.28,.48),'x',.12,.32,3.77 if is_ft else None)
    ri_motor(root,prefix+'_outward_motor','自动落纱龙筋外移驱动',(-work/2-.45,-.64,.23),'x',.065,.20,.37 if is_ft else None)
    ri_motor(root,prefix+'_doff_motor','落纱梁升降驱动',(-work/2-.38,-1.15 if is_ft else -.82,2.98),'x',.10,.28,1.85 if is_ft else None)
    # Transfer drive is explicitly tabulated by Marzoli, but not disclosed by Saurer.
    if is_ft:ri_motor(root,prefix+'_carrier_motor','落纱输送带驱动',(work/2+.44,-1.15,2.88),'-x',.065,.21,.25)
    # Expose guides, carriages and mounting volume without inventing hidden reducers.
    for j in range(sections+1):
        x=-work/2+j*section
        for yy in [-1.37 if is_ft else -.9575,.31]:
            B(doff,prefix+'_doff_slider',(x,yy,2.97),(.11,.12,.22),'dark','落纱梁导向滑块')
            P(doff,prefix+'_doff_arm',[(x,yy,2.97),(x,-.42,2.97)],.026,'steel','落纱梁连接臂')
    # Geometry existence/count assertions do not claim OEM assembly completeness.
    nodes=[root,*root.children_recursive]
    assert sorted(o['rovingFlyerIndex'] for o in nodes if 'rovingFlyerIndex' in o)==list(range(1,n+1))
    assert sorted(o['rovingBobbinIndex'] for o in nodes if 'rovingBobbinIndex' in o)==list(range(1,n+1))
    return root


def build_ft70d(root):
    return ri_build(root,'FT70D',192,24.96,27.165,3.450,'FT')


def build_autospeed(root):
    return ri_build(root,'AS24',24,3.12,5.245,3.408,'AS')


BUILDERS={'marzoli_ft70d_192':build_ft70d,'saurer_autospeed_24_260':build_autospeed}
