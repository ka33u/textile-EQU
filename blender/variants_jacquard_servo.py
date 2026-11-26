"""Jiabao NKC 2880, independent head servo and complete selected harness.

OEM technical table, dimension sketch and photographs: product800286.html.
2880 selectable ends are fully represented; support stand, threading, lift diagram,
cam profiles and return-spring dimensions are reconstruction, not OEM CAD.
Blender metres, Z up. Custom jacquard motion metadata follows the viewer contract.
"""

def _jb_materials():
    for k,c,metal,rough in [('jb_grey',(.43,.50,.51),.25,.37),('jb_cover',(.105,.14,.15),.16,.42),
        ('jb_gold',(.82,.56,.08),.1,.6),('jb_cord',(.86,.72,.18),.02,.72),
        ('jb_warp',(.50,.35,.18),.0,.8),('jb_pcb',(.025,.18,.24),.1,.42),
        ('jb_signal',(.03,.46,.69),.1,.38),('jb_green',(.10,.56,.28),.1,.38),
        ('jb_red',(.58,.03,.02),.1,.36)]:
        if k not in M:M[k]=mat(k,c,metal,rough)


def _jb_motion(parent,id,label,loc,kind,amplitude=.0,bank=None):
    g=load(parent,id,label,loc)
    g['stationMotion']=kind;g['motionAmplitude']=float(amplitude)
    if bank is not None:g['jacquardBank']=int(bank)
    if kind.startswith('jacquardInput:'):g['motionTurnsPerPick']=.5;g['motionDirection']=1
    return g


def _jb_wire(parent,name,pts,r,ma,label,group='yarn',n=5):
    """Mesh wires avoid thousands of context-dependent Blender primitive operators."""
    if not hasattr(_jb_wire,'cache'):_jb_wire.cache={}
    org=Vector(pts[0]);rel=[Vector(p)-org for p in pts]
    key=(tuple(tuple(round(v,7) for v in p) for p in rel),r,ma,n)
    mesh=_jb_wire.cache.get(key)
    if mesh is None:
        vs=[];fs=[]
        for i,p in enumerate(rel):
            tangent=(rel[min(i+1,len(rel)-1)]-rel[max(i-1,0)]).normalized()
            u=tangent.cross(Vector((1,0,0)))
            if u.length<.001:u=tangent.cross(Vector((0,1,0)))
            u.normalize();v=tangent.cross(u).normalized()
            vs.extend(tuple(p+r*(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*v)) for j in range(n))
        for i in range(len(rel)-1):
            for j in range(n):fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(vs,[],fs);mesh.materials.append(M[ma]);mesh.update()
        for f in mesh.polygons:f.use_smooth=True
        _jb_wire.cache[key]=mesh
    return _s3_obj(name,mesh,tuple(org),parent,label,group)


def _jb_prism(root,name,x,thick,yz,ma,label,group='frame'):
    vs=[(xx,yy,zz) for xx in [-thick/2,thick/2] for yy,zz in yz];n=len(yz)
    fs=[tuple(range(n-1,-1,-1)),tuple(n+i for i in range(n))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(vs,[],fs);mesh.materials.append(M[ma]);mesh.update()
    return _s3_obj(name,mesh,(x,0,0),root,label,group)


def _jb_cam(parent,name,x,phase):
    n=64;yz=[]
    for j in range(n):
        a=j*math.tau/n;r=.142+.025*math.cos(2*a+phase)+.010*math.cos(4*a+phase)
        yz.append((r*math.cos(a),r*math.sin(a)))
    return _jb_prism(parent,name,x,.026,yz,'steel','整体共轭凸轮的原理轮廓：非原厂加工曲线','roller')


def _jb_reference_stand(root):
    stand=E('JBNKC_reference_stand',(0,0,0),root,'安装与穿综参考支架：非原厂配套织机','frame')
    stand['referenceGeometry']=True;stand['dimensionsEvidence']='illustrative_installation_not_OEM_stand'
    for x in [-.9205,.9205]:
        for y in [-.53,.53]:
            B(stand,'stand_column',(x,y,1.235),(.10,.10,2.47),'jb_cover','参考安装立柱','frame',.006)
            B(stand,'stand_base',(x,y,.06),(.32,.29,.08),'steel','参考地脚','frame',.012)
            for dx in [-.105,.105]:C(stand,'foundation_bolt',(x+dx,y,.12),.012,.045,'steel','z','地脚螺栓','frame',6)
            P(stand,'diagonal_brace',[(x,y,1.55),(x*.42,y,2.39)],.023,'jb_grey','参考支架斜撑','frame')
        B(stand,'stand_crossmember',(x,0,2.39),(.14,1.25,.12),'jb_cover','参考承重横梁','frame')
    for y in [-.53,.53]:B(stand,'stand_lower_beam',(0,y,.25),(1.95,.075,.085),'jb_cover','下部回综参考梁','frame')
    for z,label in [(1.72,'穿孔目板：示例穿综分布'),(.25,'回综弹簧下固定板')]:
        B(stand,'harness_board',(0,0,z),(1.98,.38,.025),'jb_grey',label,'frame',.005)
    return stand


def _jb_end(root,index,col,row,column_module):
    # 120 positions along the head, 24 OEM-published longitudinal columns.
    hx=-1.08+(col+.5)*1.72/120;hy=-.456+(row+.5)*.912/24
    wx=-.925+(index-.5)*1.85/2880;wy=(row-11.5)*.012
    eyez=1.035;lift=.060+.040*row/23
    g=_jb_motion(root,f'JBNKC_end_{index:04d}',f'{index:04d} 号工作通丝与综眼',(wx,wy,eyez),'jacquard:y',lift)
    g['jacquardEndIndex']=index;g['jacquardColumn']=row+1;g['jacquardRow']=col+1
    g['jacquardAvailableKnifeBanks']=[0,1];g['exampleHarnessAssignment']=True
    g['liftingCondition']='conditional_double_lift_selection_and_high_hold_transfer'
    # The animated end is positioned initially at its lowest demonstration position.
    ptop=(hx-wx,hy-wy,2.96-eyez)
    pboard=(0,0,1.745-eyez)
    cordpoints=[Vector(p) for p in [ptop,((ptop[0])*.62,(ptop[1])*.56,2.20-eyez),pboard,(0,0,1.265-eyez)]]
    for pa,pb in zip(cordpoints,cordpoints[1:]):
        vec=pb-pa;mid=(pa+pb)/2
        seg=C(g,'complete_harness_cord_segment',tuple(mid),.00075,1.0,'jb_cord','z','完整通丝三段之一：共享单位网格','yarn',6)
        seg.scale.z=vec.length;seg.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    for bank,dy in [(0,-.008),(1,.008)]:
        hook=_jb_wire(g,'conditional_lifting_hook',[(ptop[0],ptop[1],ptop[2]-.015),(ptop[0],ptop[1]+dy,ptop[2]+.02),(ptop[0],ptop[1]+dy,ptop[2]+.105),(ptop[0]+.005,ptop[1]+dy,ptop[2]+.105),(ptop[0]+.005,ptop[1]+dy,ptop[2]+.086)],.0008,'steel','双提刀条件选留钩示意，非原厂组件内部复制','roller')
        hook['conditionalKnifeBank']=bank
    _jb_wire(g,'upper_heddle',[(0,0,1.265-eyez),(0,0,.009)],.0007,'steel','钢综上杆','roller')
    # Eye plane is X/Z, warp passes through in the Y direction.
    _jb_wire(g,'heddle_eye',[(.0024*math.cos(j*math.tau/16),0,.006*math.sin(j*math.tau/16)) for j in range(17)],.0005,'steel','综眼','roller',5)
    _jb_wire(g,'lower_heddle',[(0,0,-.009),(0,0,.405-eyez)],.0007,'steel','钢综下杆与回综导杆','roller')
    # Fixed return spring remains attached to the lower board; elastic deformation is not claimed.
    springpts=[(wx+.0025*math.cos(j*math.tau/10),wy+.0025*math.sin(j*math.tau/10),.27+j*.30/100) for j in range(101)]
    _jb_wire(root,'return_spring',springpts,.00045,'steel','每工位回综弹簧：非实物弹簧参数','frame',4)
    # Upstream/downstream endpoints stay fixed while each eye independently rises.
    # All 5760 segments share one unit-length mesh; the child holds rest length.
    eye=Vector((wx,wy,eyez))
    for side,yy in [('in',-.55),('out',.55)]:
        fixed=Vector((wx,yy,eyez-.01))
        endpoint=load(root,f'JBNKC_warp_{index:04d}_{side}_fixed','固定经纱端：参考窗口',tuple(fixed))
        endpoint['referenceGeometry']=True
        start,end=(fixed,eye) if side=='in' else (eye,fixed)
        vec=end-start;mid=(start+end)/2
        segment=load(root,f'JBNKC_warp_{index:04d}_{side}','固定纱端—动态综眼经纱段',tuple(mid))
        segment['stationMotion']='jacquardLink:y';segment['jacquardLinkRestLength']=vec.length
        segment['jacquardLinkStart']=endpoint['driveAnchorId'] if side=='in' else g['driveAnchorId']
        segment['jacquardLinkEnd']=g['driveAnchorId'] if side=='in' else endpoint['driveAnchorId']
        segment['jacquardWarpEndIndex']=index
        segment.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
        strand=C(segment,'linked_warp_segment',(0,0,0),.00045,1.0,'jb_warp','z','跟随综眼形成梭口的经纱段','yarn',6)
        strand.scale.z=vec.length
    # Selection seat is NOT an electric motor or an extra numbered harness output.
    selector=E('JBNKC_selector_position',(hx+.22,0,0),column_module,'电子选针位置：内部电磁组件未按BOM复刻','frame')
    selector['selectionEndIndex']=index;selector['actuation']='electromagnetic';selector['notMotor']=True
    B(selector,'selector_seat',(0,0,0),(.011,.025,.065),'jb_cover','选针位置外包络','frame',.001)
    C(selector,'selection_pin',(0,0,-.043),.0011,.025,'steel','z','选针针杆','frame',8)


def build_jiabao_nkc_2880_servo(root):
    _jb_materials()
    root['jacquardDrive']='independent_servo';root['hookCount']=2880
    root['publishedLongitudinalColumnCount']=24;root['demonstrationPositionsPerColumn']=120
    root['headDimensionReferenceA']=2.600;root['headDimensionReferenceB']=1.298;root['headDimensionReferenceC']=1.215
    root['headDimensionReferenceD']=2.100;root['headDimensionReferenceE']=.9205
    root['dimensionScope']='NKC尺寸表第一档用于2880展示参考；厂方未逐针数标注对应，匹配属推定；支架与穿综另为展示设定'
    root['demonstrationWeave']=True;root['camProfileVerified']=False;root['jacquardMotionPhase']='example_half_input_turn_per_pick_not_OEM_ratio'
    root['selectedMotorCount']=1;root['signalIsNotMechanicalDrive']=True
    stand=_jb_reference_stand(root)
    head=E('JBNKC_head',(0,0,0),root,'NKC 2880 机头总成','frame')
    # 2.6 m selected head footprint; low-profile box wall plates with lifting holes.
    for y in [-.599,.599]:
        B(head,'long_base_wall',(0,y,2.655),(2.60,.085,.37),'jb_grey','整体箱式墙板','frame',.016)
        for x in [-1.22,1.22]:
            B(head,'lifting_lug',(x,y,2.87),(.15,.085,.17),'jb_grey','墙板吊装耳','frame',.033)
            C(head,'lifting_eye',(x,y-.048 if y<0 else y+.048,2.886),.037,.008,'dark','y','吊装孔外观','frame',28)
        for x in [-1.19,-.76,-.26,.25,.75,1.19]:
            for z in [2.54,2.77]:C(head,'frame_bolt',(x,y+(-.048 if y<0 else .048),z),.012,.016,'steel','y','箱式墙板紧固件','frame',6)
    for x in [-1.25,1.25]:
        B(head,'base_cross_end',(x,0,2.64),(.085,1.20,.32),'jb_grey','端部承重横梁','frame',.012)
        B(head,'end_access_cover',(x+(-.047 if x<0 else .047),0,2.68),(.016,.56,.19),'jb_cover','端部检修盖板','shell',.009)
    for x in [-.9205,.9205]:
        for y in [-.53,.53]:
            B(head,'adjustable_mounting_foot',(x,y,2.46),(.27,.24,.045),'jb_grey','NKC安装底脚','frame',.012)
            C(head,'mounting_stud',(x,y,2.505),.023,.07,'steel','z','机头安装固定螺栓','frame',6)
    # Low sloped hood and small end cam box reproduce the recognizable official silhouette.
    profile=[(-.56,2.88),(-.31,3.57),(-.13,3.665),(.25,3.665),(.47,3.46),(.51,2.88)]
    for x in [-1.145,.72]:_jb_prism(head,'sloped_end_frame',x,.055,profile,'jb_grey','斜顶端部机架','frame')
    for seg in range(5):
        xx=-1.145+(seg+.5)*1.865/5
        for j in range(len(profile)-1):
            y1,z1=profile[j];y2,z2=profile[j+1];length=math.hypot(y2-y1,z2-z1)
            panel=B(head,'sloped_access_panel',(xx,(y1+y2)/2,(z1+z2)/2),(1.865/5-.012,length,.026),'jb_cover','分块斜顶防护盖','shell',.005)
            panel.rotation_euler.x=math.atan2(z2-z1,y2-y1)
        B(head,'cover_seam',(xx+1.865/10,-.43,3.23),(.012,.025,.70),'steel','盖板压条','shell',.003).rotation_euler.x=-.35
        B(head,'cover_handle',(xx,-.50,2.995),(.11,.022,.023),'dark','上盖拉手','shell',.006)
    # Ventilated electronics covers on both sides of the low base.
    for side in [-1,1]:
        B(head,'electronics_long_cover',(-.23,side*.65,2.65),(1.79,.035,.30),'jb_grey','选针电控检修盖','shell',.009)
        for j in range(5):
            xx=-.98+j*.37
            for z in [2.73+k*.012 for k in range(7)]:B(head,'vent_slot',(xx,side*.672,z),(.105,.009,.005),'dark','电控检修盖通风孔','shell',.001)
        for xx in [-1.04,.58]:B(head,'cover_fastener',(xx,side*.676,2.57),(.018,.012,.025),'steel','盖板锁扣','shell',.002)
    # Servo at the cam-box end, no vertical shaft, bevel reverser or reduction gearbox.
    m=motor(root,'JBNKC_main_servo','机头独立伺服主驱',(1.065,.16,3.285),'-x',.154,.335,'servo')
    m['motorInstallation']='head';m['motorLayoutEvidence']='OEM_product_photograph_and_direct_drive_statement'
    m['motorElectromagneticType']='servo_only_PM_or_induction_not_disclosed'
    output=next(o for o in m.children if o.get('driveAnchorId')=='JBNKC_main_servo_out')
    # Keep all coaxial demonstration inputs in the same +X coordinate basis.
    # The housing faces -X, so its child local X would otherwise reverse the shaft.
    output.parent=root;output.location=(1.065-.65*.335,.16,3.285);output.rotation_euler=(0,0,0)
    output['stationMotion']='jacquardInput:x';output['motionTurnsPerPick']=.5;output['motionDirection']=1
    for key in ['spinAxis','spinSpeed','motionSpeed']:
        if key in output:del output[key]
    B(m,'servo_external_top_box',(-.01,0,.20),(.25,.20,.13),'dark','原厂照片可见的顶置接线外壳','motor',.014)
    for zz in [-.105,-.07,-.035,0,.035,.07,.105]:B(m,'rear_fan_grille',(-.198,0,zz),(.012,.25,.008),'steel','外置风罩格栅，不展示内部转子','motor',.001)
    for yy in [-.095,.095]:B(m,'side_connector',(-.08,yy,.26),(.065,.055,.06),'black','动力/反馈接头外形','motor',.008)
    B(root,'servo_support',(1.06,.16,2.98),(.28,.29,.12),'jb_grey','直驱电机安装托座','frame',.012)
    for side in [-1,1]:B(root,'servo_bracket',(1.07,.16+side*.13,3.055),(.24,.035,.18),'jb_grey','伺服安装加强侧板','frame')
    coupling=_jb_motion(root,'JBNKC_direct_coupling','伺服—凸轮输入同轴联接',(.817,.16,3.285),'jacquardInput:x')
    C(coupling,'coupling_hub',(0,0,0),.063,.14,'steel','x','同轴联接外包络，内部型式未披露','roller',40)
    for j in range(6):
        a=j*math.tau/6;C(coupling,'coupling_bolt',(.065,.047*math.cos(a),.047*math.sin(a)),.006,.018,'steel','x','联接紧固件示意','roller',6)
    camshaft=_jb_motion(root,'JBNKC_camshaft','整体凸轮组输入轴',(-.20,.16,3.285),'jacquardInput:x')
    C(camshaft,'input_camshaft',(0,0,0),.028,1.96,'steel','x','总伺服驱动的凸轮输入轴','roller',32)
    for k,x in enumerate([.74,.78,.82,.86]):_jb_cam(camshaft,'conjugate_cam_disc',x,0 if k<2 else math.pi/2)
    camcover=_jb_prism(root,'cam_box_cover',.737,.038,[(-.19,2.94),(-.24,3.53),(-.12,3.66),(.28,3.61),(.40,3.45),(.40,2.96)],'jb_grey','共轭凸轮箱检修盖','shell')
    for y,z,r in [(-.075,3.52,.075),(-.075,3.04,.075),(.16,3.285,.08)]:
        C(root,'cam_box_bearing_cap',(.767,y,z),r,.027,'jb_grey','x','凸轮/摆臂轴承端盖','shell',40)
        for j in range(4):
            a=math.pi/4+j*math.pi/2;C(root,'cap_screw',(.787,y+r*.78*math.cos(a),z+r*.78*math.sin(a)),.007,.015,'steel','x','轴承盖紧固件','shell',6)
    for y,z in [(-.17,3.08),(-.17,3.56),(.32,3.53),(.32,3.03)]:C(root,'cam_box_bolt',(.765,y,z),.009,.020,'steel','x','凸轮箱盖螺栓','shell',6)
    # Double oscillating shafts and oppositely phased knife frames are visible under the hood.
    for bank,y,z in [(0,-.08,3.50),(1,-.08,3.04)]:
        shaft=load(root,f'JBNKC_rockshaft_{bank}','双摆臂轴 '+str(bank+1),(-.22,y,z))
        shaft['stationMotion']='jacquardRocker:x';shaft['jacquardBank']=bank;shaft['motionAmplitude']=.14;shaft['motionDirection']=1
        C(shaft,'rockshaft',(0,0,0),.024,1.88,'steel','x','双摆臂轴之一','roller',32)
        for xx in [-1.08,.61]:
            C(root,'rockshaft_bearing',(xx,y,z),.046,.09,'jb_grey','x','摆臂轴外轴承座','frame',28)
            arm=B(shaft,'split_rocker_arm',(xx+.22,.09 if bank==0 else -.09,0),(.035,.21,.045),'steel','分体式摆臂原理外形','roller',.008)
            arm.rotation_euler.x=.30 if bank==0 else -.30
        knife=_jb_motion(root,f'JBNKC_knife_{bank}','对向提刀框 '+str(bank+1),(-.22,0,3.035),'jacquardKnife:y',.100,bank)
        knife['knifeFrameGeometry']='illustrative_blade_distribution_not_OEM_blade_count'
        for yy in [-.49,.49]:B(knife,'knife_side_rail',(0,yy,0),(1.81,.022,.037),'steel','提刀框纵梁','roller',.004)
        for xx in [-.88,.88]:B(knife,'knife_end_rail',(xx,0,0),(.026,1.01,.037),'steel','提刀框横梁','roller',.004)
        for row in range(24):B(knife,'lifting_blade',(0,-.456+(row+.5)*.912/24+(-.008 if bank==0 else .008),.023),(1.75,.006,.030),'steel','覆盖各选针列的条件提升刀片示意','roller',.002)
        for side,xx in [('L',-.86),('R',.86)]:
            pa=(xx-.22,-.17,z);pb=(xx-.22,-.49,3.035)
            top=load(shaft,f'JBNKC_link_{bank}_{side}_start','连杆摆臂端参考铰点',(xx,-.09,0))
            bot=load(knife,f'JBNKC_link_{bank}_{side}_end','连杆提刀端参考铰点',(xx,-.49,0))
            for p in [top,bot]:C(p,'link_pin',(0,0,0),.016,.033,'steel','x','连杆铰接轴外形','roller',20)
            vec=Vector(pa)-Vector(pb);mid=(Vector(pa)+Vector(pb))/2
            link=load(root,f'JBNKC_link_{bank}_{side}','摆臂—提刀连杆示意',tuple(mid))
            link['stationMotion']='jacquardLink:y';link['jacquardLinkStart']=top['driveAnchorId'];link['jacquardLinkEnd']=bot['driveAnchorId'];link['jacquardLinkRestLength']=vec.length
            link.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
            C(link,'knife_lift_link',(0,0,0),.009,vec.length,'steel','z','随两端点联动的连杆：非原厂尺寸','roller',20)
    # Control card and synchronous signal cable are non-motor functional endpoints.
    ctrl=load(root,'JBNKC_selector_controller','花型控制与电子选针电路',(-.30,-.55,2.70))
    B(ctrl,'pcb_board',(0,0,0),(1.12,.025,.20),'jb_pcb','选针驱动板外形参考','frame',.003)
    for j in range(10):
        xx=-.50+j*.11
        B(ctrl,'pcb_driver_chip',(xx,-.020,0),(.055,.018,.055),'dark','选针驱动芯片外包络','frame',.002)
        B(ctrl,'pcb_terminal',(xx,-.022,.075),(.078,.025,.034),'jb_green','模块接口端子','frame',.002)
    sync=load(root,'JBNKC_sync_interface','织机—提花机电子同步接口',(-1.17,-.60,2.68))
    sync['actuation']='electronic';sync['notMotor']=True
    B(sync,'sync_box',(0,0,0),(.11,.055,.15),'jb_cover','电子同步接口功能位置','frame',.008)
    P(root,'sync_cable',[(-1.17,-.60,2.68),(-1.32,-.66,2.70),(-1.32,-.66,1.16),(-1.18,-.70,1.16)],.008,'jb_signal','与织机同步的信号线示意，不传递机械动力','frame')
    ref=load(root,'JBNKC_loom_phase_reference','外部织机相位参考（接口示意）',(-1.18,-.70,1.16))
    ref['referenceGeometry']=True;ref['notMotor']=True
    B(ref,'loom_sync_terminal',(0,0,0),(.13,.06,.10),'jb_signal','外部织机同步信号端，非本机电机','frame',.008)
    servo_control=load(root,'JBNKC_servo_controller','独立伺服驱动控制点：安装位置示意',(.93,-.55,2.69))
    servo_control['actuation']='electronic';servo_control['notMotor']=True;servo_control['referenceGeometry']=True
    B(servo_control,'servo_control_interface',(0,0,0),(.18,.055,.15),'jb_pcb','伺服驱动控制功能位置，实物布置未公开','frame',.008)
    P(root,'servo_control_signal',[(-1.17,-.60,2.68),(-.85,-.60,2.68),(.93,-.60,2.69)],.004,'jb_signal','织机相位接口至伺服控制的信号示意','frame')
    P(root,'servo_power_cable',[(1.11,.16,3.48),(1.14,.33,3.51),(1.20,.54,3.0),(.89,.64,2.73)],.013,'black','伺服动力及反馈线外部走向','frame')
    hmi=load(root,'JBNKC_hmi','花型与织机通讯操作屏',(-1.48,-.71,1.40))
    B(hmi,'hmi_stem',(0,0,-.47),(.055,.055,.86),'jb_grey','操作屏参考支架','frame')
    B(hmi,'hmi_case',(0,0,0),(.35,.08,.26),'dark','液晶触摸屏外壳','frame',.014)
    B(hmi,'hmi_screen',(0,-.045,0),(.30,.008,.20),'glass','花型参数触摸显示','frame',.005)
    C(hmi,'hmi_stop',(.12,-.05,-.10),.017,.016,'jb_red','y','操作急停按钮','frame',20)
    # Reference weaving window clarifies the result of shedding without inventing a loom drive.
    for yy in [-.57,.57]:
        C(stand,'warp_guide_roller',(0,yy,1.025),.035,2.0,'steel','x','示例经纱导向位置，非整台织机','frame',32)
        for xx in [-1.03,1.03]:B(stand,'guide_roller_mount',(xx,yy,.98),(.075,.08,.16),'jb_cover','经纱窗口参考支承','frame')
    columns=[]
    for row in range(24):
        hy=-.456+(row+.5)*.912/24
        column=load(root,f'JBNKC_selection_column_{row+1:02d}',f'第{row+1}列选针分配模块（120逻辑位）',(-.22,hy,3.17))
        column['selectionColumn']=row+1;column['selectedPositionCount']=120;column['actuation']='electromagnetic';column['notMotor']=True
        column['moduleGroupingEvidence']='illustrative_control_distribution_not_OEM_module_BOM'
        B(column,'selection_distribution_rail',(0,0,.042),(1.74,.026,.018),'jb_pcb','按24列组织的逻辑选针分配模块','frame',.003)
        columns.append(column)
    # Independent selectable ends, not a visual sample. Repeated operators are cached first.
    B(root,'selector_cache_seed',(0,0,-10),(.011,.025,.065),'jb_cover',group='frame',bevel=.001)
    C(root,'pin_cache_seed',(0,0,-10),.0011,.025,'steel','z',group='frame',n=8)
    for o in [o for o in root.children if o.name.startswith(('selector_cache_seed','pin_cache_seed'))]:bpy.data.objects.remove(o,do_unlink=True)
    for col in range(120):
        for row in range(24):_jb_end(root,col*24+row+1,col,row,columns[row])


BUILDERS={'jiabao_nkc_2880_servo':build_jiabao_nkc_2880_servo}
