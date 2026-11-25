"""Two selected single-level stenter lines. Blender axes: travel X, fabric width Y, height Z.

Installation offsets, fan and exhaust arrangements lacking a dimensioned drawing are
identified in the matching research records. Model only accessible motor exteriors.
"""

M['ys_navy'] = mat('Y2088 deep blue enamel', (.047,.091,.20), .26,.36)
M['mf_mint'] = mat('888 TwinAir pale green enamel', (.28,.59,.50), .25,.42)
M['st_porcelain'] = mat('Warm white enclosure', (.82,.85,.81), .24,.40)
M['st_filter'] = mat('Removable filter mesh', (.20,.23,.22), .54,.58)
M['st_cloth'] = mat('Knitted cloth on the working span', (.79,.57,.34), .01,.83)
M['st_woven'] = mat('Woven cloth on the working span', (.33,.50,.67), .01,.77)

YO = dict(chambers=8, width=2.2, pitch=3.0, pads=2, paint='ys_navy',
          heat='gas', cloth='st_cloth', independent=True)
MF = dict(chambers=4, width=2.0, pitch=3.0, pads=1, paint='mf_mint',
          heat='oil', cloth='st_woven', independent=False)
WEB_Z = 1.24


def frame(parent, key, x, length, width, height, paint):
    group=E(key,(x,0,0),parent,'机架、横梁和地脚')
    for xx in (-length/2,length/2):
        for yy in (-width/2,width/2):
            B(group,'column',(xx,yy,height/2),(.096,.10,height),paint,'承重立柱')
            B(group,'footplate',(xx,yy,.035),(.21,.23,.07),'steel','可调地脚板')
        B(group,'crossmember',(xx,0,height),(.10,width+.12,.10),paint,'机架横梁')
    for yy in (-width/2,width/2):
        B(group,'sidebeam',(0,yy,.26),(length,.10,.15),paint,'承台纵梁')
    return group


def roller(parent, key, label, x, z, width, radius=.10, material='steel', speed=1.0):
    group=load(parent,key,label,(x,0,z),'rotate:z',speed)
    C(group,'barrel',(0,0,0),radius,width,material,'y',label,n=40)
    for side in [-1,1]:
        C(group,'journal',(0,side*(width/2+.085),0),radius*.28,.17,'steel','y','外伸轴颈',n=20)
        C(parent,'pillow',(x,side*(width/2+.11),z),radius*.55,.065,'dark','y','外置轴承座','frame',24)
    B(group,'roll_index',(0,-width*.45,radius),(.016,.08,.006),'orange','辊面方向标志','roller',.002)
    return group


def drive_roll(parent, key, label, x, z, span):
    motor(parent,key,label,(x,-span/2-.46,z),'y',.102,.29,'gear')
    gear=load(parent,key+'_gear','减速机输出与辊颈',(x,-span/2-.22,z))
    B(gear,'gear_case',(0,0,0),(.24,.20,.25),'dark','减速箱外壳','transmission',.023)
    C(gear,'gear_hub',(0,.13,0),.054,.12,'steel','y','输出轴套','transmission',24)


def cloth(parent, points, width, material):
    verts=[(x,side*width/2,z) for x,z in points for side in [-1,1]]
    faces=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(points)-1)]
    mesh=bpy.data.meshes.new('selvedge_to_selvedge');mesh.from_pydata(verts,[],faces);mesh.materials.append(M[material]);mesh.update()
    web=_s3_obj('continuous_web',mesh,(0,0,0),parent,'从进布架经轧点、针链至出布的连续布面','material')
    web['materialPath']=True
    for side in [-1,1]:
        P(parent,'selvedge',[(x,side*width/2,z+.004) for x,z in points],.006,'cloth','工作布边','material')


def padder(root, k, x, cfg):
    span=cfg['width']+.18
    frame(root,k+'_frame',x,.92,span+.30,1.14,cfg['paint'])
    B(root,'pad_bath',(x,0,.54),(.85,span+.10,.26),'steel','轧槽和回液盘','frame',.045)
    for s in [-1,1]:
        B(root,'pad_cheek',(x,s*(span/2+.16),1.09),(.49,.15,.88),cfg['paint'],'轧车轴承侧板','frame',.06)
    roller(root,k+'_bottom','主动下轧辊',x,1.10,span,.145,'black')
    roller(root,k+'_top','接触传动上轧辊',x,1.398,span,.15,'steel',-1)
    drive_roll(root,k+'_motor','轧辊驱动电机',x,1.10,span)
    pressure=load(root,k+'_pressure','两端轧辊加载装置',(x,0,1.47))
    for s in [-1,1]:
        y=s*(span/2+.13)
        C(pressure,'press_body',(0,y,.23),.068,.29,'st_porcelain','z','加载缸体','frame')
        C(pressure,'press_rod',(0,y,.024),.027,.13,'steel','z','活塞杆与压头','frame')
        P(pressure,'press_hose',[(.02,y,.36),(.15,y,.42),(.24,y,.32)],.012,'black','加载管路')


def loop_points(start, end, center, sign, radius):
    points=[]
    for j in range(17):
        a=-math.pi/2+math.pi*j/16
        points.append((end+radius*math.cos(a),center+sign*radius*math.sin(a),0))
    for j in range(17):
        a=math.pi/2+math.pi*j/16
        points.append((start+radius*math.cos(a),center+sign*radius*math.sin(a),0))
    return points


def chain_carriers(parent, points, count):
    # One mesh for repeated carrier plates and needles keeps the long rail cheap to render.
    vertices=[];faces=[]
    segments=[(Vector(a),Vector(b)) for a,b in zip(points,points[1:]+points[:1])]
    lengths=[(b-a).length for a,b in segments];perimeter=sum(lengths)
    faces_box=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    for i in range(count):
        offset=(i+.5)*perimeter/count
        for (a,b),length in zip(segments,lengths):
            if offset<=length:
                t=(b-a)/length;p=a+t*offset;v=Vector((-t.y,t.x,0))
                n=len(vertices)
                for z in [.017,.038]:
                    for yy in [-.036,.036]:
                        for xx in [-.056,.056]:vertices.append(tuple(p+t*xx+v*yy+Vector((0,0,z))))
                faces.extend(tuple(n+h for h in f) for f in faces_box)
                for xx in [-.028,.028]:
                    n=len(vertices);base=p+t*xx
                    for h in range(5):
                        angle=h*math.tau/5
                        vertices.append((base.x+.006*math.cos(angle),base.y+.006*math.sin(angle),.038))
                    vertices.append((base.x,base.y,.069))
                    faces.extend((n+h,n+(h+1)%5,n+5) for h in range(5))
                break
            offset-=length
    mesh=bpy.data.meshes.new('linked_pin_plates');mesh.from_pydata(vertices,[],faces);mesh.materials.append(M['steel']);mesh.update()
    _s3_obj('pin_plates',mesh,(0,0,0),parent,'闭合针板链及刺针，节距按外观重建','roller')


def stenter_chain(root, cfg, side, sign, start, end):
    tag='chain_'+side; inner=cfg['width']/2; radius=.095
    center=sign*(inner+radius)
    rail=load(root,tag,('左' if sign<0 else '右')+'侧闭合工作链',(0,0,WEB_Z-.06))
    rail['stenterChainSide']=side
    path=loop_points(start,end,center,sign,radius)
    e5_strip(rail,tag+'_loop',path,.048,.052,True,'针板链工作边、回程边与两端回转')
    chain_carriers(rail,path,max(48,round((2*(end-start)+math.tau*radius)/.14)))
    # The highlighted carrier follows the same fixed rail at constant linear speed.
    for i,phase in enumerate([0,.5]):
        marker=E(tag+'_travel_'+str(i),path[i*len(path)//2],rail,'运行中的针板链节','roller')
        marker['stationMotion']='travel:path';marker['motionSpeed']=.065
        marker['motionPhase']=phase
        marker['motionPath']=[v for x,y,z in path for v in (x,z,-y)]
        B(marker,'chain_witness',(0,0,.047),(.115,.078,.035),'orange','运动观察链节','roller',.008)
    for suffix,x in [('idler',start),('wheel',end)]:
        wheel=load(rail,tag+'_'+suffix,'回转链轮' if suffix=='idler' else '出口主动链轮',(x,center,0),'rotate:y',sign*1.4)
        C(wheel,'wheel_web',(0,0,0),radius,.065,'steel','z','水平回转链轮','roller',32)
        for t in range(12):
            a=t*math.tau/12
            tooth=B(wheel,'chain_tooth',(.096*math.cos(a),.096*math.sin(a),0),(.022,.016,.049),'dark','链轮轮齿','roller',.004)
            tooth.rotation_euler.z=a
    return center


def chain_drive(root, cfg, start, end):
    centers=[stenter_chain(root,cfg,side,sign,start,end) for side,sign in [('left',-1),('right',1)]]
    if cfg['independent']:
        for side,y in zip(['left','right'],centers):
            k='main_'+side
            motor(root,k,'主链立式三相交流变频齿轮电机',(end,y,.59),'z',.135,.37,'gear')
            head=load(root,k+'_reducer','立式减速输出至主动链轮',(end,y,.91))
            B(head,'drive_housing',(0,0,0),(.29,.30,.24),cfg['paint'],'齿轮箱','transmission',.042)
            C(head,'wheel_shaft',(0,0,.17),.05,.18,'steel','z','链轮输出轴','transmission')
    else:
        y=centers[0]-.46
        motor(root,'main_motor','主链驱动示意',(end,y,.91),'y',.12,.33,'gear')
        gear=load(root,'main_dist','两条针链的动力分配示意',(end,0,.91))
        C(gear,'cross_shaft',(0,0,0),.044,centers[1]-y-.10,'steel','y','等效横向传动轴','transmission')
        for yy in centers:
            B(gear,'right_angle_head',(0,yy,0),(.18,.20,.17),'dark','链轮转向传动示意','transmission')
            C(gear,'upright_output',(0,yy,.15),.04,.25,'steel','z','链轮轴','transmission')


def fan_module(parent, k, label, loc, axis, radius, chamber=None):
    x,y,z=loc; sign=1 if axis=='y' else -1
    rotor=load(parent,k+'_wheel',label+'叶轮',loc,'rotate:z',sign*2.3)
    if chamber is not None:rotor['stenterFanChamberIndex']=chamber
    C(rotor,'back_disc',(0,0,0),radius,.035,'steel','y','叶轮后盘','roller')
    C(rotor,'hub',(0,-sign*.055,0),radius*.23,.13,'dark','y','叶轮轴套','roller')
    for j in range(12):
        a=j*math.tau/12
        blade=B(rotor,'blade',(radius*.62*math.sin(a),sign*.055,radius*.62*math.cos(a)),
                (radius*.58,.11,.024),'steel','离心叶轮叶片','roller',.004)
        blade.rotation_euler.y=a+.48
    motor(parent,k+'_motor',label+'电机',(x,y-sign*(.21+.13),z),axis,.102,.285)
    C(parent,'fan_mount',(x,y-sign*.19,z),radius*1.07,.075,'st_porcelain','y','风机安装面板','shell')
    for r in [.68,.95]:
        T(parent,'fan_rim',(x,y-sign*.235,z),radius*r,.012,'dark','y','检修防护圈','shell')
    return rotor


def nozzles(parent,k,width,z,up,pitch):
    nozzle=load(parent,k,('上' if up else '下')+'风道与横向喷嘴列',(0,0,z))
    sign=-1 if up else 1
    for j in range(7):
        x=(j-3)*pitch/7.5
        B(nozzle,'air_bar',(x,0,0),(.15,width+.05,.084),'steel','横向均压喷嘴箱','roller',.023)
        for offset in [-.043,.043]:
            B(nozzle,'slot',(x+offset,0,sign*.046),(.012,width-.08,.008),'dark','送风狭缝','roller',.002)
    return nozzle


def chamber(root, cfg, n, first):
    pitch=cfg['pitch'];x=first+(n-.5)*pitch
    width=cfg['width']; half=width/2+.45;paint=cfg['paint'];k='c'+str(n).zfill(2)
    cell=E(k+'_chamber',(x,0,0),root,'第 '+str(n)+' 节保温烘箱');cell['heatedChamberIndex']=n
    roof=1.97 if cfg['independent'] else 2.22
    bottom=.44 if cfg['independent'] else .34
    enclosure=paint if cfg['independent'] else 'st_porcelain'
    body=frame(cell,k+'_bed',0,pitch-.14,2*half-.15,roof,enclosure)
    B(body,'sill',(0,0,.24),(pitch-.05,2*half,.20),'dark','烘箱底座')
    B(body,'insulated_floor',(0,0,bottom+.07),(pitch-.025,2*half,.14),'st_porcelain','隔热底板','shell',.025)
    B(body,'insulated_roof',(0,0,roof),(pitch-.025,2*half+.08,.14),enclosure,'分节保温顶板','shell',.025)
    for s in [-1,1]:
        cover=E('inspection_doors',(0,s*half,0),cell,'侧检修门和滤网','shell',explode=[0,.12,-s*.55])
        for j in [-1,1]:
            xx=j*pitch*.245
            depth=.15 if cfg['independent'] else .07
            B(cover,'door',(xx,-s*(depth-.07)/2,(roof+bottom)/2),(pitch*.48,depth,roof-bottom),enclosure,'可开启保温检修门','shell',.034)
            if cfg['independent']:
                B(cover,'blue_fascia',(xx,s*.043,.54),(pitch*.48,.035,.28),paint,'蓝色门底包边','shell')
                for h in [-.46,.46]:B(cover,'exposed_hinge',(xx-pitch*.198,s*.05,1.28+h),(.055,.034,.13),'steel','门铰链','shell')
            else:
                B(cover,'mint_panel',(xx,s*.045,1.36),(pitch*.44,.035,.95),paint,'浅绿色检修面板','shell',.047)
            B(cover,'latch',(xx+pitch*.175,s*.074,1.43),(.025,.056,.16),'dark','检修拉手','shell',.005)
        B(cover,'seam_seal',(0,s*.05,(roof+bottom)/2),(.018,.012,roof-bottom-.06),'black','保温门接缝','shell',.002)
        B(cover,'lint_drawer',(.58,s*.064,roof-.15),(.75,.055,.12),'st_filter','抽拉滤网外口','shell')
    for up,side,z in [(True,-1,1.72),(False,1,.74)]:
        level='upper' if up else 'lower';fk=k+'_'+level
        fan_x=-.48
        if cfg['independent']:
            side=-1 if n%2 else 1
            fan_x=-.66 if up else .66
            z=.89
        fan_module(cell,fk,'第 '+str(n)+' 箱'+('上' if up else '下')+'循环风机',
                   (fan_x,side*(half+.005),z),'y' if side<0 else '-y',.235,n)
        nozzles(cell,fk+'_nozzles',width,WEB_Z+(.19 if up else -.17),up,pitch)
        air_z=1.58 if up else .89
        B(cell,'side_plenum',(0,side*(half-.13),air_z),(pitch-.14,.20,.23),'steel','循环风侧部静压箱','frame',.038)
        B(cell,'fan_damper',(fan_x,side*(half-.13),(z+air_z)/2),(.32,.20,abs(air_z-z)+.12),'steel','风道转换口','frame',.025)
    heat=load(cell,k+'_heat','间接加热换热器' if cfg['independent'] else '导热油翅片盘管',(0,0,0))
    if cfg['independent']:
        B(heat,'gas_exchanger',(0,half-.24,1.56),(.54,.28,.52),'dark','间接燃气换热箱','frame',.05)
        for j in range(4):C(heat,'heat_tube',(-.18+j*.12,half-.23,1.55),.037,.65,'steel','z','换热管束','frame',18)
    else:
        for j in range(11):B(heat,'oil_fin',(-.57+j*.113,half-.18,1.54),(.018,.28,.51),'steel','导热油换热翅片','frame',.003)
        for z in [1.35,1.72]:P(heat,'oil_header',[(-.71,half+.08,z),(-.71,half-.16,z),(.72,half-.16,z),(.72,half+.08,z)],.037,'copper','供回油集管')
    screw=load(cell,k+'_screw','本箱调幅丝杆及对称导轨座',(0,0,.85),'rotate:z',.36)
    C(screw,'screw',(0,0,0),.028,2*half+.2,'steel','y','横向调幅丝杆','transmission')
    for s in [-1,1]:
        for j in range(8):T(screw,'thread_turn',(0,s*(width/2-.24+j*.05),0),.031,.005,'steel','y','丝杆牙形示意','transmission')
        B(cell,'rail_support',(0,s*(width/2+.10),1.015),(.20,.24,.32),'dark','轨座及调幅螺母','frame')
    motor(cell,k+'_width_motor','第 '+str(n)+' 箱调幅电机',(0,-half-.27,.85),'y',.081,.22,'gear')


def gantry(root,x,span,z,paint,label):
    frame(root,label+'_gantry',x,.32,span+.32,z,paint)
    roller(root,label+'_guide','高位导布辊',x,z-.12,span,.085)


def cart(root,x,width,ma,label):
    bin=E('cloth_truck',(x,0,0),root,label+'和折叠布层')
    B(bin,'truck_base',(0,0,.22),(1.15,width+.14,.11),'steel','布车底盘')
    for x1 in [-.53,.53]:
        B(bin,'truck_end',(x1,0,.47),(.055,width+.1,.46),ma,'布车挡板')
        for y in [-width*.4,width*.4]:
            C(bin,'truck_wheel',(x1*.86,y,.11),.082,.055,'dark','y','脚轮','frame')
    for j in range(5):
        B(bin,'fold',(0,0,.32+.05*j),(.91-.017*(j%2),width-.065,.056),'cloth','摆落布层','material',.025)


def make_line(root,cfg):
    width=cfg['width'];span=width+.17;pitch=cfg['pitch'];n=cfg['chambers'];first=0.;last=n*pitch
    root['heatedChamberCount']=n
    start=first-1.35;end=last+1.55
    pads=[-6.15,-4.42] if cfg['pads']==2 else [-4.70]
    entrance=pads[0]-1.72
    gantry(root,entrance,span,2.42,cfg['paint'],'entry')
    if cfg['independent']:
        cart(root,entrance-.68,width,cfg['paint'],'针织进布车')
    roller(root,'entry_low','入布张力导辊',entrance+.44,.81,span,.093)
    weave=[(entrance-.62,.64),(entrance-.09,2.29),(entrance,2.39),(entrance+.09,2.34),(entrance+.35,.82),(entrance+.44,.716)]
    for i,x in enumerate(pads,1):
        padder(root,'pad'+str(i),x,cfg)
        weave.extend([(x-.38,.71),(x-.22,1.14),(x,1.246),(x+.26,1.25)])
    frame(root,'pinning_frame',-1.82,2.30,span+.24,1.48,cfg['paint'])
    for i,(x,z) in enumerate([(-3.13,1.36),(-2.52,1.12),(-2.0,1.38)]):
        roller(root,'entrance_'+str(i),'展布辊' if i==0 else '超喂辊' if i==1 else '针前导布辊',x,z,span,.095,'black' if i==1 else 'steel')
        weave.append((x,z+(.098 if i!=1 else -.098)))
    drive_roll(root,'overfeed_motor','超喂辊电机',-2.52,1.12,span)
    for s in [-1,1]:
        C(root,'edge_brush',(-1.24,s*(width/2-.04),1.36),.117,.19,'dark','y','进针压边毛刷','roller',40)
        B(root,'edge_sensor',(-1.50,s*(width/2+.09),1.46),(.10,.077,.07),'orange','针前布边检测头','frame')
        if cfg['independent']:
            k='edge_'+('left' if s<0 else 'right')
            y=s*(width/2-.05)
            edge=load(root,k+'_roll','针前独立喂边轮',(-1.64,y,1.32),'rotate:z',1.15)
            C(edge,'feed_wheel',(0,0,0),.088,.19,'black','y','布边超喂轮')
            motor(root,k+'_motor','布边超喂驱动',(-1.64,y+s*.34,1.32),'y' if s<0 else '-y',.065,.19,'gear')
            C(root,'uncurl_nozzle',(-1.80,y,1.37),.024,.11,'steel','y','压缩空气解卷边喷嘴','frame')
    chain_drive(root,cfg,start,end)
    for i in range(1,n+1):chamber(root,cfg,i,first)
    for x in [first,last]:frame(root,'seal_portal',x,.17,span+.59,1.94,cfg['paint'])
    for side in [-1,1]:
        B(root,'service_conduit',(last/2,side*(width/2+.47),.40),(last,.075,.075),cfg['paint'],'检修侧贯通线槽')
    exhaust_x=last*.58;half=width/2+.45
    fan_module(root,'exhaust','集中排湿风机',(exhaust_x,-.19,2.56),'y',.24)
    B(root,'exhaust_header',(last/2,.22,2.48),(last-.20,.25,.24),'steel','排湿汇流风道','frame',.045)
    for i in range(n):
        xx=(i+.5)*pitch
        base=2.04 if cfg['independent'] else 2.29
        C(root,'branch_flue',(xx,.22,(base+2.40)/2),.09,2.40-base,'steel','z','烘箱抽风支管','frame')
    C(root,'stack',(exhaust_x,-.19,2.83),.16,.35,'steel','z','排湿风机排出口','frame')
    if cfg['independent']:
        fan_module(root,'makeup','热回收补风机',(exhaust_x+.93,.72,2.55),'-y',.22)
        B(root,'heat_recovery',(exhaust_x+.48,.52,2.48),(.92,.40,.38),'st_porcelain','排湿与新风换热模块','frame',.04)
        for j in range(8):
            B(root,'recovery_fins',(exhaust_x+.12+.09*j,.52,2.69),(.026,.36,.035),'steel','换热模块外侧检修加强筋')
    else:
        probe=load(root,'thermat_probe','Thermat 烘房出口测温点',(last-.12,-half+.11,1.68))
        P(probe,'temp_probe',[(0,0,0),(0,.22,0),(0,.29,-.08)],.012,'steel','插入式温度探头')
        B(probe,'junction',(0,-.04,0),(.11,.075,.085),'orange','传感器接线盒','frame')
        monitor=load(root,'pin_monitor','进针布边光电检测位置',(start+.11,0,1.42))
        for s in [-1,1]:
            B(monitor,'optical_head',(0,s*(width/2+.08),0),(.11,.068,.072),'dark','光电检测头','frame',.01)
            C(monitor,'sensor_lens',(0,s*(width/2+.04),0),.018,.012,'glass','y','传感器镜面','frame')
    frame(root,'cooling',last+.80,1.45,span+.35,1.48,cfg['paint'])
    fan_module(root,'cool','冷却风机',(last+.75,-half,.82),'y',.22)
    cool=load(root,'cool_bar','出布冷却风箱',(last+.75,0,1.03))
    for xx in [-.26,0,.26]:B(cool,'cool_slot',(xx,0,0),(.13,span,.06),'steel','冷却喷风排','roller')
    exit_x=end+1.43
    gantry(root,exit_x,span,2.71,cfg['paint'],'exit')
    roller(root,'pull_roll','出布牵引辊',end+.61,1.61,span,.102,'black')
    drive_roll(root,'outfeed_motor','出布牵引电机',end+.61,1.61,span)
    swing=load(root,'fold_arm','摆布架与摆布嘴',(exit_x+.22,0,2.29),'oscillate:z',.94,.25)
    for side in [-1,1]:
        P(swing,'swing_link',[(0,side*span/2,0),(.12,side*span/2,-.38),(.10,side*span/2,-.95)],.025,'steel','摆布连杆')
    for xx in [.04,.16]:C(swing,'fold_bar',(xx,0,-.93),.032,span,'steel','y','摆布嘴导杆','roller')
    drive_roll(root,'folder_motor','摆布驱动电机',exit_x+.22,2.29,span)
    cart(root,exit_x+.34,width,cfg['paint'],'出布车')
    weave.extend([(start,WEB_Z),(last,WEB_Z),(end,WEB_Z),(end+.61,1.72),(exit_x,2.68),(exit_x+.20,2.61),(exit_x+.32,1.39)])
    cloth(root,weave,width,cfg['cloth'])
    B(root,'hmi_support',(start-.10,-half-.47,.70),(.065,.065,1.40),'steel','操作台支座')
    _s3_hmi(root,(start-.10,-half-.47,1.56),'进布与各烘箱控制盘')


def build_yoantion(root):
    make_line(root,YO)


def build_monfongs(root):
    make_line(root,MF)


BUILDERS={'yoantion_y2088':build_yoantion,'monfongs_888_twinair':build_monfongs}
