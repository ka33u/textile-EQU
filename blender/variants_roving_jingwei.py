"""JWF1458A, complete 120-position OEM-listed configuration.
Original exterior reconstruction, not OEM CAD. Geometry of undisclosed drives is
functional/inferred. Helpers injected by build_expansion.py. No export side effects.
"""

def _jrov_materials():
    for k,c,m,r in [('jrv_white',(.80,.82,.79),.20,.39),('jrv_grey',(.28,.33,.34),.44,.35),('jrv_green',(.29,.60,.10),.18,.35),('jrv_red',(.70,.09,.10),.16,.38),('jrv_dark',(.025,.033,.041),.15,.35),('jrv_yarn',(.88,.84,.73),0,.88),('jrv_blue',(.03,.16,.23),.1,.3)]:
        if k not in M:M[k]=mat(k,c,m,r)

def _jrov_mesh(parent,name,vs,fs,ma,label):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();me.materials.append(M[ma])
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=parent;o['label']=label;o['group']='roller';return o

def _jrov_belt(parent,id,label,x0,x1,y0,y1,z,r=.036):
    a=load(parent,id,label,(0,0,0))
    # One closed, flat belt contacts the outside tangent of both pulley rows.
    pts=[]
    for xx,yy,angles in [(x1,y1,range(0,91,10)),(x0,y1,range(90,181,10)),(x0,y0,range(180,271,10)),(x1,y0,range(270,361,10))]:
        pts += [(xx+r*math.cos(math.radians(t)),yy+r*math.sin(math.radians(t)),z) for t in angles]
    vs=[(x,y,zz+dz) for x,y,zz in pts for dz in (-.009,.009)]
    fs=[(i*2,i*2+1,((i+1)%len(pts))*2+1,((i+1)%len(pts))*2) for i in range(len(pts))]
    o=_jrov_mesh(a,id+'_flat_surface',vs,fs,'jrv_dark','闭合齿形带外形；齿数与包角为示意');o['physicalTransmissionDetail']='inferred_group_layout'
    return a

def _jrov_cop(parent,name,loc,r=.061,h=.34):
    g=E(name,loc,parent,'粗纱卷装外形','material')
    C(g,name+'_tube',(0,0,0),.021,h+.10,'jrv_red','z','粗纱管','material',28)
    profile=[(-h/2,.024),(-h*.40,r*.80),(-h*.29,r),(h*.29,r),(h*.40,r*.80),(h/2,.024)]
    vs=[(rr*math.cos(k*math.tau/32),rr*math.sin(k*math.tau/32),z) for z,rr in profile for k in range(32)]
    fs=[(i*32+k,i*32+(k+1)%32,(i+1)*32+(k+1)%32,(i+1)*32+k) for i in range(len(profile)-1) for k in range(32)]
    mesh=_jrov_mesh(g,name+'_roving',vs,fs,'jrv_yarn','粗纱卷绕包络；卷装尺寸为所选展示值')
    for p in mesh.data.polygons:p.use_smooth=True
    return g

def _jrov_cabinet(root,id,x,length,height):
    a=E(id,(x,.03,0),root,'单端车头外罩' if 'head' in id else '车尾外罩','shell',explode=[0,-.32,.28])
    B(a,id+'_base',(0,0,.13),(length,1.08,.26),'jrv_grey','机座','frame',.02)
    B(a,id+'_roof',(0,0,height),(length,1.08,.035),'jrv_white','独立顶板','shell',.012)
    for side in (-1,1):
        B(a,id+'_end',(side*length/2,0,height/2),(.03,1.08,height),'jrv_white','独立侧板','shell',.01)
        B(a,id+'_front',(0,side*.54,height/2),(length-.04,.035,height-.06),'jrv_white','检修门','shell',.014)
        B(a,id+'_handle',(length*.3,side*.565,1.05),(.026,.035,.15),'jrv_dark','门把手','frame',.004)
    B(a,id+'_accent',(length*.37,-.565,.83),(.042,.018,1.30),'jrv_green','绿色竖向识别条','frame',.007)
    return a

def _jrov_axis_motor(root,id,label,loc,axis='x',radius=.12,length=.32):
    a=motor(root,id,label,loc,axis=axis,radius=radius,length=length)
    # Grounded support, with foot height matched to common motor geometry.
    x,y,z=loc;top=z-(length*.60 if axis in ('z','-z') else radius*.985)
    B(root,id+'_support_plate',(x,y,top-.025),(.55,.37,.05),'jrv_grey','电机安装托板','frame',.007)
    for sx in (-1,1):
        for sy in (-1,1):B(root,id+'_support_leg',(x+sx*.25,y+sy*.16,(top-.05)/2),(.035,.035,top-.05),'jrv_grey','电机独立支承腿；避开相邻驱动','frame',.005)
    return a

def build_jingwei_jwf1458a(root):
    _jrov_materials()
    for k,v in dict(spindleCount=120,rovingFlyerCount=120,rovingBobbinCount=120,spindleGaugeMillimetres=216,
                    referenceLengthMetres=15.315,selectedSliverCanDiameterMetres=.400,selectedDraftRollerLines=3,
                    selectedRovingRows=2,selectedSections=10,selectedPositionCountPerSection=12,
                    motorCountsVerified=False,groupTransmissionPartitionVerified=False,structuralCompleteness=False,
                    modelType='partial_public_reference',referenceCheckedAt='2026-11-25').items():root[k]=v
    _jrov_cabinet(root,'JRV_head',.86,1.72,1.94)
    _jrov_cabinet(root,'JRV_tail',15.08,.47,1.53)
    B(root,'JRV_hmi',(.91,-.535,1.47),(.34,.075,.40),'jrv_blue','触摸操作终端','frame',.014)
    for x in (.76,.88,1.0):C(root,'JRV_button',(x,-.584,1.18),.025,.017,'jrv_green' if x<.95 else 'jrv_red','y','操作按钮','frame',20)
    C(root,'JRV_estop',(1.15,-.595,1.12),.038,.035,'jrv_red','y','急停按钮','frame',24)
    for z,col in [(2.05,'jrv_green'),(2.12,'jrv_red')]:C(root,'JRV_tower',(.35,.22,z),.035,.06,col,'z','状态灯；不是执行器','frame',24)
    # The spindle field is 60+60 staggered positions at 216 mm pitch.
    origin=1.93; span=12.96; cy=.04; row_y=(-.16,.14)
    for y in (-.42,.43):B(root,'JRV_base_rail',(8.38,y,.12),(13.36,.10,.15),'jrv_grey','长机身基础纵梁','frame',.009)
    for y,z in [(-.33,1.30),(.31,1.30),(-.38,1.43),(.69,1.43)]:
        B(root,'JRV_upper_dragon',(8.38,y,z),(13.36,.055,.10),'jrv_white','上龙筋边梁；保留锭翼颈管和引纱通道','frame',.008)
    for m in range(11):
        x=origin-.13+m*1.296
        B(root,'JRV_stanchion',(x,.39,.72),(.07,.16,1.34),'jrv_white','重复整节支承柱','frame',.012)
        B(root,'JRV_foot',(x,cy,.04),(.24,.91,.075),'jrv_grey','机架地脚','frame',.009)
        B(root,'JRV_front_doffer_post',(x,-.68,1.23),(.055,.065,2.40),'jrv_white','外置落纱门架立柱','frame',.008)
        B(root,'JRV_doffer_cross',(x,-.12,2.39),(.06,1.18,.065),'jrv_white','落纱门架横梁','frame',.008)
    # Full common bobbin rail: independent lift and independent bobbin rotation.
    rail=load(root,'JRV_bobbin_rail','全部120筒管的升降下龙筋',(0,0,.58),'translate:y',.35,.095)
    for y in row_y:
        B(rail,'JRV_rail_bottom',(8.38,y,-.0575),(13.25,.135,.015),'jrv_white','下龙筋薄壁底板，保留齿形带内腔','frame',.004)
        for sy in (-1,1):B(rail,'JRV_rail_side',(8.38,y+sy*.060,0),(13.25,.015,.115),'jrv_white','下龙筋薄壁侧板','frame',.004)
    # Functional main motors. Exact OEM electrical BOM/powers not published.
    for id,label,loc in [('JRV_flyer_motor','锭翼共用主驱动（功能分配推定）',(.71,.27,1.07)),('JRV_bobbin_motor','筒管共用卷绕驱动（功能分配推定）',(.71,.04,.43)),('JRV_rail_motor','下龙筋升降驱动（功能分配推定）',(.71,-.28,.27)),('JRV_draft_motor','机械牵伸共用驱动（功能分配推定）',(.71,.23,1.66))]:
        _jrov_axis_motor(root,id,label,loc,radius=.115 if 'draft' not in id else .095,length=.34)
    for id,label,y,z in [('JRV_flyer_distribution','锭翼单端长轴与转向分配',.27,1.07),('JRV_bobbin_distribution','筒管单端长轴与滑动传动',.04,.43),('JRV_rail_distribution','下龙筋公共升降传动',-.28,.27),('JRV_draft_distribution','三罗拉机械牵伸分配',.23,1.66)]:
        a=load(root,id,label,(0,y,z),'rotate:x',.8)
        C(a,id+'_shaft',(1.13 if 'draft' in id else 7.96,0,0),.017,.40 if 'draft' in id else 14.06,'steel','x','端部输入轴' if 'draft' in id else '纵向传动轴；轴系细节未公开','roller',20)
        C(a,id+'_coupling',(1.03,0,0),.039,.18,'steel','x','电机端外接联轴接口','roller',28)
    # Three full working roller lines; mechanical ratios are not invented.
    for line,(yy,zz) in enumerate([(.56,1.61),(.44,1.57),(.32,1.53)],1):
        dr=load(root,'JRV_draft_line_%d'%line,'第%d牵伸下罗拉线'%line,(0,yy,zz),'rotate:x',.55+line*.25)
        C(dr,'JRV_bottom_roller',(8.18,0,0),.019,13.6,'steel','x','整机分段连接下罗拉','roller',28)
        # Enclosed change gearing signals unknown ratios rather than fictional gears.
        B(root,'JRV_draft_end_gearcase',(1.39,yy,1.60),(.26,.14,.30),'jrv_grey','牵伸齿轮箱外壳；不复刻未公开齿数','frame',.014)
    for m in range(10):
        xa=origin+m*1.296; xb=xa+5*.216+.108
        # Group size 12 is selected reconstruction; public source confirms grouping only.
        _jrov_belt(root,'JRV_flyer_belt_%02d'%(m+1),'锭翼分组齿形带 %02d'%(m+1),xa,xb,row_y[0],row_y[1],1.365)
        _jrov_belt(rail,'JRV_bobbin_belt_%02d'%(m+1),'筒管分组圆弧齿形带 %02d'%(m+1),xa,xb,row_y[0],row_y[1],.025)
        for label,y,z in [('flyer',.27,1.07),('bobbin',.04,.43)]:
            B(root,'JRV_'+label+'_turnbox',(xa+.108,(y+.14)/2,z),(.13,abs(y-.14)+.10,.14),'jrv_grey','纵轴至垂直轴的外罩；内部未公开','frame',.01)
            C(root,'JRV_'+label+'_vertical_interface',(xa+.108,.14,(z+1.365)/2 if label=='flyer' else .5175),.012,1.365-z if label=='flyer' else .175,'steel','z','分组驱动垂直接口','roller',20)
            # Visible auxiliary pulley closes each distributed belt to its group.
        # Lift linkage deliberately not a hidden OEM gear reproduction.
        for xx in (xa+.08,xa+1.10):
            P(root,'JRV_lift_link',[(xx,-.28,.27),(xx+.08,-.28,.40),(xx+.08,-.28,.58)],.016,'steel','下龙筋升降支承连杆；布置推定','frame')
            B(rail,'JRV_lift_bracket',(xx+.08,-.13,-.03),(.075,.50,.065),'jrv_grey','升降连杆与两排龙筋连接座','frame',.006)
        # Sheet guards cover belt groups; removal/explode reveals functional reconstruction.
        sh=E('JRV_group_guard_%02d'%(m+1),(xa+.59,cy,1.365),root,'上龙筋分组检修罩','shell',explode=[0,0,.20])
        for sy in (-.285,.265):B(sh,'JRV_guard_top',(0,sy,.055),(1.28,.065,.025),'jrv_white','带锭颈引纱开槽的锭翼传动护罩','shell',.009)
        for z,par in [(1.365,root),(.025,rail)]:
            for xx,yy in [(xa,row_y[1]),(xb,row_y[0])]:C(par,'JRV_group_return_idler',(xx,yy,z),.036,.024,'jrv_grey','z','分组带端部回转导轮；位置推定','roller',28)
    for row,y in enumerate(row_y):
        for j in range(60):
            n=row*60+j+1;x=origin+j*.216+row*.108;tag='%03d'%n
            station=E('JRV_station_'+tag,(x,y,0),root,'完整粗纱工位 '+tag,'frame');station['positionIndex']=n;station['machineRow']='front' if row==0 else 'rear'
            f=load(station,'JRV_flyer_'+tag,'独立锭翼 '+tag,(0,0,1.25),'rotate:y',1.35)
            f['rovingFlyerIndex']=n;f['machineRow']=station['machineRow']
            C(f,'JRV_hollow_neck',(0,0,.055),.019,.16,'steel','z','悬锭空心颈管','roller',28)
            C(f,'JRV_flyer_pulley',(0,0,.115),.036,.024,'jrv_grey','z','锭翼同步带轮','roller',28)
            # Two open flyer wings, not a solid body; their sweep clears the roving cop.
            P(f,'JRV_flyer_wing',[(0,0,0),(.035,0,-.025),(.078,0,-.080),(.078,0,-.48)],.007,'jrv_dark','中空工作臂','roller')
            P(f,'JRV_flyer_balance',[(0,0,0),(-.035,0,-.025),(-.078,0,-.080),(-.078,0,-.48)],.007,'jrv_dark','对称平衡臂','roller')
            P(f,'JRV_presser',[(.078,0,-.43),(.070,.021,-.43),(.059,.027,-.43)],.005,'steel','压掌臂与卷装入口','roller')
            # Bobbins share the lifted lower rail but have their own rotating anchors.
            b=load(rail,'JRV_bobbin_'+tag,'独立筒管与下锭杆 '+tag,(x,y,.095),'rotate:y',1.55)
            b['rovingBobbinIndex']=n;b['machineRow']=station['machineRow']
            C(b,'JRV_lower_blade',(0,0,.235),.010,.52,'steel','z','下锭杆','roller',24)
            C(b,'JRV_bobbin_pulley',(0,0,-.070),.036,.024,'jrv_grey','z','筒管圆弧齿形带轮','roller',28)
            _jrov_cop(b,'JRV_package_'+tag,(0,0,.235))
            C(rail,'JRV_bearing_'+tag,(x,y,.065),.027,.07,'steel','z','筒管锭杆固定轴承座','frame',28)
            # Drafting working point per spindle; two apron straps and three nip pairs.
            draft=load(root,'JRV_draft_station_'+tag,'牵伸工位 '+tag,(x,0,0))
            for line,(yy,zz) in enumerate([(.56,1.61),(.44,1.57),(.32,1.53)],1):
                C(draft,'JRV_top_cot',(0,yy,zz+.039),.021,.074,'jrv_dark','x','第%d上胶辊'%line,'roller',24)
                C(draft,'JRV_cot_pin',(0,yy,zz+.039),.007,.09,'steel','x','胶辊轴端','frame',16)
            for z in (1.589,1.612):B(draft,'JRV_short_apron',(0,.423,z),(.074,.115,.007),'jrv_dark','双短皮圈','roller',.003)
            P(draft,'JRV_weight_arm',[(0,.585,1.68),(0,.43,1.68),(0,.30,1.60)],.012,'jrv_grey','YJ40A型弹簧加压摇架外形','frame')
            B(draft,'JRV_handle',(0,.30,1.64),(.035,.05,.027),'jrv_white','摇架操作柄','frame',.004)
            felt=load(root,'JRV_clean_felts_'+tag,'上下间歇回转清洁绒带 '+tag,(x,0,0))
            for base,offset in [(1.633,.025),(1.549,-.025)]:
                for zz in (base,base+offset):
                    fb=B(felt,'JRV_felt_surface',(.025,.44,zz),(.018,.253,.003),'jrv_grey','清洁绒带工作/返回面；驱动来源未公开','roller',.001)
                    fb.rotation_euler.x=math.atan2(.08,.24)
                for yy,zz in [(.32,base-.04+offset/2),(.56,base+.04+offset/2)]:C(felt,'JRV_felt_return_roller',(.025,yy,zz),.0125,.021,'steel','x','清洁绒带回转小辊','roller',20)
            P(station,'JRV_front_roving_path',[(0,.32-y,1.55),(0,.10-y,1.43),(0,0,1.33),(0,0,1.25),(.078,0,1.17),(.078,0,.82),(.055,.026,.82)],.0015,'jrv_yarn','前罗拉—锭翼顶—中空臂—压掌—筒管连续路径','material')
            # The parking/exchange side is in front, separate from spinning positions.
            hanger=load(root,'JRV_exchange_hanger_'+tag,'空管吊挂交换位 '+tag,(x,-.60-row*.23,2.28))
            C(hanger,'JRV_hanger_pin',(0,0,.065),.007,.15,'steel','z','吊锭销','frame',16)
            C(hanger,'JRV_empty_tube',(0,0,-.17),.020,.36,'jrv_red','z','完整空管','material',24)
            C(hanger,'JRV_empty_collar',(0,0,-.01),.026,.04,'jrv_white','z','空管顶套','material',24)
            socket=load(root,'JRV_doff_socket_'+tag,'落纱托管工位 '+tag,(x,-.60-row*.23,.25))
            C(socket,'JRV_socket_pin',(0,0,.12),.012,.24,'steel','z','外置落纱下托管销','frame',20)
            C(socket,'JRV_socket_base',(0,0,0),.035,.035,'jrv_green','z','托管座','frame',24)
            # 120 full 400mm feed cans, 4 rows x30; no sample-position omission.
            canrow=n%4; cancol=(n-1)//4;canx=2.04+cancol*.432;cany=1.20+canrow*.43+(0.45 if canrow>=2 else 0)
            c=E('JRV_can_'+tag,(canx,cany,0),root,'φ400条筒 '+tag,'material');c['sliverCanIndex']=n
            C(c,'JRV_can_wall',(0,0,.47),.20,.88,'jrv_white','z','条筒筒壁','material',40)
            for z in (.065,.90):T(c,'JRV_can_rim',(0,0,z),.197,.012,'steel','z','条筒金属圈','frame')
            C(c,'JRV_sliver_top',(0,0,.91),.182,.025,'jrv_yarn','z','棉条顶层','material',36)
            for k in range(4):T(c,'JRV_coil',(0,0,.927+k*.001),.04+k*.035,.008,'jrv_yarn','z','条筒表层圈条','material')
            # Separate feeders use longitudinal offset to preserve 120 distinct paths.
            P(root,'JRV_feed_path_'+tag,[(canx,cany,.93),(canx,cany,1.91),(x,.73,1.91),(x,.66,1.68),(x,.56,1.63),(x,.44,1.59),(x,.32,1.55)],.0021,'jrv_yarn','条筒—高架导条—三罗拉连续棉条','material')
    # External automatic doffer: shared lift/shift axes and complete 120-position carriers.
    for yy in (-.60,-.83):
        B(root,'JRV_exchange_top_track',(8.38,yy,2.41),(13.34,.055,.065),'steel','空满管交换顶部轨道','frame',.006)
        B(root,'JRV_doff_low_track',(8.38,yy,.22),(13.34,.10,.07),'jrv_white','外置落纱托架轨道','frame',.008)
    _jrov_axis_motor(root,'JRV_doff_lift_motor','外置落纱升降电机（数量/位置推定）',(1.43,-.70,.38),'z',.085,.25)
    lift=load(root,'JRV_doff_lift_transmission','外置落纱升降轴与链路',(1.43,-.70,0))
    C(lift,'JRV_doff_vertical_screw',(0,0,1.37),.015,1.73,'steel','z','升降立轴；传动细节未公开','roller',24)
    _jrov_axis_motor(root,'JRV_exchange_motor','空满管交换轨道共用电机（位置推定）',(14.83,-.70,2.36),'-x',.075,.24)
    ex=load(root,'JRV_exchange_drive','空满管吊挂轨道传动',(0,0,0))
    C(ex,'JRV_exchange_wheel',(14.65,-.70,2.36),.077,.045,'jrv_grey','x','端部交换驱动轮','roller',28)
    # Cleaning is air-driven at nozzles; they are not independent electric motors.
    _jrov_axis_motor(root,'JRV_suction_motor','机后工艺吸尘风机（电机安装推定）',(15.05,.62,.84),'-y',.11,.32)
    fan=load(root,'JRV_suction_impeller','集中工艺吸尘叶轮',(15.05,.385,.84),'rotate:z',1.8)
    C(fan,'JRV_suction_disc',(0,0,0),.18,.06,'steel','y','吸尘叶轮轮盘','roller',40)
    for k in range(10):
        a=k*math.tau/10;bl=B(fan,'JRV_fan_vane',(.11*math.cos(a),0,.11*math.sin(a)),(.12,.07,.018),'steel','叶轮工作片','roller',.002);bl.rotation_euler.y=-a
    shell=E('JRV_suction_shell',(15.05,.385,.84),root,'吸尘风机蜗壳','shell',explode=[.25,0,.15]);C(shell,'JRV_fan_cover',(0,0,0),.22,.20,'jrv_grey','y','风机壳体','shell',40)
    P(root,'JRV_suction_main',[(15.05,.43,.75),(14.8,.63,.54),(1.90,.63,.54)],.055,'jrv_grey','机后吸尘总管','frame')
    for j in range(60):
        x=origin+j*.216
        P(root,'JRV_clean_branch',[(x,.63,.54),(x,.67,1.42),(x,.34,1.46)],.009,'jrv_grey','牵伸下部清洁吸口','frame')
    # Traveling blower assembly is supported on its complete guide rail.
    B(root,'JRV_cleaner_track',(8.38,.84,2.02),(13.34,.065,.065),'steel','巡回吹吸清洁器运行轨道','frame',.006)
    for x in (1.84,5.73,9.62,14.96):B(root,'JRV_cleaner_support',(x,.84,1.03),(.05,.05,2.02),'jrv_white','清洁轨道落地支承','frame',.005)
    carriage=load(root,'JRV_cleaner_carriage','巡回清洁器行走小车',(6.26,.84,2.12),'translate:x',.18,.30)
    B(carriage,'JRV_cleaner_chassis',(0,0,0),(.55,.32,.15),'jrv_white','清洁器底盘','frame',.018)
    motor(carriage,'JRV_cleaner_travel_motor','巡回清洁器行走电机',(0,.10,.12),axis='-y',radius=.065,length=.18,style='gear')
    wheel=load(carriage,'JRV_cleaner_travel_wheels','行走减速输出与承重轮',(0,-.04,.12),'rotate:z',.6)
    B(wheel,'JRV_travel_reducer',(0,0,-.085),(.065,.065,.18),'jrv_grey','行走减速器外壳；内部传动未公开','frame',.009)
    C(wheel,'JRV_drive_wheel',(0,0,-.17),.06,.035,'jrv_dark','y','轨道行走轮','roller',24)
    motor(carriage,'JRV_cleaner_fan_motor','巡回清洁器吹吸风机',(0,0,.32),axis='x',radius=.075,length=.22)
    B(carriage,'JRV_cleaner_fan_mount',(0,0,.232),(.42,.24,.028),'jrv_grey','吹吸电机安装横板','frame',.004)
    for sx in (-1,1):B(carriage,'JRV_cleaner_mount_leg',(sx*.18,0,.1465),(.025,.20,.143),'jrv_grey','风机托架支承腿','frame',.003)
    cf=load(carriage,'JRV_cleaner_fan','巡回清洁器叶轮',(.16,0,.32),'rotate:x',1.5)
    C(cf,'JRV_cleaner_impeller',(0,0,0),.11,.08,'steel','x','清洁器叶轮','roller',32)
    C(carriage,'JRV_cleaner_housing',(.16,0,.32),.14,.17,'jrv_white','x','清洁器蜗壳','shell',32)
    for yy in (-.18,.18):P(carriage,'JRV_cleaner_hose',[(.16,yy,.30),(.25,yy,.08),(.25,yy,-.45),(.20,yy,-.64)],.025,'jrv_grey','巡回吹吸柔性管','frame')
    # OEM photo has overhead feed support; model explicitly avoids inventing sensors as drives.
    for yy in (1.20,1.63,2.51,2.94):
        C(root,'JRV_feed_support_rail',(8.37,yy,1.91),.014,13.0,'steel','x','全机导条支承杆','frame',20)
        for xx in (1.88,5.79,9.68,14.92):C(root,'JRV_feed_support_post',(xx,yy,.96),.016,1.92,'steel','z','导条架支柱','frame',20)

BUILDERS={'jingwei_jwf1458a':build_jingwei_jwf1458a}
