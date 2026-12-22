# 特雷森学院 · V4.10.3  /  暖黄陶砖和狗牙根草坪
def apply_4103(s,folder):
    import bpy, numpy as np, math, json, random, pathlib, os
    from mathutils import Vector
    from math import pi,cos,sin,atan2
    folder=pathlib.Path(folder)
    ctrl=s.objects.get('环境 · 天气、时间与季节')
    if ctrl is None or '侧厅旧墙' not in ctrl:raise RuntimeError('请在 V4.10.1 或 4.10.2 的副本上运行。没有原版时请运行 Build-4103.py。')
    if '砖面细节' in ctrl:print('V4.10.3 已加载');return
    bed=bpy.data.collections['B4 ｜ 林下小径与草坪']
    old=[o for o in bed.objects if o.name.startswith('侧庭 ｜ 草坪分块')]
    stump=s.objects['中空树桩 ｜ 根张、断面与内壁']
    objs=[s.objects[n] for n in ('弧墙 · 三十皮错缝黄砖','拱窗 · 六组放射券砖')]
    if len(old)!=84 or any(o.animation_data for o in old) or (stump.location-Vector((45.11,8.45,0))).length>.005 or any(v.data.users!=1 or v.location.length>.001 or 'Kiln' not in v.data.attributes for v in objs):raise RuntimeError('侧庭的物体或草坪布局已改变，请使用原版侧庭副本。')
    if any(m.frame in (984,985) for m in s.timeline_markers):raise RuntimeError('第 984、985 帧须空出给新机位。')
    if '侧厅雨窗' not in ctrl:
        code=(folder/'Rain-4102.py').read_text(encoding='utf-8')
        exec(compile(code,'Rain-4102.py','exec'),{'__name__':'__main__'})
    def image(name,srgb=False):
        im=bpy.data.images.load(str(folder/name),check_existing=False)
        im.colorspace_settings.name='sRGB' if srgb else 'Non-Color'
        im.pack()
        im.filepath='//textures/'+name
        return im
    kiln=image('Kiln016.png')
    leaf=image('grass_bermuda_01_diff_4k.jpg',True)
    species=json.loads((folder/'leaves.json').read_text())
    ctrl['砖面细节']=1.
    ctrl.id_properties_ui('砖面细节').update(min=0.,max=1.,default=1.,description='0 保留上版的纯程序砖面，1 显示 Bricks016 细节')
    ctrl['草坪试片']=True
    ctrl.id_properties_ui('草坪试片').update(description='切换 B 厅原草坪与狗牙根混合草地')
    sky=s.objects['43.1 ｜ 实际时刻与天空']
    def param(sock,expr,*links):
        f=sock.driver_add('default_value').driver;f.type='SCRIPTED'
        for k,obj,tag in links:
            v=f.variables.new();v.name=k;v.type='SINGLE_PROP';v.targets[0].id=obj;v.targets[0].data_path='["'+tag+'"]'
        f.expression=expr
    def link(a,v):
        if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,a)
        else:a.default_value=v
    def node(t,label,x,y):
        a=nt.nodes.new('ShaderNode'+t);a.label=label;a.name='B103 · '+label;a.location=(x,y)
        return a
    def mix(label,x,y,f,left,right,blend='MIX'):
        a=node('MixRGB',label,x,y);a.blend_type=blend
        for j,item in enumerate((f,left,right)):link(a.inputs[j],item)
        return a.outputs[0]
    def op(label,x,y,t,*args):
        a=node('Math',label,x,y);a.operation=t
        for j,val in enumerate(args):link(a.inputs[j],val)
        return a.outputs[0]
    def slope(label,x,y,t,l,r,lo,hi):
        a=node('MapRange',label,x,y);a.interpolation_type='SMOOTHSTEP';a.clamp=True
        for i,v in enumerate([t,l,r,lo,hi]):link(a.inputs[i],v)
        return a.outputs[0]
    def tex(label,x,y,im,coord):
        a=node('TexImage',label,x,y);a.image=im;a.extension='EXTEND';link(a.inputs[0],coord);return a.outputs[0]
    def driven(label,x,y,expr,*links):
        a=node('Value',label,x,y).outputs[0];param(a,expr,*links);return a
    def tint(h):
        return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1.,)
    # Isolate the front, edge and return vertices of each Kiln seed. Develop in arc length.
    def map_bricks(o,arch):
        m=o.data;nv=len(m.vertices)
        p=np.empty((nv,3),np.float32);a=np.empty_like(p)
        m.vertices.foreach_get('co',p.ravel());m.attributes['Kiln'].data.foreach_get('vector',a.ravel())
        x=6.86*np.arctan2(2-p[:,1],57-p[:,0]);z=p[:,2]
        ids=np.r_[0,1+np.nonzero(a[1:,2]!=a[:-1,2])[0],nv]
        assert len(ids)-1==o['件数']
        uv=np.empty((nv,2),np.float32)
        q=random.Random(3251+int(arch))
        for i,j in zip(ids,ids[1:]):
            u=x[i:j].copy();v=z[i:j].copy()
            if arch:
                pitch=pi*6.86/7
                u-=round(float(u.mean())/pitch)*pitch;v-=2.887
                theta=np.arctan2(v/1.1,-u/1.388)
                radius=np.hypot(u/1.388,v/1.1)
                u,v=radius*.99,theta*1.17
            du=max(.004,float(np.ptp(u)));dv=max(.005,float(np.ptp(v)))
            u=(u-u.min())/du;v=(v-v.min())/dv
            k=q.randrange(18)
            sx=min(.973,du/.309)*q.uniform(.86,1.);sy=min(.941,dv/.108)*q.uniform(.89,1.)
            if q.random()<.5:u=1-u
            if q.random()<.5:v=1-v
            uv[i:j,0]=(k%3+.012+q.random()*(.974-sx)+u*sx)/3
            uv[i:j,1]=(k//3+.029+q.random()*(.942-sy)+v*sy)/6
        assert np.isfinite(uv).all() and np.all(uv>=0) and np.all(uv<=1.0001)
        l=np.empty(len(m.loops),dtype=np.int32);m.loops.foreach_get('vertex_index',l)
        uvmap=m.uv_layers.new(name='陶土 · 逐砖展开')
        uvmap.data.foreach_set('uv',uv[l].ravel());m.update()
        o['素材溯源']='ambientCG Bricks016 4K · 18 组原砖内区，排除原灰缝。砖色和雨后差异按参考暂拟。'
    for i,o in enumerate(objs):map_bricks(o,i)
    mat=objs[0].data.materials[0].copy();mat.name='B103 · 暖麦色熟陶 / 016'
    for ob in objs:ob.data.materials[0]=mat
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    oldcol,oldr,oldn=[bs.inputs[x].links[0].from_socket for x in ('Base Color','Roughness','Normal')]
    bs.location=(2310,1410);out.location=(2690,1410)
    uv=node('UVMap','弧墙与放射窗拱',300,220);uv.uv_map='陶土 · 逐砖展开'
    rgb=tex('016 · 明度 / 高度 / 粗糙度',510,150,kiln,uv.outputs[0])
    parts=node('SeparateXYZ','线性三通道',875,110);link(parts.inputs[0],rgb)
    fac=driven('表面实拍细节',950,1210,'f',('f',ctrl,'砖面细节'))
    luma=slope('保留麦黄色阶',1150,880,parts.outputs[0],.427,.584,.57,1.51)
    texcol=mix('矿物明暗',1400,1280,.79,oldcol,luma,'MULTIPLY')
    patina=slope('窑面沉积',1140,550,parts.outputs[2],.50,.75,0.,.43)
    warm=mix('烟熏与浅色砂斑',1640,1210,patina,texcol,(.85,.837,.762,1),'MULTIPLY')
    c=mix('原砖 / 手工调色',1900,1430,fac,oldcol,warm)
    roughmix=op('颗粒分光',1390,490,'MULTIPLY_ADD',parts.outputs[2],.57,-.314)
    rr=op('湿润区仍保留漫反射',1780,610,'MULTIPLY_ADD',fac,roughmix,oldr);rr.node.use_clamp=True
    bump=node('Bump','砖坯天然砂眼',1740,265);link(bump.inputs['Height'],parts.outputs[1])
    link(bump.inputs['Strength'],op('控制陶土砂纹',1370,176,'MULTIPLY',fac,.76));link(bump.inputs['Distance'],.0035);link(bump.inputs['Normal'],oldn)
    for key,val in [('Base Color',c),('Roughness',rr),('Normal',bump.outputs[0]),('Coat Normal',bump.outputs[0])]:link(bs.inputs[key],val)
    print('B103 逐砖映射完成',flush=True)
    ## LAWN

    # Build 32 heterogeneous, UV-preserving sprigs, scatter the sprigs as light instances.
    def hide(o,expr):
        for attr in ('hide_viewport','hide_render'):
            d=o.driver_add(attr).driver
            for k,tag in [('g','草坪试片'),('q','叶季')]:
                v=d.variables.new();v.name=k;v.type='SINGLE_PROP'
                v.targets[0].id=ctrl;v.targets[0].data_path='["'+tag+'"]'
            d.expression=expr
    lawn=bpy.data.collections.new('B4a ｜ 侧庭春草 · G06b')
    bed.children.link(lawn)
    for ob in old:hide(ob,'g')
    grass=bpy.data.materials.new('B103 · 草叶绒光 / Bermuda')
    grass.use_nodes=True;grass.diffuse_color=tint('65a54a')
    nt=grass.node_tree;nt.nodes.clear()
    uv=node('TexCoord','叶片 UV',-1750,0).outputs['UV']
    paint=tex('原叶明暗',-1540,240,leaf,uv)
    xyz=node('NewGeometry','庭地坐标',-1710,660).outputs['Position']
    p=node('SeparateXYZ','茎尖高度',-1410,665);link(p.inputs[0],xyz)
    h=slope('嫩梢',-1130,710,p.outputs[2],-.006,.066,.04,.52)
    tone=slope('叶脉与蜡面',-1130,310,paint,.015,.265,.0,.53)
    detail=op('草心至叶尖',-855,620,'ADD',h,tone)
    noise=node('TexNoise','连片长势',-1370,1160);link(noise.inputs[0],xyz);noise.inputs['Scale'].default_value=1.43;noise.inputs['Detail'].default_value=2.87
    value=slope('日照斑驳',-1060,1100,noise.outputs[0],.26,.76,-.171,.16)
    t=op('颜色层次',-653,784,'ADD',detail,value);t.node.use_clamp=True
    summer=mix('夏草',-429,810,t,tint('235836'),tint('a3cf56'))
    fall=mix('秋草',-429,535,t,tint('5b6829'),tint('dbbd69'))
    frost=mix('休眠期',-429,260,t,tint('5b5541'),tint('c8b992'))
    spring=mix('春芽',-429,-26,t,tint('2f704d'),tint('b0df74'))
    green=summer
    for j,(name,season) in enumerate(zip(['秋','冬','春'],[fall,frost,spring]),1):
        k=driven(name+'季开关',-300+220*j,1020,'1 if q==%d else 0'%j,('q',ctrl,'叶季'))
        green=mix(name+'季',-300+220*j,760,k,green,season)
    damp=driven('湿度',265,197,'.24*w',('w',sky,'湿度'))
    wet=mix('雨水浸润',580,742,damp,green,(.04,.097,.089,1),'MULTIPLY')
    snow=driven('随积雪覆盖',493,1020,'min(e*1.45,1) if frame>=300 else 0',('e',ctrl,'积雪'))
    color=mix('覆雪',828,741,snow,wet,tint('e6eff7'))
    blade=node('BsdfPrincipled','蜡质表面',1130,763);link(blade.inputs[0],color)
    param(blade.inputs['Roughness'],'.69-.32*w',('w',sky,'湿度'))
    param(blade.inputs['Coat Weight'],'.021+.185*w',('w',sky,'湿度'))
    blade.inputs['Coat Roughness'].default_value=.184
    thin=node('BsdfTranslucent','背光透叶',1122,1034);link(thin.inputs[0],color)
    lit=node('MixShader','叶肉透光',1442,822);link(lit.inputs[0],.261);link(lit.inputs[1],blade.outputs[0]);link(lit.inputs[2],thin.outputs[0])
    link(node('OutputMaterial','草坪',1795,710).inputs[0],lit.outputs[0])
    lib=bpy.data.collections.new('B103 · 狗牙根 | 32 组分蘖')
    q=random.Random(410338);U=q.uniform
    used=set(); shoots=12
    def make(title,pts,polys,where):
        mesh=bpy.data.meshes.new(title);mesh.from_pydata(pts,[],polys);mesh.update()
        obj=bpy.data.objects.new(title,mesh);where.objects.link(obj)
        return obj,mesh
    for j in range(32):
        verts=[];faces=[];uvs=[]
        for i in range(shoots):
            k=q.choice([*range(3,9),*range(3,9),*range(15,21),*range(15,21),13,14,2,0,1])
            if not i and j<4:k=9+j
            elif j>=26:k=q.choice([*range(15,21),2,0,1])
            used.add(k)
            tag,vs,ps,texs=species[k]
            n=len(verts);a=U(0,2*pi);r=.063*math.sqrt(q.random());b=U(0,2*pi)
            dx=r*cos(a);dy=r*sin(a);size=U(.84,1.39);zz=U(.64,1.13)
            for x,y,z in vs:verts.append((dx+size*(x*cos(b)-y*sin(b)),dy+size*(x*sin(b)+y*cos(b)),zz*z))
            faces.extend(tuple(n+h for h in f) for f in ps);uvs.extend(texs)
        ob,m=make('B103 · %02d | Bermuda'%j,verts,faces,lib)
        m.uv_layers.new(name='PH').data.foreach_set('uv',np.asarray(uvs,np.float32).ravel());m.materials.append(grass)
        m.update()
    assert len(used)==len(species)==21
    # Ring 2 is the actual contact profile of the fluted tree stump.
    bark=np.array([stump.data.vertices[j].co[:] for j in range(560,840)])
    radii=np.hypot(bark[:,0],bark[:,1])
    def margin(x,y):
        d=math.hypot(x-45.11,y-8.45);u=(atan2(y-8.45,x-45.11)%(2*pi))*280/(2*pi)
        i=int(u);root=d-(radii[i%280]+(u-i)*(radii[(i+1)%280]-radii[i%280]))
        space=min(y-2.356,51.475-x,math.hypot(x-57,y-2)-8.731,math.hypot(x-47.66,y-3.99)-.177,math.hypot(x-36,y-3.34)-.18,math.hypot(x-42,y-13.43)-.24)
        return d,root,space
    pts=[];kinds=[];sizes=[];yaw=[]
    for i in range(33600):
        if i<25800:x=U(35.8,51.475);y=U(2.356,18.78)
        else:
            a=U(0,2*pi);r=math.sqrt(U(.73,16.71))
            x=45.11+r*cos(a);y=8.45+r*sin(a)
        d,root,space=margin(x,y)
        if root<-.009 or space<.056:continue
        grow=.783+.118*sin(x*2.54+sin(y*6.38))+.104*cos(y*3.51+x*1.4)+.076*sin(y*10+x*8.3)
        if q.random()>grow*1.1:continue
        fade=min(1.,max(.0,root/.128),space/.301)
        if min(x-35.8,18.78-y)+.27*sin(3.4*x+3.84*y)<q.random()*.74:continue
        tall=grow*U(.69,1.65)*(.72+.28*fade)
        size=min(U(1.05,1.57),space*9.7,.92+root*6.7)
        pts.append((x,y,-.0027))
        sizes.extend([size,size*U(.82,1.18),tall])
        yaw.extend([0.,0.,U(-pi,pi)])
        kinds.append(q.randrange(26,32) if space<.135 else q.randrange(26))
    emit,cloud=make('B103 · 林下草叶与草穗',pts,[],lawn)
    for name,typ,vals in [('种型','INT',kinds),('生长','FLOAT_VECTOR',sizes),('朝向','FLOAT_VECTOR',yaw)]:
        a=cloud.attributes.new(name,typ,'POINT')
        a.data.foreach_set('value' if typ=='INT' else 'vector',np.asarray(vals,np.int32 if typ=='INT' else np.float32))
    emit['草株数']=len(pts)*shoots;emit['实例数']=len(pts);emit['素材溯源']='Poly Haven · Grass Bermuda 01 / 21 组原网格重组成 32 组分蘖。G06b 草种和养护状态推定。'
    hide(emit,'not g')
    tree=bpy.data.node_groups.new('B103 · 沿树根和路缘种植','GeometryNodeTree')
    for k in ['INPUT','OUTPUT']:tree.interface.new_socket(name='Geometry',in_out=k,socket_type='NodeSocketGeometry')
    def gn(tp,x,y):
        n=tree.nodes.new(tp);n.location=(x,y);return n
    group=gn('NodeGroupInput',-600,315)
    col=gn('GeometryNodeCollectionInfo',-600,100);col.inputs['Collection'].default_value=lib
    for k in ['Separate Children','Reset Children']:col.inputs[k].default_value=True
    inst=gn('GeometryNodeInstanceOnPoints',0,310);inst.inputs['Pick Instance'].default_value=True
    tree.links.new(group.outputs[0],inst.inputs['Points']);tree.links.new(col.outputs[0],inst.inputs['Instance'])
    for i,(name,target) in enumerate(zip(['种型','朝向','生长'],['Instance Index','Rotation','Scale'])):
        att=gn('GeometryNodeInputNamedAttribute',-308,82-188*i)
        att.data_type='INT' if not i else 'FLOAT_VECTOR';att.inputs['Name'].default_value=name
        tree.links.new(att.outputs['Attribute'],inst.inputs[target])
    tree.links.new(inst.outputs[0],gn('NodeGroupOutput',323,306).inputs[0])
    emit.modifiers.new('侧庭 · 狗牙根','NODES').node_group=tree
    print('B103 grass',len(pts),flush=True)
    ctrl.update_tag();s.frame_set(s.frame_current);bpy.context.view_layer.update()

    def camera(frame,name,eye,target,focal):
        cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        s.camera.users_collection[0].objects.link(cam)
        cam.location=eye
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=focal;cam.data.clip_start=.028;cam.data.clip_end=1600.
        s.timeline_markers.new(name,frame=frame).camera=cam
        return cam
    camera(984,'39 · 花与草穗',(43.89,10.61,.434),(44.89,9.68,.092),59.)
    camera(985,'40 · 弧径与庭灯',(45.48,7.15,.48),(48.13,3.91,.253),46.)
    panel=bpy.data.texts.new('01_Garden_Control.py')
    panel.write(PANEL_4103)
    s.name='特雷森学院 ｜ 4.10.3 · 黄陶砖与庭草'
    s['版本']='V4.10.3 · B 厅，984 花与草穗，985 弧径，995 窗拱，997 砖面'
    s['4103']='B103 / G06b G06c · '+str(len(pts))+' 组草簇，982 块砖'
    bpy.data.texts.new('05_庭草与砖面记录').write(NOTES_4103)
    for key in ['00_GUIDE','02_补图与推定']:
        if key in bpy.data.texts:
            text=bpy.data.texts[key];value=text.as_string()
            text.clear();text.write(NOTES_4103+'\n\n————————　历史记录　————————\n'+value)
    if not bpy.app.background:
        exec(compile(PANEL_4103,'01_Garden_Control.py','exec'),{'__name__':'__main__'})
    ctrl.update_tag();s.frame_set(s.frame_current);bpy.context.view_layer.update()
    print('4.10.3 试片装入完成。如需保存，使用「另存为」。')


PANEL_4103='# 特雷森学院 4.10.3 侧庭  /  Blender 4.5 LTS 的会话内面板\n# 打开工程后，在脚本工作区运行一次，不安装插件。\nimport bpy\nCTRL44=\'环境 · 天气、时间与季节\'\nCAM44=[(975,\'侧庭\'),(981,\'树桩\'),(987,\'弧厅\'),(993,\'穿廊\'),(995,\'窗拱\'),(997,\'灰缝\'),(999,\'墙脚\'),(921,"执壶"),(931,"群像"),(941,"门楣"),(951,"铜钟"),(961,"连拱"),(971,"高窗"),(901,"雨巷"),(911,"雪灯"),(881,"池面"),(891,"环瀑"),(261,\'钟塔\'),(271,\'西望\'),(281,\'东望\'),(291,\'泉畔\'),(1,\'前庭\'),(11,\'林荫道\'),(21,\'正门\'),(31,\'拱廊\'),(41,\'喷泉\'),(51,\'门廊\'),(61,\'砖墙\'),(71,\'灰缝\'),(81,\'长凳\'),(91,\'石板\'),(201,\'树皮\'),(211,\'绿篱\'),(221,\'根颈\'),(231,\'花草\'),(241,\'仰望\'),(251,\'树影\')]\nHOURS44=[(375,\'晨光\'),(540,\'上午\'),(720,\'正午\'),(1050,\'金色\'),(1155,\'暮蓝\'),(1290,\'夜色\')]\nWEATHER44=[\n    (\'晴天\',.19,0.,0.,0.,0.),(\'阴天\',.97,0.,0.,0.,0.),(\'小雨\',.83,.63,.31,0.,0.),\n    (\'阵雨\',.93,.97,.97,0.,0.),(\'雨后\',.68,1.,0.,0.,0.),(\'初晴\',.31,.85,0.,0.,0.),\n    (\'初雪\',.76,.21,0.,.49,.22),(\'大雪\',.84,.06,0.,1.,.94),(\'雪霁\',.23,.11,0.,0.,.96)]\ndef marks44(s):return {m.frame:m for m in s.timeline_markers if m.camera}\ndef clock44(s):\n    t=s.objects[\'43.1 ｜ 实际时刻与天空\']\n    return t[\'小时\'],t[\'实际云量\'],t[\'湿度\']\n\nclass TOUR49_OT_change(bpy.types.Operator):\n    bl_idname=\'tour49.change\'\n    bl_label=\'切换取景及光照\'\n    bl_options={\'UNDO\'}\n    mode:bpy.props.StringProperty()\n    value:bpy.props.IntProperty()\n    def execute(self,context):\n        s=context.scene\n        o=s.objects.get(CTRL44)\n        mm=marks44(s)\n        if not o or 300 not in mm:return {\'CANCELLED\'}\n        f=s.frame_current\n        act=self.mode;v=self.value\n        h,c,w=clock44(s)\n        touring=1001<=f<=1576\n        if act==\'format\':\n            if not bpy.data.filepath:\n                self.report({\'WARNING\'},\'请先保存工程\')\n                return {\'CANCELLED\'}\n            import datetime,os\n            dest=bpy.path.abspath(\'//renders/\'+datetime.datetime.now().strftime(\'Tour49_%Y%m%d_%H%M%S_%f\'))\n            os.makedirs(dest,exist_ok=True)\n            if s.use_preview_range:a,b=s.frame_preview_start,s.frame_preview_end\n            else:a,b=1001,1576\n            s.frame_start=a;s.frame_end=b;s.frame_step=1\n            s.render.filepath=os.path.join(dest,\'Tracen_\')\n            s.render.resolution_x=1920;s.render.resolution_y=1080\n            s.render.resolution_percentage=50 if v==0 else 100\n            s.render.use_file_extension=True;s.render.fps=24;s.render.fps_base=1.\n            s.cycles.samples=12 if v==0 else 192;s.cycles.use_denoising=True\n            if v==0:\n                s.render.image_settings.file_format=\'FFMPEG\'\n                e=s.render.ffmpeg;e.format=\'MPEG4\';e.codec=\'H264\';e.constant_rate_factor=\'HIGH\';e.ffmpeg_preset=\'GOOD\'\n            else:\n                s.render.image_settings.file_format=\'PNG\'\n                s.render.image_settings.color_mode=\'RGB\';s.render.image_settings.color_depth=\'16\'\n            self.report({\'INFO\'},\'已设置帧 %d–%d。按 Ctrl + F12 渲染。\'%(a,b))\n            return {\'FINISHED\'}\n\n        if act==\'tour\':\n            if v==0:\n                a=1001;b=1576\n            else:\n                a=1001+(v-1)*96;b=a+95\n            s.use_preview_range=True;s.frame_preview_start=a;s.frame_preview_end=b\n            s.frame_set(a);context.view_layer.update()\n            if context.screen:\n                for area in context.screen.areas:\n                    if area.type==\'VIEW_3D\':\n                        a=area.spaces.active;a.camera=s.camera;a.region_3d.view_perspective=\'CAMERA\'\n            return {\'FINISHED\'}\n        if act==\'range\':\n            if s.use_preview_range:a,b=s.frame_preview_start,s.frame_preview_end\n            elif touring:a,b=1001,1576\n            else:a=b=s.frame_current\n            s.frame_start=a;s.frame_end=b\n            self.report({\'INFO\'},\'输出帧范围 %d – %d\'%(a,b))\n            return {\'FINISHED\'}\n        if act==\'roof\':\n            for g in bpy.data.collections:\n                if g.name.startswith((\'A ｜ 常规版\',\'B ｜ 雪景版\')):\n                    off=int(g.name.startswith(\'B\'))!=v\n                    g.hide_render=off;g.hide_viewport=off\n            context.view_layer.update()\n            return {\'FINISHED\'}\n        keep=touring and act in (\'season\',\'weather\',\'clock\')\n        if not keep and (act in (\'stop\',\'clock\',\'reset\') or f<300 or f>=881 or act in (\'start\',\'motion\')):\n            if f<300:\n                o[\'云量\']=c;o[\'雨后湿度\']=w\n                o[\'雨量\']=0.;o[\'飘雪\']=0.;o[\'积雪\']=0.\n            if f<300 or f>=881:\n                if not touring:mm[300].camera=s.camera\n                else:mm[300].camera=mm[[961,41,931,921,941,951][(f-1001)//96]].camera\n            o[\'时刻\']=min(24.,max(0.,h))\n            s.use_preview_range=False\n            f=300\n        if act==\'reset\':\n            o[\'时刻\']=19.68;o[\'云量\']=.79;o[\'雨后湿度\']=.97;o[\'灯光倍率\']=1.\n            o[\'雨量\']=.6;o[\'飘雪\']=0.;o[\'积雪\']=0.;o[\'水波\']=.68\n            o[\'植被湿度\']=0.;o[\'叶季\']=0;mm[300].camera=mm[291].camera\n        elif act==\'camera\' and v in mm:mm[300].camera=mm[v].camera\n        elif act==\'season\':o[\'叶季\']=v\n        elif act==\'clock\':o[\'时刻\']=v/60.\n        elif act==\'weather\':\n            _,o[\'云量\'],o[\'雨后湿度\'],o[\'雨量\'],o[\'飘雪\'],o[\'积雪\']=WEATHER44[v]\n            o[\'植被湿度\']=0.\n            if v>=6:o[\'叶季\']=2\n        elif act==\'start\':\n            s.use_preview_range=True;s.frame_preview_start=301;s.frame_preview_end=588\n            f=301+(round(h*12)%288)\n        elif act==\'motion\':\n            o[\'时刻\']=min(24.,max(0.,h))\n            s.use_preview_range=True;s.frame_preview_start=590;s.frame_preview_end=877\n            f=590+(f-590)%288\n        elif act!=\'stop\':return {\'CANCELLED\'}\n        o.update_tag()\n        if f>=300 and not keep:s.camera=mm[300].camera\n        s.frame_set(f);context.view_layer.update()\n        if context.screen:\n            for area in context.screen.areas:\n                if area.type==\'VIEW_3D\':\n                    if act in (\'camera\',\'reset\',\'stop\',\'start\',\'motion\'):\n                        a=area.spaces.active;a.camera=s.camera\n                        a.region_3d.view_perspective=\'CAMERA\'\n                    area.tag_redraw()\n        return {\'FINISHED\'}\n\nclass TOUR49_PT_panel(bpy.types.Panel):\n    bl_idname=\'TOUR49_PT_panel\'\n    bl_label=\'特雷森学院    /    4.10.3 侧庭\'\n    bl_space_type=\'VIEW_3D\'\n    bl_region_type=\'UI\'\n    bl_category=\'学院\'\n    @classmethod\n    def poll(cls,context):return context.scene.objects.get(CTRL44) is not None\n    def draw(self,context):\n        layout=self.layout;s=context.scene;o=s.objects[CTRL44];f=s.frame_current\n        h,c,w=clock44(s)\n        mins=round(h*60);mm=marks44(s)\n        def buttons(box,choices,mode,active,columns):\n            flow=box.grid_flow(row_major=True,columns=columns,even_columns=True,even_rows=True,align=True)\n            for v,t in choices:\n                op=flow.operator(\'tour49.change\',text=t,depress=v==active)\n                op.mode=mode;op.value=v\n        if 975 in mm:\n            box=layout.box();box.label(text=\'侧庭 · G06 待核\',icon=\'BOOKMARKS\')\n            buttons(box,CAM44[:4],\'camera\',next((v for v,n in CAM44[:4] if mm[v].camera==s.camera),-1),4)\n            if 995 in mm and \'侧厅旧墙\' in o:\n                buttons(box,CAM44[4:7],\'camera\',next((v for v,n in CAM44[4:7] if mm[v].camera==s.camera),-1),3)\n                box.prop(o,\'["侧厅旧墙"]\',text=\'对照 · 显示 4.10 旧墙\',toggle=True)\n            if \'侧厅雨窗\' in o:\n                if 1000 in mm:\n                    buttons(box,[(1000,\'窗珠近摄\')],\'camera\',1000 if mm[1000].camera==s.camera else -1,1)\n                box.prop(o,\'["侧厅雨窗"]\',text=\'玻璃   原版 0   试片 1\',slider=True)\n            if \'草坪试片\' in o:\n                buttons(box,[(984,\'花与草穗\'),(985,\'路缘庭灯\')],\'camera\',next((v for v in (984,985) if v in mm and mm[v].camera==s.camera),-1),2)\n                box.prop(o,\'["草坪试片"]\',text=\'狗牙根草坪\',toggle=True)\n                row=box.row()\n                row.enabled=not bool(o[\'侧厅旧墙\'])\n                row.prop(o,\'["砖面细节"]\',text=\'砖面细节\',slider=True)\n            box.label(text=\'脚本工作区 → 02_补图与推定\')\n        if 1001 in mm:\n            box=layout.box()\n            box.operator(\'tour49.change\',text=\'漫游全片 · 24 秒\',icon=\'CAMERA_DATA\').mode=\'tour\'\n            buttons(box,enumerate([\'入廊\',\'前庭\',\'绕泉\',\'执壶\',\'门楣\',\'钟室\'],1),\'tour\',(f-1001)//96+1 if 1001<=f<=1576 else -1,3)\n            for k in [\'景深\',\'调色\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n            box.label(text=\'拍摄时可直接切换时刻和天气\')\n            box.label(text=\'设置输出 · 再按 Ctrl + F12\')\n            buttons(box,[(0,\'540p MP4\'),(1,\'1080p PNG\')],\'format\',-1,2)\n        if 951 in mm:\n            box=layout.box();box.label(text=\'建筑版本 · 屋顶\')\n            roof=next(g for g in bpy.data.collections if g.name.startswith(\'A ｜ 常规版\'))\n            buttons(box,[(0,\'直坡\'),(1,\'弧坡\')],\'roof\',int(roof.hide_render),2)\n        box=layout.box()\n        tag=\'自由调光\' if f==300 else (\'昼夜循环\' if 301<=f<590 else (\'气象循环\' if 590<=f<881 else \'取景预设\'))\n        if 1001<=f<=1576:tag=\'漫游 · %d / 6\'%((f-1001)//96+1)\n        box.label(text=\'%02d:%02d   ·   %s\'%(mins//60,mins%60,tag),icon=\'TIME\')\n        if f!=300:box.operator(\'tour49.change\',text=\'保留光照，转到自由调光\').mode=\'stop\'\n        if f==300 or f>=590:box.prop(o,\'["时刻"]\',text=\'太阳时\',slider=True)\n        buttons(box,HOURS44,\'clock\',mins,3)\n        box.operator(\'tour49.change\',text=\'启用 24 小时循环\',icon=\'PREVIEW_RANGE\').mode=\'start\'\n        box.operator(\'tour49.change\',text=\'固定时刻，循环天气\',icon=\'TIME\').mode=\'motion\'\n        if s.use_preview_range:box.label(text=\'按空格播放或暂停，拖动时间轴选时\')\n        box=layout.box();box.label(text=\'天气与庭灯\')\n        buttons(box,enumerate(row[0] for row in WEATHER44),\'weather\',-1,3)\n        if f>=300:\n            for k in [\'云量\',\'雨量\',\'雨后湿度\',\'飘雪\',\'积雪\',\'水波\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n        else:box.label(text=\'云量 %.0f%%    湿度 %.0f%%\'%(c*100,w*100))\n        if o[\'雨量\']>o[\'雨后湿度\'] and f>=300:box.label(text=\'雨量提高地面湿度至 %.0f%%\'%(100*w))\n        box.prop(o,\'["灯光倍率"]\',text=\'夜灯倍率\',slider=True)\n        box=layout.box();box.label(text=\'植被\')\n        buttons(box,enumerate([\'夏叶\',\'秋色\',\'冬枝\',\'春花\']),\'season\',o[\'叶季\'],4)\n        box.prop(o,\'["植被湿度"]\',text=\'附加湿度\',slider=True)\n        box=layout.box();box.label(text=\'取景\')\n        pos=next((v for v,name in CAM44 if v in mm and mm[v].camera==s.camera),-1)\n        buttons(box,[(a,b) for a,b in CAM44[7:] if a in mm],\'camera\',pos,4)\n        layout.operator(\'tour49.change\',text=\'恢复泉畔夜雨\',icon=\'LOOP_BACK\').mode=\'reset\'\n        layout.label(text=\'F12 渲染当前画面\')\ndef register():\n    for cl in [TOUR49_OT_change,TOUR49_PT_panel]:\n        prev=getattr(bpy.types,cl.__name__,None)\n        if prev is not None:bpy.utils.unregister_class(prev)\n        bpy.utils.register_class(cl)\ndef unregister():\n    for cl in [TOUR49_PT_panel,TOUR49_OT_change]:\n        if getattr(bpy.types,cl.__name__,None):bpy.utils.unregister_class(cl)\nif __name__==\'__main__\':register()\n'
NOTES_4103='特雷森学院\u3000V4.10.3\u3000/\u3000B 厅黄砖与草坪\n在「脚本」的文本下拉列表选 01_Garden_Control.py，按 Alt + P。三维视图按 N 打开「学院」。选好机位和天气后用 F12 渲染。原有天气和玻璃控制仍可使用。旧墙开关关闭时才显示逐砖细节。\n981 树桩\u3000984 花与草穗\u3000985 弧径与庭灯\u3000995 窗拱\u3000997 砖面\u30001000 窗珠\n「砖面细节」从 0 到 1 混合原有陶土与 016 纹理。「狗牙根草坪」关闭时显示原 84 块草地。两个控件独立。\n\nG06b\u3000参考手游 TD516B9214B95 和动画 TA1B8708282C8。树桩位置、树根轮廓与洞深沿用原试片。草种、草高、花期和积雪颜色按美术效果试定。草坪使用 Poly Haven 的 Grass Bermuda 01，按 4K 透明遮罩切出叶片轮廓，保留原网格的弯曲与叶片 UV，使用原始 4K 漫反射贴图调色。近地花草沿用原有白花与酢浆草。\n补图\u3000低机位斜拍树桩背面的根脚、花丛与路缘，尽量带到一扇弧窗。\nG06c\u3000侧厅的真实砖型、凹凸、灰缝与风化程度未定。墙面采用 ambientCG Bricks016 的 18 块砖面内部，分别编码明度、高度与粗糙度。保留原有灰缝、窗框与麦黄色。贴图做局部起伏，未改动墙体轮廓。全部沿用相对单位，未套用漫画尺寸。\n补图\u3000同一扇窗正面与斜侧近照，包含窗券、墙脚和一段完整灰缝。能拍到雨后同角度更好。\n素材\u3000https://ambientcg.com/view?id=Bricks016\nhttps://polyhaven.com/a/grass_bermuda_01\nhttps://livepbr.com/textures/rain-streaked-clear-window-glass/\n以上三项按 CC0 1.0 处理。该许可仅指所列素材。\n'
if __name__=='__main__':
    from pathlib import Path
    import bpy
    _path=Path(__file__).resolve() if bpy.app.background else Path(bpy.path.abspath(bpy.context.space_data.text.filepath)).resolve()
    _root=_path.parent/'Data'
    if not all((_root/f).is_file() for f in ('leaves.json','Kiln016.png','grass_bermuda_01_diff_4k.jpg','Rain-4102.py')):
        raise RuntimeError('请解压整个文件夹，保留 Data 目录，并在文本编辑器中直接打开 Upgrade-4103.py。')
    apply_4103(bpy.context.scene,_root)
