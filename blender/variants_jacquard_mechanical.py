"""WMZ1024L, shaft/gearbox input option, public brochure reconstruction.

All 1024 nominal control positions are retained. 2048 paired hooks, 32x32
packing and one heddle per control position are explanatory selections, not
verified WMZ factory internals. Hook-pair selection is conditional, never a
permanent odd/even assignment. Mechanical torque and selection are separate.
"""

def jm_tag(o,**values):
    for k,v in values.items():o[k]=v
    return o


def jm_materials():
    for k,c,metal,rough in [('jm_blue',(.035,.25,.56),.28,.37),('jm_pcb',(.035,.30,.16),.08,.56),('jm_signal',(.15,.60,.75),0,.5),('jm_harness',(.78,.68,.16),0,.67),('jm_warp',(.91,.80,.47),0,.72)]:
        if k not in M:M[k]=mat(k,c,metal,rough)


def jm_motion(parent,key,label,loc,motion,amplitude=0,bank=None,turns=None):
    g=load(parent,key,label,loc)
    jm_tag(g,stationMotion=motion,motionAmplitude=float(amplitude),motionSpeed=1.0)
    if bank is not None:g['jacquardBank']=bank
    if turns is not None:g['motionTurnsPerPick']=turns
    return g


def jm_finish(g):
    for c in list(g.children):
        if c.type=='EMPTY':jm_finish(c)
    _s3_unit_finish(g)


def jm_clone(proto,parent,old,key,loc,index,tag):
    mapping={}
    for o in [proto,*proto.children_recursive]:
        n=o.copy();n.data=o.data if o.type=='MESH' else None;n.name=o.name.replace(old,key)
        bpy.context.collection.objects.link(n);mapping[o]=n
        if o.get('driveAnchorId'):n['driveAnchorId']=o['driveAnchorId'].replace(old,key)
    for o,n in mapping.items():n.parent=parent if o==proto else mapping[o.parent]
    n=mapping[proto];n.location=loc;n[tag]=index
    n['label']=proto['label'].replace('第1控制位',f'第{index}控制位')
    return n


def jm_point(parent,key,label,loc):
    n=load(parent,key,label,loc);n['geometricConstraintPoint']=True;return n


def jm_link(parent,key,label,start,end,a,b,r=.00018,material='jm_warp',moving=True,n=8):
    va,vb=Vector(a),Vector(b);delta=vb-va;length=delta.length
    g=load(parent,key,label,tuple((va+vb)/2));g.rotation_euler=Vector((0,0,1)).rotation_difference(delta.normalized()).to_euler()
    # One unit cylinder mesh shared by every yarn segment. The child carries
    # rest length; the parent starts at unit scale for endpoint constraint motion.
    surface=C(g,key+'_surface',(0,0,0),r,1.0,material,'z',label,'material' if r<.002 else 'roller',n)
    surface.scale.z=length
    if moving:
        jm_tag(g,stationMotion='jacquardLink:y',jacquardLinkStart=start,jacquardLinkEnd=end,
               jacquardLinkAxis='y',jacquardLinkRestLength=length)
    return g


def jm_ring(parent,key,loc,outer,inner,thick,ma='steel',axis='x',n=48):
    cache=getattr(jm_ring,'cache',{});jm_ring.cache=cache;spec=(outer,inner,thick,ma,axis,n)
    if spec not in cache:
        vs=[]
        for xx,rr in [(-thick/2,outer),(thick/2,outer),(-thick/2,inner),(thick/2,inner)]:
            for j in range(n):
                a=j*math.tau/n;v=(xx,rr*math.cos(a),rr*math.sin(a))
                if axis=='z':v=(v[1],v[2],v[0])
                vs.append(v)
        fs=[]
        for j in range(n):
            k=(j+1)%n
            fs.extend([(j,k,n+k,n+j),(2*n+j,3*n+j,3*n+k,2*n+k),(j,2*n+j,2*n+k,k),(n+j,n+k,3*n+k,3*n+j)])
        me=bpy.data.meshes.new(key+'_shared');me.from_pydata(vs,[],fs);me.materials.append(M[ma]);me.update()
        for f in me.polygons:f.use_smooth=f.index%4<2
        cache[spec]=me
    return _s3_obj(key,cache[spec],loc,parent,'带真实开口的轮缘或轴套','roller')


def jm_sprocket(parent,key,loc,r,teeth,phase=0,turns=.5):
    g=jm_motion(parent,key,'链轮与偏心曲柄：齿数、相位为示意',loc,'jacquardInput:x',turns=turns)
    g.rotation_euler.x=phase
    jm_ring(g,key+'_rim',(0,0,0),r,r*.70,.014)
    C(g,key+'_hub',(0,0,0),r*.26,.047,'dark','x','链轮轴毂','roller',32)
    for j in range(6):
        a=j*math.tau/6
        p=B(g,key+'_spoke',(0,math.cos(a)*r*.46,math.sin(a)*r*.46),(.013,r*.53,.012),'steel','链轮辐板','roller',.002);p.rotation_euler.x=a
        C(g,key+'_bolt',(-.014,math.cos(a)*r*.51,math.sin(a)*r*.51),.004,.012,'dark','x','轮毂螺栓','roller',6)
    for j in range(teeth):
        a=j*math.tau/teeth
        p=B(g,key+'_tooth',(0,math.cos(a)*(r+.002),math.sin(a)*(r+.002)),(.014,.008,.005),'steel','链轮齿；数量非厂家齿数','roller',.001);p.rotation_euler.x=a
    jm_finish(g);return g


def jm_chain(parent,key,circles,x):
    # Convex envelope of circular pitch loci guarantees exterior tangency.
    cloud=[]
    for cy,cz,r in circles:
        cloud.extend((cy+r*math.cos(j*math.tau/96),cz+r*math.sin(j*math.tau/96)) for j in range(96))
    pts=sorted(set(cloud))
    cross=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0:lower.pop()
        lower.append(p)
    upper=[]
    for p in reversed(pts):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0:upper.pop()
        upper.append(p)
    hull=lower[:-1]+upper[:-1];hull.append(hull[0]);lengths=[math.dist(a,b) for a,b in zip(hull,hull[1:])];length=sum(lengths)
    count=round(length/.012);g=load(parent,key,'闭合滚子链：输入轮、双大轮与张紧轮',(0,0,0));g['driveRole']='transmission'
    g['jacquardChainPath']=[v for yy,zz in hull[:-1] for v in (x,zz,-yy)]
    g['motionPathPerPick']=24/count
    proto=None
    for j in range(count):
        d=j*length/count;k=0
        while d>lengths[k] and k<len(lengths)-1:d-=lengths[k];k+=1
        a,b=hull[k:k+2];t=d/lengths[k];y=a[0]+t*(b[0]-a[0]);z=a[1]+t*(b[1]-a[1]);angle=math.atan2(b[1]-a[1],b[0]-a[0])
        linkkey=key+f'_link_{j+1:03d}'
        if proto is None:
            link=E(linkkey,(x,y,z),g,'实际滚子链节（销轴与两侧链板）','roller')
            C(link,'chain_roller',(0,0,0),.0036,.025,'steel','x','滚子链销轴','roller',12)
            for side in [-1,1]:B(link,'chain_plate',(side*.013,0,0),(.0028,.014,.006),'dark','滚子链内外链板','roller',.001)
            jm_finish(link);proto=link
        else:link=jm_clone(proto,g,key+'_link_001',linkkey,(x,y,z),j+1,'chainLinkIndex')
        link.rotation_euler.x=angle
        jm_tag(link,stationMotion='jacquardChain:path',motionPhase=j/count)
    g['modeledLinkCount']=count
    return g


def jm_head(root):
    g=E('WMZ_head_shell',(0,0,0),root,'WMZ1024L 提花头，图册 A/B/C 对应区段为 745/1029/892 毫米','shell')
    jm_tag(g,nominalBodyDimensionsM=[1.029,.745,.892],dimensionsExcludeExternalDrive=True)
    for x in [-.452,.452]:
        for y in [-.30,.30]:
            B(g,'WMZ_head_foot',(x,y,2.416),(.125,.145,.032),'dark','提花头安装脚板')
            B(g,'WMZ_head_leg',(x,y,2.61),(.065,.065,.36),'dark','黑色机座立柱')
            for dx in [-.040,.040]:
                for dy in [-.048,.048]:C(g,'WMZ_foot_bolt',(x+dx,y+dy,2.438),.006,.016,'steel','z','安装脚螺栓','frame',6)
    for x in [-.482,.482]:B(g,'WMZ_lower_side',(x,0,2.65),(.036,.66,.42),'jm_blue','下部侧罩','shell')
    for y in [-.327,.327]:B(g,'WMZ_lower_crossmember',(0,y,2.49),(.95,.060,.075),'dark','开口机座横梁')
    for y in [-.3725,.3725]:
        B(g,'WMZ_hood_wall',(0,y,2.987),(1.025,.015,.19),'jm_blue','上罩检修门','shell',.006)
        B(g,'WMZ_aluminum_flange',(0,y,2.88),(1.029,.045,.045),'steel','铝合金安装横梁','shell',.004)
        B(g,'WMZ_handle',(0,y*1.06,2.99),(.13,.028,.016),'dark','罩壳开启把手','shell',.004)
    # Bevelled roof panels match the two-fan hood visible in the brochure.
    for sign in [-1,1]:
        y0=sign*.3725;y1=sign*.246;z0=3.082;z1=3.264
        me=bpy.data.meshes.new('WMZ_slope_panel');me.from_pydata([(-.5145,y0,z0),(.5145,y0,z0),(.5145,y1,z1),(-.5145,y1,z1)],[],[(0,1,2,3)]);me.materials.append(M['jm_blue']);me.update()
        ob=_s3_obj('WMZ_sloped_hood',me,(0,0,0),g,'斜面罩板','shell');sol=ob.modifiers.new('薄板厚度','SOLIDIFY');sol.thickness=.008
    for a,b in [(-.5145,-.29),(-.11,.11),(.29,.5145)]:B(g,'WMZ_roof_strip',((a+b)/2,0,3.268),(b-a,.492,.008),'jm_blue','保留风扇开口的顶板','shell',.002)
    for x in [-.20,.20]:
        for yy in [-.168,.168]:B(g,'WMZ_roof_border',(x,yy,3.268),(.18,.156,.008),'jm_blue','风扇开口边框','shell',.002)
    end_profile=[(-.3725,2.892),(.3725,2.892),(.3725,3.082),(.246,3.264),(-.246,3.264),(-.3725,3.082)]
    for x in [-.5065,.5065]:
        mesh=bpy.data.meshes.new('WMZ_hood_end_panel')
        mesh.from_pydata([(0,y,z) for y,z in end_profile],[],[tuple(range(len(end_profile)))])
        mesh.materials.append(M['jm_blue']);mesh.update()
        panel=_s3_obj('WMZ_hood_end',mesh,(x,0,0),g,'斜顶机罩端板','shell')
        thickness=panel.modifiers.new('端板厚度','SOLIDIFY');thickness.thickness=.016;thickness.offset=0
    # Each fan has a through opening around a hub, curved blade segments and wire guard.
    for i,x in enumerate([-.20,.20],1):
        fan=load(root,f'WMZ_cooling_fan_{i}','顶罩散热风扇；非提花主驱动',(x,0,3.271),'rotate:y',2.0)
        C(fan,'fan_hub',(0,0,0),.025,.018,'dark','z','风扇外露轮毂','roller',32)
        for j in range(7):
            a=j*math.tau/7
            p=B(fan,'fan_blade',(.045*math.cos(a),.045*math.sin(a),0),(.055,.021,.003),'dark','散热扇叶','roller',.004);p.rotation_euler.z=a+.40
        for side in [-1,1]:
            B(g,'fan_mounting_edge',(x+side*.082,0,3.270),(.016,.18,.018),'dark','风扇方形座','shell',.002)
            B(g,'fan_mounting_edge',(x,side*.082,3.270),(.15,.016,.018),'dark','风扇方形座','shell',.002)
        for rr in [.032,.048,.064,.078]:T(g,'fan_grille',(x,0,3.288),rr,.0014,'steel','z','风扇金属网罩','shell')
        for a in [0,math.pi/2,math.pi,math.pi*1.5]:P(g,'fan_grille_spoke',[(x,0,3.288),(x+.080*math.cos(a),.080*math.sin(a),3.288)],.0015,'steel','网罩辐条','shell')
    return g


def jm_installation(root):
    g=E('WMZ_installation_reference',parent=root,label='安装架与织机接口示意；非UMUTECH配套织机规格')
    g['evidenceStatus']='inferred_site_installation'
    for x in [-.73,.73]:
        for y in [-.55,.55]:
            B(g,'mount_base',(x,y,.025),(.22,.24,.05),'dark','安装架地脚板')
            B(g,'mount_column',(x,y,1.22),(.075,.075,2.39),'dark','提花头承载立柱')
            for dx in [-.075,.075]:C(g,'foundation_bolt',(x+dx,y,.061),.012,.025,'steel','z','地脚紧固件','frame',6)
    for y in [-.55,.55]:B(g,'support_beam',(0,y,2.35),(1.64,.10,.10),'dark','安装架上承重梁')
    for x in [-.73,.73]:B(g,'support_beam',(x,0,2.35),(.10,1.16,.10),'dark','安装架横梁')
    for x in [-.73,.73]:P(g,'diagonal_brace',[(x,-.52,.24),(x,.52,2.26)],.016,'steel','侧向斜撑')
    # Compact warp-interface fixture, not an invented full branded loom.
    for x in [-.52,.52]:
        B(g,'warp_fixture_column',(x,.70,.57),(.06,.06,1.10),'steel','后经纱导向支架')
        B(g,'warp_fixture_column',(x,-.70,.57),(.06,.06,1.10),'steel','织口参考支架')
    for y in [-.70,.70]:B(g,'warp_guide_beam',(0,y,1.07),(1.10,.065,.08),'steel','固定经线接口参考梁；非实际织机后梁')
    B(g,'spring_anchor',(0,0,.30),(.75,.53,.035),'steel','回复装置底部支承；穿综配置推定')
    # No solid comber board intersects the 1024 moving cords: guides have actual open slots.
    for j in range(33):B(g,'cord_guide_slats',(-.32+j*.020,0,1.54),(.002,.48,.015),'steel','通丝导向分隔片','frame',.0005)
    for y in [-.247,.247]:B(g,'cord_guide_frame',(0,y,1.54),(.70,.012,.025),'dark','通丝导向框')
    return g


def jm_mechanical(root):
    m=motor(root,'WMZ_loom_reference_motor','配套织机主电机示意；不属于WMZ自备动力选项',(-1.27,-.34,.37),'x',.12,.32)
    jm_tag(m,motorInstallation='loom',motorLayoutEvidence='inferred_external_loom_interface',notJacquardIntegralMotor=True)
    # The motor housing stays fixed; only its output is linked to the loom phase.
    out=next(o for o in m.children if o.get('driveAnchorId')=='WMZ_loom_reference_motor_out')
    out['stationMotion']='jacquardInput:x';out['motionTurnsPerPick']=1.0
    if 'spinAxis' in out:del out['spinAxis']
    B(root,'WMZ_motor_base',(-1.27,-.34,.13),(.46,.36,.26),'dark','织机动力接口电机承台')
    for z,tag in [(.37,'lower'),(2.86,'upper')]:
        case=E('WMZ_'+tag+'_gearbox',(-.85,-.34,z),root,'外部直角传动箱；内部齿轮未获公开装配图','shell')
        jm_tag(case,driveAnchorId='WMZ_'+tag+'_gearbox',driveRole='transmission',
               semanticLabel='织机取力端换向箱' if tag=='lower' else '龙头竖轴换向箱')
        B(case,'gearbox_case',(0,0,0),(.22,.19,.20),'dark','直角传动箱外壳','shell')
        for j in range(5):B(case,'case_rib',(0,.104,-.07+j*.035),(.20,.020,.010),'steel','传动箱加强筋','shell',.002)
        for y in [-.070,.070]:
            for zz in [-.073,.073]:C(case,'cover_bolt',(-.12,y,zz),.007,.014,'steel','x','传动箱端盖螺栓','shell',6)
        C(case,'oil_plug',(0,0,.11),.012,.020,'steel','z','传动箱加油塞','shell',6)
    inp=jm_motion(root,'WMZ_loom_input','织机侧机械输入轴',(-1.045,-.34,.37),'jacquardInput:x',turns=1)
    C(inp,'input_shaft',(0,0,0),.020,.20,'steel','x','织机输入轴','roller',32)
    C(inp,'input_coupling',(.03,0,0),.042,.085,'orange','x','外部弹性联轴器示意','roller',32)
    shaft=jm_motion(root,'WMZ_vertical_shaft','竖直机械传动轴',(-.85,-.34,1.615),'jacquardInput:y',turns=1)
    C(shaft,'vertical_shaft',(0,0,0),.018,2.49,'steel','z','机械竖轴','roller',32)
    for z in [.72,1.52,2.30]:
        B(root,'shaft_bearing_bracket',(-.78,-.34,z),(.16,.08,.06),'steel','竖轴支承托架')
        jm_ring(root,'shaft_bearing_housing',(-.85,-.34,z),.039,.019,.055,'dark','z')
    top=jm_motion(root,'WMZ_head_input','传动箱至提花头横向输入轴',(-.70,-.34,2.86),'jacquardInput:x',turns=1)
    C(top,'head_input_shaft',(0,0,0),.018,.38,'steel','x','提花头输入轴','roller',32)
    C(top,'head_input_coupling',(-.08,0,0),.036,.08,'orange','x','提花头输入联轴器','roller',32)
    x=-.58
    small=jm_sprocket(root,'WMZ_input_sprocket',(x,-.34,2.86),.047,24,turns=1)
    wheelA=jm_sprocket(root,'WMZ_lift_wheel_A',(x,-.15,3.055),.100,48,turns=.5)
    wheelB=jm_sprocket(root,'WMZ_lift_wheel_B',(x,.15,3.055),.100,48,phase=math.pi,turns=.5)
    jm_sprocket(root,'WMZ_chain_tensioner',(x,.025,2.845),.028,14,turns=1)
    chain=jm_chain(root,'WMZ_main_chain',[(-.34,2.86,.049),(-.15,3.055,.102),(.15,3.055,.102),(.025,2.845,.030)],x)
    # Independent opposed knife banks, both authored at their low position.
    knives=[]
    for bank,y in enumerate([-.15,.15]):
        knife=jm_motion(root,'WMZ_knife_'+('A' if bank==0 else 'B'),'相向运动提刀组 '+('A' if bank==0 else 'B'),(0,0,2.75),'jacquardKnife:y',.080,bank=bank)
        knife['knifeBladeCountIsIllustrative']=True;knives.append(knife)
        for row in range(32):
            yy=(row-15.5)*.014+(-.003 if bank==0 else .003)
            B(knife,'aluminum_lifting_knife',(0,yy,.040),(.685,.0025,.018),'steel','铝合金提刀片；32行布局为原理配置','roller',.0005)
        for xx in [-.355,.355]:B(knife,'knife_side_rail',(xx,0,.04),(.018,.48,.024),'steel','提刀组连接边梁','roller')
        P(knife,'knife_link_crosshead',[(-.64,y,.03),(-.355,y,.03)],.009,'steel','提刀端部连杆连接','roller')
        jm_point(knife,'WMZ_knife_pin_'+str(bank),'提刀连杆下铰点',(-.64,y,.03))
        wheel=wheelA if bank==0 else wheelB
        # Bank B's existing 180 degree phase rotates this local lower pin upward.
        jm_point(wheel,'WMZ_crank_pin_'+str(bank),'链轮偏心销',(-.06,0,-.04))
        C(wheel,'crank_pin',(-.06,0,-.04),.011,.052,'steel','x','偏心销轴','roller',24)
        P(wheel,'eccentric_arm',[(-.045,0,0),(-.045,0,-.04)],.014,'dark','链轮偏心摇臂','roller')
        a=(-.64,y,3.015 if bank==0 else 3.095);b=(-.64,y,2.78)
        jm_link(root,'WMZ_connecting_rod_'+str(bank),'偏心销至提刀的随动连杆','WMZ_crank_pin_'+str(bank),'WMZ_knife_pin_'+str(bank),a,b,.007,'steel',True,20)
    # Exposed service presentation of the actual chain mechanism.
    B(root,'WMZ_chain_backplate',(-.535,0,3.04),(.015,.70,.33),'dark','链轮检修背板，留出提刀横接杆行程','shell')
    return knives


def jm_hook(parent,key,loc,index,bank):
    g=load(parent,key,'第'+str(index)+'控制位配对钩'+bank+'；内部构型示意',loc)
    jm_tag(g,jacquardControlIndex=index,jacquardHookBank=bank,physicalHookCountVerified=False)
    P(g,'hook_stem',[(0,0,.005),(0,0,.155),(0,.003,.166),(0,.006,.166),(0,.006,.151)],.0008,'steel','配对升降钩与上部捕获弯钩','roller')
    P(g,'knife_capture',[(0,0,.039),(0,-.004,.039),(0,-.004,.052)],.0008,'steel','提刀承接钩口','roller')
    jm_finish(g);return g


def jm_selector(parent,key,loc,index):
    g=load(parent,key,'第'+str(index)+'控制位电子选择器（非电机）',loc)
    jm_tag(g,jacquardSelectorIndex=index,actuation='electromagnetic',driveRole='control',selectorConstructionVerified=False)
    B(g,'selector_body',(0,0,0),(.011,.010,.031),'dark','电磁选择组件外形','roller',.001)
    B(g,'selector_contact',(0,.006,.008),(.006,.002,.008),'copper','组件供电接点','roller',.0003)
    P(g,'selector_latch',[(0,-.005,-.010),(0,-.008,-.016),(0,-.008,-.023)],.0007,'steel','选择保持钩示意；不表示WMZ专有内部设计','roller')
    jm_finish(g);return g


def jm_heddle(parent,key,loc,index):
    g=jm_motion(parent,key,'第'+str(index)+'控制位通丝、眼综与单根经纱',(loc[0],loc[1],1.10),'jacquard:y',.080)
    jm_tag(g,jacquardEndIndex=index,selectionAllowsEitherHook=True,selectedHarnessRatio='one_control_to_one_heddle_demo',actualOEMHarnessRatioVerified=False)
    # All 1024 use the same vertical cord and heddle meshes. They pass through
    # the open guide slots as a rigid demonstrator; elasticity is not simulated.
    C(g,'harness_cord',(0,0,.755),.00018,1.43,'jm_harness','z','通丝工作段','material',8)
    C(g,'heddle_upper',(0,0,.047),.00016,.078,'steel','z','眼综上综杆','roller',8)
    C(g,'heddle_lower',(0,0,-.047),.00016,.078,'steel','z','眼综下综杆','roller',8)
    # Clear the 0.18 mm warp radius inside the eye and the neighbouring warp 0.5 mm away.
    eye=[(.000265*math.cos(j*math.tau/24),0,.008*math.sin(j*math.tau/24)) for j in range(25)]
    P(g,'heddle_eye',eye,.00005,'steel','穿经综眼','roller')
    C(g,'return_cord',(0,0,-.39),.00018,.62,'jm_harness','z','回复通丝；下端在导向座中保持重叠','material',8)
    # Moving harness outlet/pulley, one selected output per nominal control.
    C(g,'output_pulley',(0,0,1.435),.0038,.005,'steel','y','双动原理输出滑轮示意','roller',16)
    jm_finish(g);return g


def build_wmz(root):
    jm_materials()
    jm_tag(root,jacquardDrive='loom_mechanical',hookCount=1024,nominalSelectionPositions=1024,
           modeledPairedHooks=2048,pairedHookCountVerified=False,workingEndCount=1024,
           structuralCompleteness=False,selectedHarnessConfiguration='1024 controls / 1024 working heddles; 1:1 demonstration',
           bodyDimensionsM=[1.029,.745,.892],bodyDimensionScope='head only; excludes external gearbox, shafts and support stand',
           integralJacquardMainMotorCount=0,publicReferenceYear=2023,accessPresentation='chain-side maintenance view',
           mechanismScope='OEM chain/shaft scheme; paired-hook packing and detailed harness are explanatory')
    jm_installation(root);jm_head(root);knives=jm_mechanical(root)
    controller=load(root,'WMZ_pattern_controller','纹样控制终端：控制信号，不输出提花机械扭矩',(1.06,-.58,1.30))
    controller['driveRole']='control';controller['actuation']='electronic'
    B(controller,'controller_cabinet',(0,0,-.34),(.32,.19,.83),'white','控制终端支柜','shell')
    B(controller,'hmi_face',(0,-.105,.05),(.31,.024,.29),'dark','花纹控制面板','shell')
    B(controller,'hmi_display',(-.045,-.12,.085),(.185,.006,.16),'glass','花纹及角度显示','shell',.002)
    for ix in range(3):
        for iy in range(4):B(controller,'keypad',(.075+ix*.025,-.125,.14-iy*.035),(.018,.008,.023),'orange','操作按键','shell',.002)
    B(root,'control_support',(1.06,-.58,.45),(.10,.12,.90),'steel','终端安装立柱')
    B(root,'control_foot',(1.06,-.58,.025),(.40,.34,.05),'dark','终端地脚')
    bus=load(root,'WMZ_driver_bus','选针驱动板与组件控制总线',(0,0,3.12));bus['driveRole']='control';bus['actuation']='electronic'
    # Eight illustrative circuit cards, explicitly not the OEM card count.
    bus['cardCountVerified']=False
    for j in range(8):
        x=-.35+j*.10
        B(bus,'driver_card',(x,0,0),(.087,.43,.002),'jm_pcb','选针驱动板位置示意','roller',.001)
        for yy in [-.15,-.05,.05,.15]:
            B(bus,'driver_ic',(x,yy,.004),(.042,.038,.006),'dark','驱动集成电路外形','roller',.001)
            B(bus,'module_connector',(x,yy,-.008),(.070,.014,.012),'white','组件排线接口','roller',.001)
    P(root,'WMZ_control_cable',[(1.06,-.51,1.34),(.73,-.51,1.39),(.73,-.51,3.08),(.50,-.26,3.12)],.012,'jm_signal','花纹控制电缆','frame')
    prototypes={}
    for row in range(32):
        for col in range(32):
            index=col*32+row+1
            # Distinct X for every warp end while retaining a compact 32-row field.
            x=(col-15.5)*.020+(row-15.5)*.0005;y=(row-15.5)*.014
            for bank,knife in enumerate(knives):
                letter='A' if bank==0 else 'B';kind='hook'+letter;key=f'WMZ_hook{letter}_{index:04d}';loc=(x,y+(-.003 if bank==0 else .003),0)
                if kind not in prototypes:prototypes[kind]=jm_hook(knife,key,loc,index,letter)
                else:jm_clone(prototypes[kind],knife,'WMZ_hook'+letter+'_0001',key,loc,index,'jacquardControlIndex')
            key=f'WMZ_selector_{index:04d}';loc=(x,y,3.014)
            if 'selector' not in prototypes:prototypes['selector']=jm_selector(root,key,loc,index)
            else:jm_clone(prototypes['selector'],root,'WMZ_selector_0001',key,loc,index,'jacquardSelectorIndex')
            key=f'WMZ_end_{index:04d}';loc=(x,y,1.10)
            if 'end' not in prototypes:prototypes['end']=jm_heddle(root,key,loc,index)
            else:jm_clone(prototypes['end'],root,'WMZ_end_0001',key,loc,index,'jacquardEndIndex')
            jm_ring(root,'WMZ_return_guide',(x,y,.40),.0025,.0008,.20,'steel','z',12)
            # Shared geometric templates: no per-end unique yarn curve mesh.
            a=(x,.70,1.14);b=(x,y,1.10);c=(x,-.70,1.14)
            jm_point(root,f'WMZ_warp_back_fixed_{index:04d}','固定后经线接口',a)
            jm_point(root,f'WMZ_warp_fell_{index:04d}','固定织口接口',c)
            for part,start,end,p0,p1 in [('back',f'WMZ_warp_back_fixed_{index:04d}',key,a,b),('front',key,f'WMZ_warp_fell_{index:04d}',b,c)]:
                segment=jm_link(root,f'WMZ_warp_{part}_{index:04d}','随眼综升降的实际经纱段',start,end,p0,p1)
                segment['jacquardWarpEndIndex']=index
    # All full populations are checked before export. These checks do not assert OEM fidelity.
    nodes=[root,*root.children_recursive]
    for tag in ['jacquardEndIndex','jacquardSelectorIndex']:
        assert sorted(o[tag] for o in nodes if tag in o)==list(range(1,1025))
    assert len([o for o in nodes if 'jacquardControlIndex' in o])==2048
    assert len([o for o in nodes if o.get('stationMotion')=='jacquardLink:y'])==2050
    return root


BUILDERS={'umutech_wmz1024l':build_wmz}
