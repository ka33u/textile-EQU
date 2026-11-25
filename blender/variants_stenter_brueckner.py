"""POWER-FRAME SFP-4, seven 3 m compartments, full selected woven finishing line.

Publicly evidenced modules and explicit reconstruction limits are in the matching
research JSON. This is not a replica of Drechsel's bespoke coating line or OEM CAD.
X is cloth travel, Y is width, Z is up. Electrical motor internals are excluded.
"""

def _sf_materials():
    for key,color,metal,rough in [
        ('sf_white',(.76,.79,.77),.16,.36),('sf_green',(.30,.53,.085),.1,.38),
        ('sf_blue',(.025,.14,.29),.15,.34),('sf_hot',(.86,.31,.055),.08,.42),
        ('sf_air',(.07,.42,.61),.08,.43),('sf_web',(.74,.59,.32),.0,.84),
        ('sf_red',(.66,.045,.025),.1,.45)]:
        if key not in M:M[key]=mat(key,color,metal,rough)


def _sf_web(parent,name,points,width=2.0):
    """A true thin surface; no solid slabs obscure the rollers or pinning zone."""
    verts=[(x,side*width/2,z) for x,z in points for side in [-1,1]]
    faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(points)-1)]
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.materials.append(M['sf_web']);mesh.update()
    obj=_s3_obj(name,mesh,(0,0,0),parent,'连续织物路径','material')
    obj['clothPath']=True
    for side in [-1,1]:P(parent,'woven_selvedge',[(x,side*width/2,z+.002) for x,z in points],.004,'sf_green','织物布边路径','yarn')
    return obj


def _sf_roller(root,id,label,x,z,r=.09,width=2.10,ma='steel',motion=True):
    g=load(root,id,label,(x,0,z),'rotate:z' if motion else None,-.75)
    C(g,'roller_shell',(0,0,0),r,width,ma,'y',label,'roller',40)
    C(g,'roller_spindle',(0,0,0),r*.30,width+.28,'steel','y','贯穿辊轴','roller',24)
    for side in [-1,1]:
        B(root,'bearing_pedestal',(x,side*(width/2+.07),z-.025),(.19,.10,.18),'sf_white','辊轴承座','frame',.018)
        C(root,'bearing_cover',(x,side*(width/2+.13),z),r*.65,.027,'dark','y','轴承外盖','frame',24)
    return g


def _sf_portal(root,name,x,height,width=2.55):
    g=E(name,(x,0,0),root,name,'frame')
    for side in [-1,1]:
        B(g,'square_upright',(0,side*width/2,height/2),(.12,.12,height),'sf_white','设备门架立柱','frame')
        B(g,'foot_plate',(0,side*width/2,.06),(.35,.32,.08),'steel','门架底脚','frame')
        for dx in [-.11,.11]:C(g,'anchor_bolt',(dx,side*width/2,.115),.019,.045,'steel','z','地脚螺栓','frame',6)
    B(g,'upper_crossbar',(0,0,height),(.13,width+.12,.13),'sf_white','门架横梁','frame')
    return g


def _sf_motor(root,id,label,loc,axis='y',r=.10,length=.28,style='industrial',confirmed=False):
    m=motor(root,id,label,loc,axis,r,length,style)
    m['motorLayoutEvidence']='public_function_envelope_reconstructed' if confirmed else 'inferred_functional_layout'
    # SFP photographs show pale-grey external motors. Preserve shared helper mesh.
    for o in m.children_recursive:
        if o.type=='MESH':
            for slot in o.material_slots:
                if slot.material==M['teal']:
                    slot.link='OBJECT';slot.material=M['sf_white']
    return m


def _sf_fan(root,pre,loc,side=-1,r=.25,label='循环风机',chamber=None,half=None,circuit=None,confirmed=False):
    x,y,z=loc
    m=_sf_motor(root,pre+'_motor',label+'外置电机',(x,y+side*.38,z),'-y' if side>0 else 'y',r*.48,.32,confirmed=confirmed)
    fan=load(root,pre+'_impeller',label+'叶轮',(x,y,z),'rotate:z',side*1.65)
    if chamber is not None:
        fan['stenterFanChamberIndex']=int(chamber);fan['stenterFanHalfZone']=int(half)
        fan['stenterFanCircuit']=circuit
    C(fan,'impeller_backplate',(0,0,0),r,.025,'steel','y','离心叶轮背板','roller',48)
    C(fan,'impeller_hub',(0,0,0),r*.23,.14,'dark','y','叶轮轴套','roller',28)
    T(fan,'impeller_front_ring',(0,-side*.12,0),r*.88,.017,'steel','y','叶轮前环','roller')
    for j in range(12):
        a=j*math.tau/12
        blade=B(fan,'backward_curved_blade',(r*.69*math.cos(a),-side*.065,r*.69*math.sin(a)),(r*.58,.13,.018),'steel','循环叶轮叶片','roller',.004)
        blade.rotation_euler.y=-a+.38
    shell=E(pre+'_casing',(x,y,z),root,label+'检修风机箱','shell')
    # Separate casing cheeks and perimeter leave the actual wheel intact for cutaway.
    for sy in [-1,1]:C(shell,'scroll_sidewall',(0,sy*.16,0),r*1.14,.024,'sf_white','y','风机蜗壳侧板','shell',48)
    T(shell,'scroll_periphery',(0,0,0),r*1.13,.035,'sf_white','y','风机蜗壳外缘','shell')
    B(shell,'fan_mount_plate',(0,side*.20,0),(r*2.4,.035,r*2.4),'sf_hot','可拆循环单元法兰板','shell',.018)
    for dx in [-r,r]:
        for dz in [-r,r]:C(shell,'fan_mount_bolt',(dx,side*.229,dz),.018,.035,'steel','y','可拆单元固定螺栓','shell',6)
    B(root,'fan_foot',(x,y,z-r-.09),(.55,.40,.12),'sf_white','循环单元安装座','frame')
    return fan


def _sf_width(root,pre,x,z=.63,exit_pair=False):
    _sf_motor(root,pre+'_motor','调幅驱动功能位置（独立轴数未公开）',(x,-1.64,z),'y',.063,.19,'gear')
    transfer=load(root,pre+'_gear','调幅减速及同步分配功能位置',(x,-1.37,z),'rotate:z',.25)
    B(transfer,'width_reducer',(0,0,0),(.18,.20,.20),'sf_white','调幅减速器外壳示意','roller')
    for k,dx in enumerate([0,.48] if exit_pair else [0],1):
        suffix=f'_{k}' if exit_pair else ''
        screw=load(root,pre+'_screw'+suffix,'左右反向螺纹调幅丝杆',(x+dx,0,z),'rotate:z',.35)
        C(screw,'width_screw',(0,0,0),.026,2.68,'steel','y','横贯左右链轨的调幅丝杆','roller',24)
        for side in [-1,1]:
            # Helical thread is visible geometry, handed oppositely on both halves.
            pts=[(.030*math.cos(t*math.tau*11),side*(.18+t*.95),.030*math.sin(t*math.tau*11)) for t in [j/132 for j in range(133)]]
            P(screw,'width_screw_thread',pts,.006,'steel','反向调幅螺纹','roller')
            nut=load(root,pre+'_nut'+suffix+('_L' if side<0 else '_R'),'Torlon 螺母与链轨承座',(x+dx,side*1.05,z),'translate:z',side*.22,.026)
            B(nut,'nut_housing',(0,0,0),(.16,.13,.14),'sf_hot','可更换嵌件螺母座','roller')
            B(nut,'rail_support',(0,0,.47),(.14,.10,.85),'sf_white','调幅链轨支座','roller')
            C(nut,'support_roller',(0,0,.88),.06,.12,'steel','y','链轨纵向力支承滚轮','roller',24)
        if exit_pair and k==2:
            P(root,'exit_width_sync',[(x,-1.35,z),(x+.48,-1.35,z)],.022,'steel','两丝杆同步分配功能示意，机械型式待核','frame')


def _sf_chamber(root,index):
    x=(index-1)*3
    g=E(f'SFP4_chamber_{index:02d}',(x,0,0),root,f'第 {index} 加热箱 · 3 m','frame')
    g['heatedChamberIndex']=index;g['halfZoneCount']=2;g['circulationFanCount']=4
    B(g,'chamber_base',(1.5,0,.12),(2.98,3.65,.18),'dark','加热箱底架','frame')
    for xx in [.08,2.92]:
        for side in [-1,1]:B(g,'chamber_post',(xx,side*1.77,1.30),(.07,.07,2.36),'sf_white','箱体承力立柱','frame')
    for j in range(3):B(g,'roof_panel',(.5+j,0,2.49),(.99,3.63,.075),'sf_white','分块保温顶板','shell',.014)
    for side in [-1,1]:
        B(g,'side_header',(1.5,side*1.81,2.30),(2.98,.075,.30),'sf_white','上沿保温壁板','shell')
        for j in range(4):
            xx=.375+.75*j
            B(g,'side_access_door',(xx,side*1.81,1.25),(.73,.065,1.78),'sf_white','可拆检修门与密封边','shell',.012)
            B(g,'door_handle',(xx+.22,side*1.86,1.22),(.024,.055,.20),'dark','隔热门把手','shell',.008)
            for zz in [.57,1.94]:B(g,'door_hinge',(xx-.32,side*1.85,zz),(.030,.032,.085),'steel','检修门铰链','shell',.004)
            if j in [1,2]:
                B(g,'inspection_port',(xx,side*1.854,1.92),(.16,.012,.10),'dark','小型检查口','shell',.016)
        B(g,'side_brand_line',(1.5,side*1.858,2.30),(2.9,.014,.055),'sf_green','绿色识别条','shell')
    if index in [1,7]:
        xx=0 if index==1 else 3
        # A real opening above/below the 1.6 m cloth plane, never a solid cube.
        B(g,'end_lower_wall',(xx,0,.73),(.075,3.65,1.24),'sf_white','进出布口下保温板','shell')
        B(g,'end_upper_wall',(xx,0,2.13),(.075,3.65,.64),'sf_white','进出布口上保温板','shell')
        for side in [-1,1]:B(g,'end_side_jamb',(xx,side*1.56,1.60),(.075,.53,.50),'sf_white','狭缝口侧保温框','shell')
    _sf_width(root,f'SFP4_width_C{index:02d}',x+1.5)
    for half in [1,2]:
        hx=x+(half-1)*1.5;side=-1 if half==1 else 1
        h=E(f'SFP4_C{index:02d}_H{half}',(hx,0,0),root,f'{index}箱{half}半区 · 交替热区','frame')
        h['thermalHalfZoneIndex']=(index-1)*2+half;h['fanServiceSide']='left' if side<0 else 'right'
        filt=load(h,f'SFP4_filter_C{index:02d}_H{half}','层片式可抽出绒毛过滤器',(.75,-side*1.48,1.13))
        B(filt,'filter_frame',(0,0,0),(1.22,.055,1.55),'dark','过滤器密封边框','frame',.01)
        for j in range(20):B(filt,'filter_lamella',(0,-side*.040,-.69+j*.072),(1.10,.022,.020),'steel','捕绒层片','frame',.002)
        B(filt,'filter_insulated_handle',(.47,-side*.095,0),(.035,.04,.23),'dark','抽出式滤网隔热手柄','frame')
        heater=load(h,f'SFP4_heater_C{index:02d}_H{half}','所选间接电热模块（非电机）',(.75,-side*1.37,.46))
        B(heater,'electric_heater_cassette',(0,0,0),(1.10,.43,.28),'sf_white','可检修电热模块外罩','shell')
        for j in range(5):P(heater,'heater_tube',[(-.45+j*.20,-.13,0),(-.45+j*.20,.13,0),(-.37+j*.20,.13,0),(-.37+j*.20,-.13,0)],.012,'sf_hot','电热管形状示意，功率与分组待核','frame')
        B(h,'heater_terminal_box',(.75,-side*1.84,.51),(.40,.18,.24),'sf_white','电热接线端盒','frame')
        # Four nozzles in each half-zone, separately supplied upper and lower banks.
        for circuit,dx,znozzle,color in [('upper',.37,1.99,'sf_hot'),('lower',1.08,1.24,'sf_air')]:
            pre=f'SFP4_C{index:02d}_H{half}_{circuit}'
            fan=_sf_fan(root,pre,(hx+dx,side*1.58,.61),side,.255,f'{index}箱{half}半区'+('上' if circuit=='upper' else '下')+'循环',index,half,circuit,True)
            nozzle=load(h,pre+'_nozzles',('上' if circuit=='upper' else '下')+'独立送风喷嘴组',(.75,0,znozzle))
            B(nozzle,'air_plenum',(0,side*1.21,0),(1.44,.25,.24),color,'独立循环送风总管','frame')
            for j in range(4):
                nx=-.55+j*.37
                B(nozzle,'cross_web_nozzle',(nx,0,0),(.17,2.30,.12),'sf_white','横贯幅宽的喷嘴箱','frame',.006)
                for slot in [-.044,.044]:B(nozzle,'nozzle_slot',(nx+slot,0,(-.064 if circuit=='upper' else .064)),(.018,2.03,.007),'dark','对布面喷气狭缝','frame',.001)
                for yy in [-.76,0,.76]:
                    P(nozzle,'air_direction',[(nx,yy,-.07 if circuit=='upper' else .07),(nx,yy,-.21 if circuit=='upper' else .21)],.010,color,'上下喷嘴独立送风方向','yarn')
            P(h,'separate_supply_duct',[(dx,side*1.58,.61),(dx,side*1.36,.90),(dx,side*1.36,znozzle),(.75,side*1.21,znozzle)],.085,color,'独立上/下循环风道示意','frame')
            fan['suppliesNozzleAnchor']=pre+'_nozzles'
        # A stop bypass is not incorrectly represented as an additional fan motor.
        by=load(h,f'SFP4_bypass_C{index:02d}_H{half}','停车旁通风门（执行器型式未公开）',(.75,side*1.33,1.01))
        B(by,'bypass_flap',(0,0,0),(1.13,.045,.23),'sf_blue','循环风旁通挡板','frame')
        B(h,'fresh_air_branch',(.75,side*.72,2.72),(.32,.32,.44),'steel','屋顶新风支管','frame')
        B(h,'fresh_air_damper',(.75,side*.72,2.89),(.35,.35,.035),'dark','新风调节阀外形','frame')
    _sf_web(g,f'heated_web_{index}',[(0,1.60),(3,1.60)])


def _sf_chain_links(parent,xmin,xmax,z,side,return_run=False):
    n=150;pitch=(xmax-xmin)/n
    for j in range(n):
        x=xmin+(j+.5)*pitch
        link=E('VN_link',(x,side*1.055,z),parent,'免润滑 VN 链节（节距按外形重建）','roller')
        if return_run:link.rotation_euler.x=math.pi
        B(link,'chain_link_plate',(0,0,0),(pitch*.94,.075,.045),'dark','链节外板','roller',.006)
        C(link,'chain_roller',(0,0,0),.034,.09,'steel','y','免润滑导向滚轮','roller',16)
        B(link,'pin_carrier',(0,-side*.068,.04),(pitch*.84,.13,.026),'steel','针板承载座','roller',.005)
        B(link,'pin_plate',(0,-side*.12,.060),(pitch*.80,.055,.018),'sf_hot','针板','roller',.003)
        for k in [-1,0,1]:C(link,'pin_tip',(k*pitch*.27,-side*.12,.084),.0025,.034,'steel','z','上针齿','roller',8)
        B(link,'depinning_clamp',(0,-side*.09,.101),(pitch*.70,.10,.012),'sf_white','防脱针压片','roller',.003)


def build_brueckner_sfp4(root):
    _sf_materials()
    root['heatedChamberCount']=7;root['thermalHalfZoneCount']=14;root['circulationFanCount']=28
    root['selectedHeating']='indirect_electric';root['selectedChain']='VN_vertical_nonlub'
    root['selectedWorkingWidthMetres']=2.0;root['workingWidthEvidence']='selected_visualization_width_not_an_order_dimension'
    root['heatedLengthMetres']=21.0;root['completeLineReplica']=False
    root['configurationBoundary']='7箱有SFP-4原厂实机案例；其他工艺模块按现行公开样本选配，不复刻DRECHSEL定制涂层整线。'
    # Entry: batch, draw-in, swing scray, high lead-over, single woven padder.
    _sf_portal(root,'SFP4_unwind_stand',-14.4,1.15,2.50)
    package=_sf_roller(root,'SFP4_unwind','被牵引的入口大卷装',-14.4,1.02,.87,2.02,'sf_web')
    for side in [-1,1]:T(root,'batch_flange',(-14.4,side*1.04,1.02),.89,.023,'steel','y','入口卷装端缘','frame')
    _sf_portal(root,'SFP4_draw_frame',-12.85,2.25)
    _sf_roller(root,'SFP4_entry_draw','进布牵引辊',-12.85,2.02,.12)
    _sf_motor(root,'SFP4_entry_draw_motor','进布牵引功能驱动（推定）',(-12.85,-1.46,2.02),'y')
    _sf_roller(root,'SFP4_scray_in','储布槽入口随动辊',-12.15,1.76,.065)
    _sf_roller(root,'SFP4_scray_low','储布槽低位随动辊',-11.45,.47,.06)
    _sf_portal(root,'SFP4_high_guide_frame',-10.55,3.30)
    _sf_roller(root,'SFP4_scray_high','储布槽高位牵出辊',-10.55,3.14,.075)
    for side in [-1,1]:P(root,'scray_sidewall',[(-12.1,side*1.12,1.0),(-11.9,side*1.12,.35),(-11.3,side*1.12,.20),(-10.8,side*1.12,.35)],.07,'sf_white','弧形储布槽侧缘','frame')
    B(root,'scray_floor',(-11.45,0,.24),(1.3,2.25,.08),'sf_white','储布槽底','frame')
    _sf_portal(root,'SFP4_padder_entry',-9.40,2.20)
    _sf_portal(root,'SFP4_padder_exit',-7.80,2.20)
    for side in [-1,1]:B(root,'padder_sideframe',(-8.65,side*1.22,1.04),(1.7,.18,1.75),'sf_white','轧液机侧墙','shell',.025)
    # Open trough rather than a solid block passing through the fabric.
    B(root,'padder_trough_bottom',(-8.9,0,.51),(.65,2.12,.06),'steel','整理液槽底','frame')
    for dx in [-.35,.35]:B(root,'padder_trough_side',(-8.9+dx,0,.71),(.05,2.12,.43),'steel','整理液槽侧壁','frame')
    B(root,'liquor_surface',(-8.9,0,.78),(.59,2.01,.01),'sf_air','所选轧液工序工作液','material')
    _sf_roller(root,'SFP4_padder_guide','轧液槽浸渍导辊',-8.91,.85,.075)
    _sf_roller(root,'SFP4_padder_bottom','轧液主辊',-8.38,1.29,.23,2.14,'dark')
    _sf_roller(root,'SFP4_padder_top','轧液随动压辊',-8.38,1.75,.23,2.14,'dark')
    _sf_motor(root,'SFP4_padder_motor','轧液主辊功能驱动（推定）',(-8.38,-1.53,1.29),'y',.13,.34)
    nip=load(root,'SFP4_padder_pressure','轧辊加压机构：介质未公开',(-8.38,0,2.02))
    for side in [-1,1]:
        C(nip,'pressure_cylinder',(0,side*1.19,0),.063,.25,'sf_white','z','压辊加压执行机构外形，介质待核','frame',24)
        C(nip,'pressure_rod',(0,side*1.19,-.18),.021,.15,'steel','z','加压活塞杆','frame',20)
    _sf_roller(root,'SFP4_padder_dancer','轧后张力补偿辊',-7.57,1.25,.07)
    _sf_roller(root,'SFP4_straightener_entry','整纬入口导辊',-6.55,.54,.07)
    # Stand-alone OPTI-STRAIGHT: visible bowed and skewing rolls, camera rail.
    for xx in [-6.0,-4.68]:_sf_portal(root,'SFP4_opti_frame',xx,2.24)
    for side in [-1,1]:B(root,'opti_control_pillar',(-5.34,side*1.27,1.28),(1.45,.24,1.85),'sf_white','整纬机控制侧墙','shell')
    for k,z in enumerate([.83,1.15,1.47],1):
        skew=load(root,f'SFP4_skew_{k}','整纬斜辊功能位置',(-5.69,0,z),'oscillate:y',.24,.025)
        C(skew,'skew_roller',(0,0,0),.075,2.13,'steel','y','斜纬校正辊，数量按图重建','roller',32)
    for k,z in enumerate([.98,1.32],1):
        bow=load(root,f'SFP4_bow_{k}','整纬弯辊功能位置',(-5.02,0,z),'oscillate:z',.24,.09)
        P(bow,'bowed_roll',[(.08*(1-(y/1.07)**2),y,0) for y in [-1.07+j*2.14/24 for j in range(25)]],.075,'sf_red','弓纬校正弯辊','roller')
    _sf_motor(root,'SFP4_skew_motor','斜纬校正功能驱动（轴数推定）',(-5.69,-1.52,1.2),'y',.058,.18,'gear')
    _sf_motor(root,'SFP4_bow_motor','弓纬校正功能驱动（轴数推定）',(-5.02,-1.52,1.2),'y',.058,.18,'gear')
    B(root,'camera_traverse_rail',(-4.90,0,1.92),(.10,2.22,.10),'steel','横移相机导轨','frame')
    cam=load(root,'SFP4_camera','OPTI-STRAIGHT 横移检测相机',(-4.90,0,1.79),'translate:z',.33,.66)
    B(cam,'camera_body',(0,0,0),(.18,.19,.13),'sf_blue','检测相机外壳','frame')
    C(cam,'camera_lens',(0,0,-.09),.041,.055,'dark','z','检测镜头','frame',24)
    _sf_motor(root,'SFP4_camera_motor','横移检测驱动（电磁型式未公开）',(-4.90,-1.37,1.92),'y',.045,.15,'gear')
    _sf_roller(root,'SFP4_inlet_low','上针前低位导辊',-3.74,.40,.075)
    _sf_roller(root,'SFP4_inlet_feed','上针前全幅进布辊',-2.73,1.48,.12)
    _sf_motor(root,'SFP4_inlet_feed_motor','上针前全幅进布功能驱动',(-2.73,-1.45,1.48),'y')
    _sf_portal(root,'SFP4_pinning_frame',-2.20,1.45)
    for side,sid in [(-1,'L'),(1,'R')]:
        feed=load(root,'SFP4_overfeed_'+sid,('左' if side<0 else '右')+'布边超喂轮',(-2.10,side*.96,1.67),'rotate:z',side*.8)
        C(feed,'overfeed_wheel',(0,0,0),.11,.18,'dark','y','布边超喂轮','roller',32)
        _sf_motor(root,'SFP4_overfeed_motor_'+sid,'布边独立超喂功能位置（轴数待核）',(-2.10,side*1.32,1.67),'-y' if side>0 else 'y',.065,.19,'gear')
        brush=load(root,'SFP4_pinning_'+sid,'上针刷轮',(-1.62,side*1.02,1.71),'rotate:z',side*.85)
        C(brush,'pinning_brush',(0,0,0),.105,.12,'sf_blue','y','上针刷轮','roller',40)
        for j in range(16):
            a=j*math.tau/16
            br=B(brush,'brush_rows',(.11*math.cos(a),0,.11*math.sin(a)),(.028,.13,.027),'dark','上针刷毛行','roller',.002);br.rotation_euler.y=-a
        _sf_motor(root,'SFP4_pinning_motor_'+sid,'上针刷驱动功能位置（是否与超喂共驱待核）',(-1.62,side*1.38,1.71),'-y' if side>0 else 'y',.056,.17,'gear')
        sensor=load(root,'SFP4_edge_'+sid,'光电探边与入口链轨横向跟随',(-1.12,side*1.07,1.72),'translate:z',side*.21,.025)
        B(sensor,'edge_sensor',(0,0,0),(.13,.09,.08),'sf_blue','探边传感器','frame')
        P(sensor,'edge_sensor_arm',[(0,0,0),(0,side*.18,0),(0,side*.18,-.28)],.018,'steel','探边支架','frame')
        _sf_motor(root,'SFP4_edge_motor_'+sid,'进针轨跟边功能驱动（推定）',(-1.12,side*1.48,1.35),'-y' if side>0 else 'y',.052,.16,'gear')
    _sf_width(root,'SFP4_width_entry',-.6)
    _sf_web(root,'SFP4_entry_web',[(-14.4,1.90),(-12.85,2.15),(-12.15,1.84),(-11.45,.54),(-10.55,3.22),(-10.48,.48),(-9.4,.6),(-8.91,.77),(-8.38,1.52),(-7.57,1.32),(-6.55,.61),(-5.69,.75),(-5.02,.90),(-5.69,1.07),(-5.02,1.24),(-5.69,1.39),(-4.72,1.75),(-3.74,.48),(-2.73,1.60),(0,1.60)])
    # Seven real compartments; no shortening or duplicated count labels.
    for index in range(1,8):_sf_chamber(root,index)
    # Exhaust header and two selected roof fan groups; count is a selected layout inference.
    for i,x in enumerate([4.5,16.5],1):
        pre=f'SFP4_exhaust_{i}'
        _sf_fan(root,pre,(x,0,3.10),-1,.33,f'排湿风机 {i}')
        P(root,'exhaust_riser',[(x,0,2.48),(x,0,2.86),(x+.31,0,3.10),(x+.31,0,4.05)],.17,'steel','排湿竖管与排口','frame')
        C(root,'exhaust_flange',(x+.31,0,3.92),.23,.04,'steel','z','排风管法兰','frame',32)
    for x in [i*1.5+.75 for i in range(14)]:
        P(root,'exhaust_branch',[(x,0,2.49),(x,0,2.68)],.085,'steel','箱体排湿支管','frame')
    P(root,'exhaust_header',[(.75,0,2.68),(20.25,0,2.68)],.14,'steel','排湿总管','frame')
    # Cooling: both selected fans are below the web, with external fresh-air inlets.
    B(root,'cooling_base',(22,0,.14),(2,3.12,.20),'dark','冷却区底架','frame')
    for side in [-1,1]:
        B(root,'cooling_side_door',(22,side*1.48,.76),(1.96,.055,1.12),'sf_white','冷却滤网检修门','shell')
        B(root,'cooling_handle',(22.6,side*1.52,.85),(.03,.035,.18),'dark','冷却区门把手','shell')
    for i,x in enumerate([21.5,22.5],1):
        _sf_fan(root,f'SFP4_cooling_{i}',(x,-1.19,.58),-1,.24,f'冷却送风 {i}')
        nozzle=load(root,f'SFP4_cooling_nozzles_{i}','布下冷却送风嘴',(x,0,1.32))
        B(nozzle,'cooling_plenum',(0,0,0),(.80,2.25,.18),'sf_air','冷却送风箱','frame')
        for xx in [-.28,0,.28]:B(nozzle,'cooling_slot',(xx,0,.097),(.022,2.02,.008),'dark','冷风喷口','frame')
        P(root,'cooling_duct',[(x,-1.19,.58),(x,-1.19,1.25),(x,0,1.25)],.085,'sf_air','冷却送风支路','frame')
        B(root,'cooling_filter',(x,-1.56,.45),(.50,.07,.34),'steel','室外新风吸入过滤网','frame')
    _sf_web(root,'SFP4_cooling_web',[(21,1.60),(23.5,1.60)])
    _sf_width(root,'SFP4_width_exit',23.15,exit_pair=True)
    for xx in [23.15,23.63]:_sf_portal(root,'SFP4_exit_chain_stand',xx,1.32)
    # Both chain ends, gear drives, complete working and lower return rail loops.
    chain_tasks=[]
    for side,sid in [(-1,'L'),(1,'R')]:
        working=load(root,'SFP4_chain_'+sid,('左' if side<0 else '右')+'工作链行程',(0,0,0),'translate:x',.65,.036)
        working['stenterChainSide']='left' if side<0 else 'right'
        returning=load(root,'SFP4_chain_return_'+sid,'下部回程链',(0,0,0),'translate:x',-.65,.036)
        returning['stenterReturnChainSide']='left' if side<0 else 'right'
        for z in [1.57,.77]:
            B(root,'chain_rail_back',(10.75,side*1.12,z),(25.5,.07,.12),'sf_white','VN 纵向链轨，工作与回程分开','frame')
            B(root,'chain_glide_strip',(10.75,side*1.08,z+.07),(25.5,.04,.016),'dark','可换免润滑导轨条','frame')
        for k,xx in [('entry',-2.0),('exit',23.5)]:
            turn=load(root,'SFP4_chain_turn_'+sid+'_'+k,'垂直链回转链轮',(xx,side*1.055,1.20),'rotate:z',-.65)
            C(turn,'chain_sprocket',(0,0,0),.40,.11,'dark','y','垂直链回转链轮','roller',48)
            C(turn,'chain_hub',(0,0,0),.14,.19,'steel','y','链轮轴毂','roller',32)
            for j in range(18):
                a=j*math.tau/18
                tooth=B(turn,'chain_tooth',(.401*math.cos(a),0,.401*math.sin(a)),(.07,.10,.038),'steel','链轮齿','roller',.004);tooth.rotation_euler.y=-a
            # Fixed half-loop geometry joins the work and return chain paths.
            direction=-1 if k=='entry' else 1
            pts=[(xx+direction*.40*math.sin(j*math.pi/24),side*1.055,1.20+.40*math.cos(j*math.pi/24)) for j in range(25)]
            P(root,'chain_end_arc',pts,.04,'dark','工作链与回程链连续回转弧','roller')
        _sf_motor(root,'SFP4_chain_motor_'+sid,'左/右链输送驱动功能位置（独立轴数待核）',(23.5,side*1.78,1.20),'-y' if side>0 else 'y',.135,.38,'gear')
        gearbox=load(root,'SFP4_chain_gear_'+sid,'链条主驱减速器',(23.5,side*1.34,1.20),'rotate:z',-.65)
        B(gearbox,'chain_gearcase',(0,0,0),(.40,.28,.43),'sf_white','链条减速箱外壳，内部级数未公开','roller',.025)
        chain_tasks.extend([(working,-2.0,23.5,1.60,side,False),(returning,-2.0,23.5,.80,side,True)])
    # Selected standard exit: depinning/draw rolls, outlet scray, batch + direct-drive plaiter.
    _sf_roller(root,'SFP4_exit_draw','脱针后出布牵引辊',24.10,1.48,.12)
    _sf_motor(root,'SFP4_exit_draw_motor','出布牵引功能驱动',(24.10,-1.49,1.48),'y')
    _sf_portal(root,'SFP4_exit_scray_in',24.75,2.50)
    _sf_roller(root,'SFP4_exit_scray_top','出口储布上导辊',24.75,2.32,.07)
    _sf_roller(root,'SFP4_exit_scray_low','出口储布低导辊',25.5,.55,.07)
    _sf_portal(root,'SFP4_exit_scray_out',26.2,3.12)
    _sf_roller(root,'SFP4_exit_high','出口高位导辊',26.2,2.96,.075)
    for side in [-1,1]:P(root,'exit_scray_wall',[(24.9,side*1.10,1.2),(25.0,side*1.10,.35),(25.6,side*1.10,.25),(26.0,side*1.10,.50)],.07,'sf_white','出口储布弧形槽','frame')
    B(root,'exit_scray_floor',(25.5,0,.24),(1.12,2.2,.07),'sf_white','出口储布槽底','frame')
    for xx in [27.0,29.0]:_sf_portal(root,'SFP4_exit_gantry',xx,3.12)
    for side in [-1,1]:B(root,'exit_overhead_beam',(28.0,side*1.27,3.12),(2.12,.12,.12),'sf_white','卷装摆布共用出口门架','frame')
    _sf_roller(root,'SFP4_plait_draw','摆布前牵引辊',28.85,2.95,.11)
    _sf_motor(root,'SFP4_plait_draw_motor','摆布牵引功能驱动',(28.85,-1.47,2.95),'y',.075,.23)
    pend=load(root,'SFP4_plait_pendulum','直驱加强摆布摆臂',(28.85,0,2.95),'oscillate:z',.65,.38)
    for side in [-1,1]:B(pend,'plait_arm',(0,side*1.09,-.47),(.055,.055,.94),'sf_white','摆布加强侧臂','roller')
    C(pend,'plait_end_roller',(0,0,-.94),.052,2.20,'steel','y','摆布下导辊','roller',28)
    _sf_web(pend,'plaiting_web',[(0,-.11),(0,-.95)],2.0)
    _sf_motor(root,'SFP4_plait_motor','SFP-4 直接驱动摆布电机（电磁型式未公开）',(28.85,1.46,2.95),'-y',.10,.26,'industrial',True)
    B(root,'cloth_cart',(28.85,0,.23),(1.35,2.15,.20),'sf_blue','摆布承接车','frame')
    for j in range(12):B(root,'folded_cloth',(28.85,0,.36+j*.028),(1.14,2,.026),'sf_web','摆布叠层','material',.005)
    for x in [28.36,29.34]:
        for side in [-1,1]:C(root,'cart_wheel',(x,side*.87,.12),.10,.075,'dark','y','布车脚轮','frame',20)
    # The batcher is installed, with an alternative (inactive) cloth route.
    _sf_portal(root,'SFP4_batcher_stand',27.65,1.20)
    batch=_sf_roller(root,'SFP4_batcher','出口大卷装机构（与摆布择一出布）',27.65,1.10,.68,2.02,'sf_web')
    batch['alternativeOutput']='batching';batch['notSimultaneousWith']='SFP4_plait_pendulum'
    _sf_motor(root,'SFP4_batcher_motor','卷装驱动功能位置（与摆布择一）',(27.65,-1.49,1.10),'y',.11,.30,'gear')
    _sf_web(root,'SFP4_exit_web',[(23.5,1.60),(24.10,1.60),(24.75,2.40),(25.5,.63),(26.2,3.04),(28.85,3.06)])
    # Controls, emergency stops, cable trays and warning strips are distinct from drives.
    B(root,'main_control_cabinet',(-.65,-2.55,1.03),(1.35,.55,1.90),'sf_white','电气柜外壳（不展示电机内部）','shell',.025)
    B(root,'hmi_pedestal',(-2.75,-1.77,1.20),(.12,.12,1.1),'sf_white','操作屏立柱','frame')
    B(root,'hmi_frame',(-2.75,-1.77,1.85),(.54,.12,.36),'sf_blue','触摸屏边框','frame')
    B(root,'hmi_display',(-2.75,-1.842,1.85),(.46,.012,.27),'glass','工艺控制界面','frame')
    for xx in [-2.75,23.9,28.7]:C(root,'emergency_stop',(xx,-1.84,1.63),.035,.035,'sf_red','y','急停按钮','frame',20)
    for side in [-1,1]:
        B(root,'long_cable_tray',(10.5,side*1.94,2.62),(21.2,.18,.09),'steel','电机与传感器配线桥架','frame')
        for xx in [1.5+3*i for i in range(7)]:P(root,'cable_drop',[(xx,side*1.94,2.62),(xx,side*1.94,.56)],.018,'dark','电机支路电缆外形','frame')
    # Repeated detailed chain links last, avoiding slow primitive cache misses.
    for task in chain_tasks:_sf_chain_links(*task)


BUILDERS={'brueckner_sfp4':build_brueckner_sfp4}
