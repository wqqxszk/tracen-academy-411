# 特雷森学院 4.11 · 全校光影与材质 ｜ Blender 4.5 LTS 本地生成器
# 在脚本工作区的文本编辑器打开此脚本并按 Alt+P。选择输出目录。
# 生成过程在独立的 Blender 后台进程中运行。当前窗口不会重置或自动保存。
import bpy

if not bpy.app.background:
    import hashlib
    import os
    import subprocess
    import tempfile
    from pathlib import Path

    if bpy.app.version[:2] < (4, 5):
        raise RuntimeError("请先使用 Blender 4.5 LTS 打开脚本。")

    def tracen_check(text):
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = "\n".join(line.rstrip() for line in text.splitlines()).strip()
        source = text.partition("# TRACEN_BUILD_START\n")[2]
        if hashlib.sha256(source.encode("utf-8")).hexdigest() != "7de6641a30627e473494bcdde240e12a7236efee2fdda910f6c4f8ba5f7f76a3":
            raise ValueError("生成代码不完整或已改动。请重新解压并用文本编辑器打开原脚本。")
        return text + "\n"

    def tracen_launch(binary, script, parent, root):
        folder = Path(tempfile.mkdtemp(prefix="Tracen-Campus-411-", dir=parent))
        script_path = folder / "Build-411.py"
        script_path.write_text(script, encoding="utf-8")
        env = dict(os.environ, TRACEN_PACKAGE=str(root), TRACEN_OUT=str(folder), PYTHONIOENCODING="utf-8")
        env.pop("DETAIL_WEB", None)
        env.pop("DETAIL_FAST", None)
        args = [binary, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(script_path)]
        with (folder / "build.log").open("wb") as log:
            proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=folder)
        return proc, folder

    class TRACEN_OT_campus_export(bpy.types.Operator):
        bl_idname = "tracen.campus_export"
        bl_label = "选择生成位置"
        directory: bpy.props.StringProperty(subtype="DIR_PATH")
        filter_folder: bpy.props.BoolProperty(default=True, options={"HIDDEN"})

        def invoke(self, context, event):
            self.root=Path(bpy.path.abspath(context.space_data.text.filepath)).resolve().parent
            if not (self.root/'Upgrade-4103.py').is_file() or not (self.root/'Data').is_dir():
                self.report({"ERROR"}, "请完整解压后在文本编辑器打开 Build-411.py，保留同目录下的升级文件与 Data。")
                return {"CANCELLED"}
            self.script = tracen_check(context.space_data.text.as_string())
            context.window_manager.fileselect_add(self)
            return {"RUNNING_MODAL"}

        def execute(self, context):
            parent = Path(bpy.path.abspath(self.directory)).resolve()
            if not self.directory or not parent.is_dir():
                self.report({"ERROR"}, "请选择可写入的文件夹。")
                return {"CANCELLED"}
            try:
                proc, folder = tracen_launch(bpy.app.binary_path, self.script, parent, self.root)
            except OSError as err:
                self.report({"ERROR"}, str(err))
                return {"CANCELLED"}
            self.report({"INFO"}, "正在本地生成模型。完成后请打开 " + str(folder))

            def finished():
                if proc.poll() is None:
                    return 1.0
                ok = proc.returncode == 0 and (folder / "Tracen-Campus-411.blend").is_file()
                def draw(menu, context):
                    menu.layout.label(text="请打开 Tracen-Campus-411.blend" if ok else "请检查同目录下的 build.log")
                    menu.layout.label(text=str(folder))
                if os.name == "nt":
                    try:
                        os.startfile(str(folder))
                    except OSError:
                        pass
                bpy.context.window_manager.popup_menu(draw, title="特雷森学院 · 生成完成" if ok else "生成未完成", icon="INFO" if ok else "ERROR")
                return None

            bpy.app.timers.register(finished, first_interval=1.0)
            return {"FINISHED"}

    previous = getattr(bpy.types, "TRACEN_OT_campus_export", None)
    if previous:
        bpy.utils.unregister_class(previous)
    bpy.utils.register_class(TRACEN_OT_campus_export)
    bpy.ops.tracen.campus_export("INVOKE_DEFAULT")
else:
    # TRACEN_BUILD_START
    """Tracen Academy | Architecture study. Blender 4.5 LTS. Tour study 4.9. Entrance to main steps.
    Only run in a new background process. Relative units. Keep the Data folder next to Upgrade-4103.py.
    Run: blender --background --factory-startup --python Build-411.py
    """
    import bpy, math, os, sys, json, random, time, itertools
    from pathlib import Path
    from mathutils import Vector, Matrix, Quaternion
    from math import pi,sin,cos,atan2,asin,atan,hypot,sqrt,radians
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('请从全新的 Blender 后台进程运行，以保护已有场景。')
    out=Path(os.environ.get('TRACEN_OUT',str(Path(__file__).resolve().parent/'release')))
    out.mkdir(parents=True,exist_ok=True)
    if (out/'Tracen-Campus-411.blend').exists():
        raise FileExistsError('目标已存在，请换一个空目录重新生成。')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    S.name='特雷森学院 ｜ 4.2 · 四季林荫道'
    S.unit_settings.system='NONE'
    S['比例']='本文件仅供主轴景观测试。图示西左东右，地理朝向未证实，按 TC4AA71BCFA95 暂设。相对单位，主楼横向主体跨度100。喷泉原点，+Y向主楼后方。没有使用漫画面积。'
    S['版本']='植物验证 4.2 / 主轴范围，直坡为默认，雪景弧顶独立。详见 00_GROVE'
    start=time.time()
    def log(*m): print('%.2f'%(time.time()-start),*m,flush=True)
    rng=random.Random(1519)
    V=Vector
    tau=2*pi
    mats={}
    def srgb(s):
        return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
    def mat(k,name,col,rough=.68,metal=0,emit=0,pattern=None):
        m=bpy.data.materials.new(k+' · '+name);mats[k]=m
        m.diffuse_color=srgb(col);m.use_nodes=True
        n=m.node_tree.nodes;link=m.node_tree.links.new
        p=n.get('Principled BSDF')
        def val(a,v):p.inputs[a].default_value=v
        val('Base Color',srgb(col));val('Roughness',rough);val('Metallic',metal)
        if emit:val('Emission Color',srgb(col));val('Emission Strength',emit)
        def node(kind,x,y):
            t=n.new('ShaderNode'+kind);t.location=(x,y);return t
        if pattern:
            pos=node('NewGeometry',-1250,280).outputs['Position']
            if pattern[0] in ('wall','pave'):
                t=node('TexBrick',-555,380)
                if pattern[0]=='wall':
                    split=node('SeparateXYZ',-1060,360);link(pos,split.inputs[0])
                    a=node('Math',-900,460);a.operation='ADD'
                    link(split.outputs[0],a.inputs[0]);link(split.outputs[1],a.inputs[1])
                    mix=node('CombineXYZ',-730,360);link(a.outputs[0],mix.inputs[0]);link(split.outputs[2],mix.inputs[1])
                    pos=mix.outputs[0]
                t.offset=.5;t.offset_frequency=2
                for i,v in [('Color1',srgb(col)),('Color2',srgb(pattern[1])),('Mortar',srgb(pattern[2])),('Scale',1.),('Mortar Size',pattern[5]),('Mortar Smooth',.6),('Brick Width',pattern[3]),('Row Height',pattern[4])]: t.inputs[i].default_value=v
                link(pos,t.inputs[0]);link(t.outputs[0],p.inputs['Base Color'])
                b=node('Bump',-250,-80);b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=.014;b.invert=True;link(t.outputs[1],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
            else:
                noise=node('TexNoise',-870,265);noise.inputs['Scale'].default_value=pattern[2];noise.inputs['Detail'].default_value=4
                link(pos,noise.inputs[0]);cr=node('ValToRGB',-540,300)
                cr.color_ramp.elements[0].position=.25;cr.color_ramp.elements[0].color=srgb(col)
                cr.color_ramp.elements[1].position=.77;cr.color_ramp.elements[1].color=srgb(pattern[1])
                link(noise.outputs[0],cr.inputs[0]);link(cr.outputs[0],p.inputs['Base Color'])
                if k in ('water','aquablue') or k.startswith('l'):
                    b=node('Bump',-205,50);b.inputs['Strength'].default_value=.26;b.inputs['Distance'].default_value=.055
                    link(noise.outputs[0],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
        return k
    mat('brick','杏橙烧砖','d19260',pattern=('wall','ebba88','c18b61',.42,.18,.007))
    mat('br2','赤砂砖','a85543',pattern=('wall','bd7058','e3b696',.4,.155,.009))
    mat('pil','象牙石','fff4dd');mat('wh','粉白窗框','fffcf1',.43);mat('sill','石灰岩','d4cdb9')
    mat('rim','檐口阴线','83909d');mat('ash','勒脚','a2a39a');mat('panel','浅杏嵌板','f5d294')
    mat('tile','宝蓝锌瓦','327db2',.42,.23);mat('blue','珐琅钴蓝','28649f',.45,.18);mat('light','天青瓦边','69b2de',.36,.25)
    mat('deck','屋面压纹','928b83',pattern=('pave','b7aaa0','756f68',1.9,.85,.018))
    mat('dark','窗洞暗面','1f3548');mat('glass','天空映色','478aba',.17,.29,.095);mat('gl2','蓝灰映色','315b85',.2,.4,.07);mat('at','亮窗反光','79bddc',.2,.22,.12)
    mat('wood','栗木','805037');mat('wal','深胡桃木','543834');mat('honey','长椅柚木','cf8b4b')
    mat('metal','铁艺','213b49',.32,.65);mat('bronze','旧铜','996139',.31,.72);mat('gold','描金','edbd61',.29,.76)
    mat('slate','石板','817269');mat('sand','拱廊方石','ad8769');mat('lightstone','柱冠','d5b18c')
    mat('teal','体育馆屋顶','39797b',.43,.23);mat('rose','宿舍莓红','a93c54');mat('dorm','浅咖粉墙','c99c86');mat('line','铁褐线脚','684f4b')
    mat('pave','广场铺装','dbd5bd',pattern=('pave','f4ead3','aca795',.72,.4,.009))
    mat('con','道路石','babcb2',pattern=('pave','d5d2c4','999d99',1.2,.65,.012))
    mat('road','沥青','777e80',pattern=('noise','444c55',1.4));mat('cork','训练胶面','944855')
    mat('field','草坪','479638',pattern=('noise','94d453',.63));mat('mead','围场','659642',pattern=('noise','8dc45a',.11))
    mat('dirt','红土','a85b29',pattern=('noise','e5a35b',1.25));mat('sandy','砂道','dec498',pattern=('noise','fae4ba',1.25))
    mat('turf','内草道','68af48');mat('sport','网球场','399b85');mat('stands','看台座板','749bc0')
    mat('pool','釉面砖','6dbac6',pattern=('pave','d0f8f1','609799',.18,.18,.004))
    mat('water','涟漪','2c95c1',.14,.22,.11,('noise','7cdaea',4.6));mat('spray','水花','9ae3fc',.17,.3,.48)
    mat('aged','青铜氧化','51786e',.38,.6,pattern=('noise','46605c',3.3));mat('lamp','磨砂灯罩','fff1bf',.25,0,1.3)
    for i,c in enumerate(['193e2b','245e39','367e3d','529b42','74b64f','96c750','3c8a58','237964','acc85e','809c4a']):mat('l'+str(i),'叶色',c,pattern=('noise',['427331','4d8537','639e36','87be52','99ce58','badf69'][i],3.8) if i<6 else None)
    mat('bark','树皮','624333');mat('floor','木地板','b67c4c',pattern=('pave','dda96b','80553a',1.4,.23,.006));mat('board','涂漆板','2b5955')
    mat('drape','天鹅绒','8a3249');mat('cream','内墙','eddfc5');mat('chair','椅面','59956b')
    log('materials')
    root=S.collection
    def coll(n,parent=root,ref='',gap=''):
        c=bpy.data.collections.new(n);parent.children.link(c)
        if ref:c['参考']=ref
        if gap:c['待核']=gap
        return c
    core=coll('01 ｜ 教学本馆与双翼',ref='T52E8906C30E6 · T157F33820E7D · T7B240432F255')
    tower=coll('02 ｜ 钟塔   BELFRY',ref='T563EC52BA32D · T7A9E223B0126')
    arcade=coll('03 ｜ 拱廊   GALLERY',ref='T2C20AED317FF · T52E8906C30E6')
    yard=coll('04 ｜ 喷泉前院   COURT',ref='T18D95F38328F · T2C20AED317FF')
    wings=coll('05 ｜ 边缘反光环境 · 两侧厅',ref='T52E8906C30E6')
    gate=coll('06 ｜ 正门与道路',ref='TBB1CA54252EB · T33DC07E3ADC0',gap='G04')
    sports=coll('07 ｜ 训练场与看台',ref='T5C61C34DB2D3 · T592815A98B2C · T1BF9124BECFE',gap='G05')
    res=coll('08 ｜ 宿舍街区',ref='T5515E9860D3D · T944868291958 · TD071DC247D6D',gap='G03')
    ext=coll('09 ｜ 体育文化与其他设施',gap='G06')
    nature=coll('10 ｜ 乔木与绿篱   实例')
    inside=coll('11 ｜ 内景样间   独立归档',gap='G07')
    cams=coll('12 ｜ 镜头与日月')
    notes=coll('13 ｜ 待核标记   不渲染')
    class Mesh:
        def __init__(self):
            self.v=[];self.f=[];self.ids=[];self.keys=[];self.sm=[]
        def verts(self,pts):
            n=len(self.v);self.v.extend(pts);return list(range(n,len(self.v)))
        def face(self,ids,k,smooth=False):
            self.f.append(ids)
            if k not in self.keys:self.keys.append(k)
            self.ids.append(self.keys.index(k));self.sm.append(smooth)
        def bridge(self,a,b,k,sm=False,closed=True):
            for i in range(0 if closed else 1,len(a)):
                self.face([a[i-1],a[i],b[i],b[i-1]],k,sm)
        def loft(self,sets,k,sm=False,cap=True):
            a=None
            for group in sets:
                b=self.verts(group)
                if a is not None:self.bridge(a,b,k,sm)
                elif cap:self.face(b[::-1],k)
                a=b
            if cap:self.face(b,k)
        def box(self,x,y,z,w,d,h,k,ang=0):
            if min(w,d,h)<=.00001:return
            co=cos(ang);si=sin(ang);u=w/2;v=d/2
            base=[(x+a*co-b*si,y+a*si+b*co) for a,b in [(-u,-v),(u,-v),(u,v),(-u,v)]]
            self.loft([[(a,b,c) for a,b in base] for c in [z,z+h]],k)
        def rectroof(self,x,y,z,w,d,h,dw,dd,k):
            self.loft([[(x+a*W/2,y+b*D/2,c) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for W,D,c in [(w,d,z),(w-dw*2,d-dd*2,z+h)]],k)
        def xz(self,p,y,d,k):
            if sum(a*l-b*j for (a,b),(j,l) in zip(p,p[1:]+p[:1]))<0:p=p[::-1]
            self.loft([[(x,yy,z) for x,z in p] for yy in [y+d*.5,y-d*.5]],k)
        def lathe(self,x,y,profile,k,n=24,sm=True,stretch=1):
            self.loft([[(x+max(.0002,r)*cos(i*tau/n),y+max(.0002,r)*stretch*sin(i*tau/n),z) for i in range(n)] for r,z in profile],k,sm)
        def cyl(self,x,y,z,r,h,k,n=24,r2=None):
            self.lathe(x,y,[(r,z),(r if r2 is None else r2,z+h)],k,n,n>10)
        def ball(self,x,y,z,a,b,c,k,n=12,sm=True):
            m=max(4,n//2)
            ag=[-pi*.5+(j+.14)*pi/(m+.28) for j in range(m+1)]
            self.loft([[(x+a*cos(u)*cos(i*tau/n),y+b*cos(u)*sin(i*tau/n),z+c*sin(u)) for i in range(n)] for u in ag],k,sm)
        def rod(self,a,b,r,k,n=8,end=None):
            a=V(a);b=V(b);z=(b-a).normalized()
            if z.length<.5:return
            u=z.orthogonal().normalized();v=z.cross(u)
            self.loft([[tuple(p+(u*cos(i*tau/n)+v*sin(i*tau/n))*rr) for i in range(n)] for p,rr in [(a,r),(b,end if end is not None else r)]],k,n>6)
        def tube(self,pts,r,k,n=8,circ=False):
            p=[V(it) for it in pts]
            groups=[];u=None
            for i,c in enumerate(p):
                z=(p[(i+1)%len(p) if circ else min(i+1,len(p)-1)]-p[i-1 if circ else max(0,i-1)]).normalized()
                if u is None:u=z.orthogonal().normalized()
                v=z.cross(u).normalized();u=v.cross(z).normalized()
                groups.append([tuple(c+(u*cos(tau*j/n)+v*sin(tau*j/n))*r) for j in range(n)])
            if circ:
                a=self.verts(groups[0]);f=a
                for row in groups[1:]:
                    b=self.verts(row);self.bridge(a,b,k,True);a=b
                self.bridge(a,f,k,True)
            else:self.loft(groups,k,True)
        def hoop(self,x,y,z,r,th,k,n=40):
            self.tube([(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)],th,k,8,True)
        def arch(self,x,y,z,r,rise,t,d,k,n=20,partial=(0,pi)):
            a,b=partial
            for j in range(n):
                v=a+(b-a)*j/n;w=a+(b-a)*(j+1)/n
                if j==0:
                    self.loft([[(x+(r+t*e)*cos(u),y+f*d/2,z+(rise+t*e)*sin(u)) for e,f in [(0,-1),(1,-1),(1,1),(0,1)]] for u in [a+(b-a)*i/n for i in range(n+1)]],k)
                    break
        def opening(self,x,y,b,s,rad,rise,d,k,n=20):
            pts=[(x-rad,b),(x+rad,b)]+[(x+rad*cos(i*pi/n),s+rise*sin(i*pi/n)) for i in range(n+1)]
            self.xz(pts,y,d,k)
        def spandrel(self,x,y,z,r,h,top,d,k,n=24):
            for side in [-1,1]:
                pts=[(x+r*side*cos(i*pi/2/n),z+h*sin(i*pi/2/n)) for i in range(n+1)]+[(x,top),(x+r*side,top)]
                self.xz(pts,y,d,k)
        def mesh(self,n):
            m=bpy.data.meshes.new(n)
            m.from_pydata(self.v,[],self.f)
            for key in self.keys:m.materials.append(mats[key])
            m.polygons.foreach_set('material_index',self.ids);m.polygons.foreach_set('use_smooth',self.sm)
            m.update()
            return m
        def put(self,n,c,x=0,y=0,z=0,a=0,scale=1,bev=0):
            return link(self.mesh(n),n,c,x,y,z,a,scale,bev)
    def link(mesh,n,c,x=0,y=0,z=0,a=0,scale=1,bev=0):
        obj=bpy.data.objects.new(n,mesh);c.objects.link(obj);obj.location=(x,y,z);obj.rotation_euler.z=a
        obj.scale=(scale,scale,scale) if isinstance(scale,(float,int)) else scale
        if bev:
            mod=obj.modifiers.new('石材微倒角','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.7;mod.harden_normals=True
        return obj
    def marker(code,pos,n,request):
        o=bpy.data.objects.new(code+' · '+n,None);notes.objects.link(o);o.location=pos;o.empty_display_type='CIRCLE';o.empty_display_size=1.2;o.show_name=True;o.show_in_front=True;o.hide_render=True;o['请补']=request
        return o
    def piers(m,x,y,z,w,d,h):
        m.box(x,y,z,w,d,h,'pil')
        m.box(x,y-d*.5-.012,z+.55,w*.53,.04,h-1.05,'sill')
        for off,ex,hh,k in [(0,.32,.32,'sill'),(.32,.2,.18,'wh'),(h-.42,.16,.15,'sill'),(h-.24,.32,.24,'wh')]:
            m.box(x,y,z+off,w+ex,d+ex*.45,hh,k)

    def window(m,x,y,b,w,h,rad=None,rect=False,k='glass',cols=2,rows=3,detail=1):
        r=w*.5;rh=0 if rect else (rad if rad!=None else min(r,h*.42));sp=b+h-rh
        t=max(.048,min(.13,w*.062))
        if not rect:
            m.opening(x,y-.04,b,sp,r,rh,.08,'dark',16)
            m.opening(x,y-.087,b+.055,sp,r-.045,rh-.04,.03,k,16)
            m.arch(x,y-.142,sp,r-.026,rh-.023,t,.17,'wh',16)
            if detail: m.arch(x,y-.08,sp,r+t*.9,rh+t*.9,.045,.10,'sill',16)
            m.box(x,y-.149,sp-.04,w,.104,.083,'wh')
        else:
            m.box(x,y-.05,b,w,.1,h,'dark');m.box(x,y-.108,b+.04,w-.064,.024,h-.077,k)
            m.box(x,y-.136,b+h-.04,w+.1,.16,t,'wh')
        for d in [-1,1]:m.box(x+d*(r+t*.5-.024),y-.142,b,t,.17,sp-b+.016,'wh')
        for i in range(1,cols):
            q=w*(i/cols-.5)
            m.box(x+q,y-.144,b,t*.66,.097,sp-b+rh*sqrt(1-(q/r)**2),'wh')
        for i in range(1,rows):m.box(x,y-.138,b+(sp-b)*i/rows-.023,w,.074,t*.54,'wh')
        m.box(x,y-.14,b-.1,w+.28,.29,.12,'sill');m.box(x,y-.16,b-.018,w+.23,.33,.066,'wh')
    def cap(m,x,y,w,d,h,pitch=1.08,tile='tile',units=True):
        for dz,width,hh,k in [(-1.01,.1,.16,'sill'),(-.85,.16,.19,'pil'),(-.66,.23,.08,'rim'),(-.58,.31,.14,'wh'),(-.44,.39,.1,'rim'),(-.34,.48,.34,'wh')]:
            m.box(x,y,h+dz,w+width*2,d+width*2,hh,k)
        m.rectroof(x,y,h,w+.55,d+.55,pitch,.84,.84,tile)
        m.box(x,y,h+pitch,w-1.09,d-1.09,.14,'light')
        m.box(x,y,h+pitch+.142,w-1.62,d-1.62,.038,'deck')
        if units:
            for t in [-1,1]:
                xx=x+t*(w*.37 if w>d else 0);yy=y+t*(0 if w>d else d*.35)
                m.box(xx,yy,h+pitch+.18,2.85,2.36,.28,'slate');m.box(xx,yy,h+pitch+.46,2.95,2.46,.08,'ash')
                for i in range(7):m.box(xx,yy+i*.264-.792,h+pitch+.54,2.5,.07,.04,'sill')
    def bay(w,kind='full'):
        m=Mesh()
        for i,(z,h) in enumerate([(0,6.6),(6.6,6.27),(12.87,6.21)]):
            m.box(0,-.022,z+.18,w-.44,.05,h-.36,'brick')
            if i:
                outer=w*.78/3
                for j in [-1,0,1]:
                    xx=outer*j
                    m.box(xx,-.08,z+.69,outer-.08,.12,4.87,'sill')
                    m.box(xx,-.15,z+.83,outer-.2,.055,4.61,'brick')
                    m.box(xx,-.21,z+.92,outer-.35,.10,.84,'panel')
                    panelDetails(m,xx,z,outer)
                    window(m,xx,-.196,z+2.11,outer*.78,2.67,k=('glass' if j else 'gl2'),detail=kind=='full')
                    for side in [-1,1]:m.box(xx+side*outer*.482,-.211,z+.62,.105,.157,4.99,'pil')
                m.box(0,-.25,z+5.47,w-.54,.29,.15,'pil')
                m.box(0,-.2,z+.56,w-.56,.26,.17,'wh')
                m.box(0,-.19,z+.04,w-.38,.32,.33,'pil')
            else:
                window(m,0,-.08,.94,min(2.2,w*.42),3.53,k='gl2',rows=2)
                for j in [-1,1]:
                    xx=w*.315*j
                    m.opening(xx,-.082,1.03,3.17,w*.078,w*.078,.1,'pil')
                    m.opening(xx,-.144,1.18,3.17,w*.078-.11,w*.078-.11,.04,'brick')
                m.box(0,-.11,0,w,.27,.61,'sill')
                m.box(0,-.21,.56,w,.26,.13,'pil')
                m.box(0,-.22,4.97,w,.48,.24,'wh')
                m.xz([(-w*.5,5.22),(w*.5,5.22),(w*.5,5.91),(-w*.5,5.91)],-.18,.28,'tile')
                m.box(0,-.18,5.94,w,.45,.24,'sill')
                m.box(0,-.2,6.18,w,.46,.36,'pil')
            for t in [-1,1]:
                x=t*w*.463
                m.box(x,-.13,z,.073*w,.36,h,'pil')
                m.box(x,-.315,z+.46,.073*w*.62,.038,h-.81,'sill')
                m.box(x,-.312,z+.51,.073*w*.53,.053,h-.91,'pil')
                m.box(x,-.235,z+h-.415,.073*w+.072,.28,.075,'wh')
                m.box(x,-.204,z+.257,.073*w+.065,.324,.081,'wh')
        return m.mesh('模数窗墙 %.2f'%w)
    bays={}
    def row(c,n,x,y,angle,w,count,kind='full'):
        span=w/count
        key=round(span,4),kind
        if key not in bays:bays[key]=bay(span,kind)
        for i in range(count):
            offset=(i-(count-1)/2)*span
            link(bays[key],n+' · 窗组 %02d'%(i+1),c,x+offset*cos(angle),y+offset*sin(angle),0,angle)
    def bigWindow(m,x,y,z,width,height):
        r=width*.5;rise=width*.32
        m.opening(x,y-.08,z,z+height-rise,r,rise,.12,'gl2',28)
        m.arch(x,y-.28,z+height-rise,r,rise,.19,.34,'wh',28)
        for i in range(-4,5):
            f=i/4.5;top=z+height-rise+rise*sqrt(1-f*f)
            m.box(x+f*r,y-.184,z,.046,.135,top-z,'wh')
        for i in range(1,10):
            dh=height*i/10
            half=r if dh<height-rise else r*sqrt(max(0,1-((dh-height+rise)/rise)**2))
            m.box(x,y-.185,z+dh-.025,half*2,.14,.052,'wh')
        for f in [-1,-1/3,1/3,1]:
            hh=height-rise+rise*sqrt(1-f*f)
            m.box(x+r*f,y-.253,z,.184,.28,hh+.04,'pil')
        m.box(x,y-.29,z+height-rise-.077,width,.24,.146,'wh')
        m.box(x,y-.283,z-.21,width+.56,.42,.21,'pil')
        m.box(x,y-.332,z-.29,width+.85,.57,.093,'wh')
    def centralFace(m,w=13):
        for j in [-1,1]:
            xx=j*(w/2-1.04)
            for lo,h in [(0,6.62),(6.62,6.23),(12.85,6.46)]:piers(m,xx,-.28,lo,1.44,.66,h)
            for i in range(6):m.box(xx,-.54,.07+i*.92,1.57,.48,.886,'sill')
        for off,hh,k,dep in [(5.85,.26,'sill',.72),(6.11,.21,'wh',.96),(6.32,.76,'pil',.44),(7.08,.19,'sill',.71),(7.27,.25,'wh',.85),(12.22,1.15,'pil',.2),(18.33,.23,'pil',.55)]:
            m.box(0,-dep*.5,off,w-1.4,dep,hh,k)
        bigWindow(m,0,-.07,13.76,4.26,4.36)
        window(m,0,-.13,7.94,4.3,3.34,rect=True,k='gl2',cols=9,rows=6)
        for x in [-1.44,0,1.44]:
            m.box(x,-.38,11.38,1.34,.26,2.27,'pil')
            m.box(x,-.54,11.51,1.11,.1,1.99,'brick')
            m.box(x,-.615,11.68,.9,.052,1.65,'panel')
        for side in [-1,1]:
            m.box(side*3.99,-.214,7.51,.27,.44,10.84,'wh')
            m.box(side*.713,-.3,7.95,.18,.22,3.37,'wh')
        for i in range(-3,4):
            m.box(i*1.12,-.24,6.435,.91,.13,.54,'sill')
            m.box(i*1.12,-.34,6.48,.76,.11,.44,'wh')
            m.arch(i*1.07,-.328,18.22,.407,.32,.13,.31,'wh',12)
    def arcadePier(m,x,y,width,depth,h,heavy=False):
        m.box(x,y,0,width+.19,depth+.18,.24,'sill')
        m.box(x,y,.24,width+.105,depth+.1,.12,'lightstone')
        n=6 if heavy else 5
        for i in range(n):
            layer=(h-.59)/n
            m.box(x,y,.36+i*layer,width,depth,layer-.011,'sill' if heavy else 'sand')
        m.box(x,y,h-.23,width+.12,depth+.14,.10,'lightstone')
        m.box(x,y,h-.13,width+.22,depth+.22,.2,'pil' if heavy else 'sand')
    def tag(s,ref):
        s['图源']=ref;return s
    WEB=os.getenv('DETAIL_WEB')=='1'
    mat('lime','暖石灰抹缝','dec2a2',.87,pattern=('noise','cfa988',6.7))
    mat('plinth','石材阴面','b3aa98',.82,pattern=('noise','a99b86',7.5))
    mat('oldbronze','深铜包边','856049',.315,.6)
    mat('zinc','屋面立缝','528bb1',.36,.38)
    def window_base(m,x,y,b,w,h,rad,rect,k,cols,rows,detail):
        return _window(m,x,y,b,w,h,rad,rect,k,cols,rows,detail)
    _window=window
    def window(m,x,y,b,w,h,rad=None,rect=False,k='glass',cols=2,rows=3,detail=1):
        _window(m,x,y,b,w,h,rad,rect,k,cols,rows,detail)
        if k=='sunpane' or w<.71 or not detail:return
        r=w/2;rh=0 if rect else rad if rad!=None else min(r,h*.42);sp=b+h-rh
        t=max(.048,min(.13,w*.062))
        # Rebated sides, integrated sill & drip projecting beyond the jamb.
        for s in [-1,1]:
            m.box(x+s*(r+t-.018),y-.154,b,.039,.184,sp-b,'pil')
            m.box(x+s*(r-.024),y-.128,b,.021,.059,sp-b,'rim')
            m.box(x+s*(r+t*.48-.014),y-.239,b,.037,.029,sp-b,'wh')
            m.box(x+s*(r+t*.44-.024),y-.157,sp-.068,t+.063,.243,.092,'pil')
            m.box(x+s*(r+t*.44-.024),y-.184,b+.012,t+.042,.157,.138,'sill')
        m.box(x,y-.209,b-.119,w+.241,.221,.039,'pil')
        m.box(x,y-.166,b-.148,w+.141,.141,.03,'plinth')
        m.box(x,y-.322,b-.044,w+.26,.057,.04,'pil')
        if not rect:
            m.arch(x,y-.222,sp,r+t*.78-.021,rh+t*.78-.019,.028,.061,'pil',24)
            m.arch(x,y-.129,sp,r-.037,rh-.034,.028,.065,'rim',24)
            if w>1.61:
                m.arch(x,y-.189,sp,r+t+.014,rh+t+.014,.031,.081,'pil',24)
                m.arch(x,y-.216,sp,r-.01,rh-.01,t+.026,.089,'wh',6,(pi*.465,pi*.535))
        # Pane rebates cast a narrow shadow at the top of each glass panel.
        if not WEB:
            for i in range(1,rows):
                m.box(x,y-.132,b+(sp-b)*i/rows-.034,w,.043,.061,'dark')
            for j in range(1,cols):
                u=w*(j/cols-.5)
                m.box(x+u,y-.12,b,t*.781,.048,sp-b+rh*sqrt(1-(u/r)**2),'dark')
    _cap=cap
    def cap(m,x,y,w,d,h,pitch=1.08,tile='tile',units=True):
        _cap(m,x,y,w,d,h,pitch,tile,units)
        m.box(x,y,h-1.07,w+.22,d+.22,.076,'pil')
        m.box(x,y,h-.103,w+1.047,d+1.047,.065,'pil')
        if h<8.0:return
        # Roll-seams run along pitch of hipped eaves; cap both diagonals.
        for s in [-1,1]:
            for t in [-1,1]:
                m.rod((x+s*(w/2+.275),y+t*(d/2+.275),h),(x+s*(w/2-.565),y+t*(d/2-.565),h+pitch),.041,'light')
            for j in range(int((w-1.2)/1.17)+1):
                xx=x+(j-int((w-1.2)/1.17)/2)*1.17
                m.rod((xx,y+s*(d/2+.275),h),(xx,y+s*(d/2-.565),h+pitch),.022,'zinc',6)
            for j in range(int((d-1.2)/1.17)+1):
                yy=y+(j-int((d-1.2)/1.17)/2)*1.17
                m.rod((x+s*(w/2+.275),yy,h),(x+s*(w/2-.565),yy,h+pitch),.022,'zinc',6)
        if not WEB:
            for s in [-1,1]:
                for j in range(int(w/.653)):m.box(x+(j-(int(w/.653)-1)/2)*.653,y+s*(d/2+.196),h-.838,.188,.155,.174,'pil')
    _pier=arcadePier
    def arcadePier(m,x,y,width,depth,h,heavy=False):
        _pier(m,x,y,width,depth,h,heavy)
        m.box(x,y,.339,width-.022,depth-.022,h-.5,'plinth' if heavy else 'line')
        for z,xy,a,k in [(.21,.106,.054,'pil'),(.349,.067,.038,'sill'),(h-.275,.04,.045,'lightstone'),(h-.151,.096,.043,'sill' if heavy else 'sand'),(h+.047,.135,.051,'wh' if heavy else 'lightstone')]:
            m.box(x,y,z,width+2*xy,depth+2*xy,a,k)
    def archivolt(m,y,h,r,rise,s,mid):
        t=.232 if mid else .166
        m.arch(0,y+s*.308,h,r+.013,rise+.013,.031,.076,'pil',40)
        m.arch(0,y+s*.311,h,r+t-.042,rise+t-.042,.042,.073,'pil',40)
        m.arch(0,y+s*.285,h,r+t+.008,rise+t+.008,.035,.062,'sill',40)
        for i in range(13):
            a=i*pi/13+.002
            m.arch(0,y+s*.319,h,r+.046,rise+.046,t-.094,.021,'wh',3,(a,a+pi/13-.004))
        m.box(0,y+s*.302,h+rise+t+.072,r*2,.04,.061,'pil')
    def panelDetails(m,x,z,w):
        for s in [-1,1]:
            m.box(x+s*(w/2-.174),-.26,z+.944,.042,.045,.832,'sill')
        m.box(x,-.232,z+.906,w-.297,.121,.049,'pil')
        m.box(x,-.226,z+1.758,w-.28,.094,.045,'pil')
        m.box(x,-.206,z+5.357,w-.094,.194,.047,'sill')
        m.box(x,-.28,z+.614,w-.058,.107,.039,'pil')


    def shell(m,x,y,z,w,d,h,k):
        # Leave a free volume for on-site interiors; do not fill the full building footprint with solid faces.
        t=.165
        for side in [-1,1]:
            m.box(x,y+side*(d-t)/2,z,w,t,h,k)
            m.box(x+side*(w-t)/2,y,z,t,d-2*t,h,k)
        m.box(x,y,z-.02,w-.34,d-.34,.079,'ash')
        if (w,d)!=(30,45):m.box(x,y,z+h-.092,w-.34,d-.34,.09,'cel' if 'cel' in mats else 'sill')

    def belt(m,x,y,z,w,d,h,k,t=.41):
        for s1 in [-1,1]:
            m.box(x+s1*(w-t)*.5,y,z,t,d,h,k)
            m.box(x,y+s1*(d-t)*.5,z,w-2*t,t,h,k)

    def main_build():
        central=coll('01.1 ｜ 三拱门厅与主窗',core)
        west=coll('01.2 ｜ 翼楼与竖向壁柱',core)
        rear=coll('01.3 ｜ 后翼及背立面 · G02',core,gap='G02')
        b=Mesh()
        # Crossbar and front projections. Stepped floor plan.
        shell(b,0,52.25,0,100,13.5,19.77,'brick')
        shell(b,0,39.25,0,38,12.5,20.15,'brick')
        b.box(0,31.5,0,13,3,20.32,'brick')
        b.box(0,29.25,5.86,13,1.5,14.46,'brick')
        cap(b,0,52.25,100,13.5,19.93,1.17)
        cap(b,0,39.29,38,13.18,20.42,1.25,units=False)
        cap(b,0,31.68,13,6.36,20.85,1.32,units=False)
        # cornices on setback
        for s in [-1,1]:
            for x,y in [(s*49.35,45.38),(s*19.7,45.33),(s*18.36,32.89),(s*7.16,32.87)]:
                for z,h in [(0,6.61),(6.61,6.26),(12.87,6.24)]:piers(b,x,y,z,1.14,.74,h)
        b.put('本馆 · 三段进深与屋面',core,bev=.028)
        for s in [-1,1]:
            ang=pi/2*s
            row(west,'正立面',s*34.5,45.49,0,29,5)
            row(west,'肩楼',s*12.5,32.99,0,10.44,2)
            row(west,'肩楼转角',s*19.003,39.28,ang,11.84,2)
            row(west,'横翼端部',s*50.003,52.25,ang,12.9,2)
            row(rear,'后立面',s*29.51,59.004,pi,40.45,7)
        r=Mesh();shell(r,0,79,0,18,40,19.78,'brick');cap(r,0,79,18,40,19.93,1.17,units=False)
        r.put('后伸翼 · 进深按俯视图估算',rear,bev=.02)
        for s in [-1,1]:row(rear,'后翼侧窗',s*9.002,79,s*pi/2,39,7)
        row(rear,'后端立面',0,99.003,pi,17.15,3)
        a=Mesh();centralFace(a)
        for j in [-1,0,1]:
            x=j*2.98
            a.spandrel(x,-.1,4.33,1.295,.74,5.89,1.02,'pil')
            a.arch(x,-.68,4.33,1.29,.74,.175,.23,'wh',28)
            a.arch(x,-.62,4.33,1.476,.93,.085,.18,'sill',28)
            a.box(x,-.7,5.08,.18,.26,.31,'pil')
            a.opening(x,1.42,.675,4.24,1.37,.73,.085,'dark',20)
            for t in [-1,1]:
                a.box(x+t*.61,1.346,.7,1.14,.107,3.35,'gl2')
                a.box(x+t*1.236,1.26,.69,.097,.144,3.56,'metal')
                a.box(x+t*.085,1.263,.71,.105,.15,3.39,'metal')
                a.rod((x+t*.18,1.102,1.81),(x+t*.18,1.102,2.46),.036,'gold')
                a.box(x+t*.62,1.22,.7,1.24,.1,.21,'bronze')
            a.box(x,1.245,4.08,2.6,.1,.123,'metal')
            for i in range(-2,3):
                a.rod((x,1.297,4.16),(x+1.21*sin(.5*i),1.297,4.2+.73*cos(.5*i)),.028,'metal')
        for x in [-4.47,-1.49,1.49,4.47]:
            a.box(x,-.14,.63,.38,.96,5.22,'pil')
            a.box(x,-.15,.63,.54,1.12,.45,'sill')
            a.box(x,-.16,4.19,.54,1.05,.16,'wh')
            if abs(x)<2:
                a.rod((x,-.6,3.88),(x,-1.12,3.88),.055,'metal')
                a.cyl(x,-1.05,3.35,.095,.52,'lamp',6,.205)
                a.cyl(x,-1.05,3.85,.26,.26,'metal',6,.025)
                a.ball(x,-1.05,4.137,.044,.044,.085,'gold')
        a.box(0,.396,.01,10.4,2.4,.68,'sill')
        for i in range(5):
            a.box(0,-2.64+.37*i,.004,10.6,.384,.135*(i+1),'sill')
            a.box(0,-2.688+.37*i,.135*(i+1),10.7,.41,.043,'wh')
        for s in [-1,1]:
            for i in range(3):a.box(s*5.42,-2.27+.72*i,0,.61,.73,.55+i*.245,'pil')
        # 本馆檐下明暗线、矩形壁板、门楣饰章
        for j in [-3,-2,-1,1,2,3]:
            x=j*1.135
            a.box(x,-.51,6.341,1.109,.124,.697,'rim')
            a.box(x,-.585,6.393,.985,.085,.597,'pil')
            a.box(x,-.638,6.445,.846,.084,.49,'sill')
            a.box(x,-.68,6.488,.775,.046,.403,'wh')
        for j in range(41):a.box((j-20)*.223,-.552,7.049,.135,.209,.162,'wh')
        for r,y,k in [(.434,-.526,'pil'),(.361,-.574,'rim'),(.317,-.599,'wh')]:
            a.rod((0,y+.093,6.729),(0,y,6.729),r,k,48)
        for j in [-1,1]:
            a.tube([(j*.236*cos(t),-.642,6.724+.226*sin(t)) for t in [-1.24+.112*l for l in range(21)]],.021,'sill')
        a.tube([(.139*cos(t),-.655,6.739+.145*sin(t)) for t in [pi-.62+.112*l for l in range(40)]],.026,'rim')
        a.rod((0,-.657,6.64),(0,-.657,6.847),.018,'rim')
        a.rod((-.104,-.657,6.836),(.104,-.657,6.836),.016,'rim')
        a.put('本馆入口 · 拱门扇窗与六边壁灯',central,0,28.5,bev=.012)
    main_build()
    log('facades')

    def horseshoe(m,x,y,z,r,k,bolts=True):
        # U silhouette with rolled ends and studs
        for i in range(32):
            lo=pi+i*pi/32;hi=lo+pi/32
            m.xz([(x+cos(t)*r*s,z+sin(t)*r*s) for t,s in [(lo,.65),(lo,1),(hi,1),(hi,.65)]],y,.205,k)
        for s in [-1,1]:
            m.xz([(x+s*r*f,z+r*g) for f,g in [(.65,0),(1,0),(.865,.889),(.534,.886)]],y,.21,k)
            m.box(x+s*.712*r,y-.009,z+.855*r,r*.394,.242,r*.122,k)
            if bolts:
                for a in [.22,.65]:m.ball(x+s*r*(.825-.15*a),y-.123,z+r*a,.062*r,.037,.062*r,'gold')
        if bolts:
            for i in range(7):
                a=pi+(i+.5)*pi/7
                m.ball(x+cos(a)*.824*r,y-.121,z+sin(a)*.824*r,.052*r,.042,.052*r,'gold')
    def makeTower():
        body=Mesh()
        body.box(0,0,20.97,10.2,10.2,6.39,'brick')
        for z,w,h,k in [(21.93,10.69,.26,'pil'),(26.94,10.65,.18,'pil'),(27.12,10.99,.15,'rim'),(27.27,11.24,.29,'wh'),(27.56,11,.11,'light')]:
            body.box(0,0,z,w,w,h,k)
        for s in [-1,1]:
            for t in [-1,1]:
                body.box(s*4.88,t*4.88,22.08,.89,.89,4.98,'pil')
                body.rectroof(s*5,t*5,27.63,.56,.56,1.04,.213,.213,'wh')
        body.put('钟塔 · 露台与四角尖石',tower,0,41,bev=.035)
        for ix in range(4):
            fa=Mesh();count=3 if ix%2==0 else 2
            for j in range(count):
                x=(j-(count-1)/2)*(8.55/count)
                window(fa,x,-5.107,22.47,1.76,4.09,rows=5)
            for j in range(count+1):
                x=(j-count*.5)*8.55/count
                piers(fa,x,-5.255,22.16,.415,.46,4.79)
            fa.put('钟塔高拱窗 · %d'%(ix+1),tower,0,41,0,ix*pi/2)
        A=coll('A ｜ 常规版 · 直坡蓝顶',tower)
        B=coll('B ｜ 雪景版 · 弧坡蓝顶  G08',tower,ref='T7B240432F255',gap='G08 仅轮廓备选')
        B.hide_render=True;B.hide_viewport=True
        for curved,C in [(False,A),(True,B)]:
            roof=Mesh()
            count=14 if curved else 1
            for i in range(count):
                def width(u):return 10.82-5.34*(1-sqrt(max(0,1-u*u)) if curved else u)
                a=width(i/count);b=width((i+1)/count)
                roof.rectroof(0,0,27.67+4*i/count,a,a,4/count,(a-b)*.5,(a-b)*.5,'tile' if not curved else 'light')
                for s in [-1,1]:
                    for t in [-1,1]:
                        roof.rod((s*a/2,t*a/2,27.67+4*i/count),(s*b/2,t*b/2,27.67+4*(i+1)/count),.051,'light' if not curved else 'wh')
            roof.put('下层蓝色屋面',C,0,41)
            e=Mesh();horseshoe(e,0,0,0,1.39,'wh')
            e.rod((0,.025,0),(0,-.143,0),.932,'sill',42)
            for j in range(3):
                pts=[]
                for i in range(24):
                    u=i/23;r=.11+u*.661;a=tau*j/3+2.56*u
                    pts.append((r*cos(a),-.23,r*sin(a)))
                e.tube(pts,.085,'wh')
            e.ball(0,-.234,0,.159,.072,.159,'gold')
            e=e.put('浮雕马蹄与三旋纹 · 待核',C,0,41-(5.29 if curved else 4.69),29.24)
            e.rotation_euler.x=-(.29 if curved else .58)
        b=Mesh()
        for z,w,h,k in [(31.65,6.02,.19,'wh'),(31.84,5.73,.22,'sill'),(36.27,5.63,.22,'wh'),(36.49,5.94,.21,'sill'),(36.7,6.12,.16,'wh')]:
            b.box(0,0,z,w,w,h,k)
        for s in [-1,1]:
            for t in [-1,1]:
                b.box(s*2.035,t*2.035,32.05,1.23,1.23,4.25,'pil')
                b.box(s*2.11,t*2.11,32.15,1.26,1.26,.21,'wh')
        b.rectroof(0,0,36.86,5.83,5.83,7.79,2.808,2.808,'blue')
        for s in [-1,1]:
            for t in [-1,1]:b.rod((s*2.91,t*2.91,36.86),(s*.11,t*.11,44.65),.049,'light')
        b.cyl(0,0,44.53,.153,.52,'gold')
        horseshoe(b,0,0,45.76,.767,'wh',False)
        b.put('敞口钟室 · 尖顶与马蹄尖饰',tower,0,41,bev=.014)
        face=Mesh();face.spandrel(0,-2.256,34.45,1.429,1.32,36.3,.765,'pil')
        face.arch(0,-2.675,34.45,1.423,1.32,.186,.22,'wh',28)
        for s in [-1,1]:
            face.box(s*1.506,-2.687,32.06,.178,.217,2.4,'wh')
            face.box(s*2.146,-2.668,32.3,.28,.12,3.67,'sill')
            face.box(s*2.146,-2.718,32.49,.126,.106,3.29,'pil')
        mesh=face.mesh('钟室拱券')
        for i in range(4):link(mesh,'钟室 · 通透拱券',tower,0,41,0,i*pi/2)
        b=Mesh()
        b.box(0,0,35.78,.28,4.62,.43,'wal')
        b.cyl(0,0,34.89,.085,1.11,'metal')
        b.lathe(0,0,[(.227,35.13),(.491,35.04),(.579,34.9),(.62,34.66),(.74,33.88),(.9,33.63),(1.12,33.49),(1.127,33.4),(1.03,33.353),(.815,33.471),(.63,33.843),(.465,34.73),(.24,34.93)],'bronze',48)
        for r,z in [(1.09,33.425),(.76,33.9),(.61,34.68)]:b.hoop(0,0,z,r,.035,'gold')
        b.cyl(0,0,33.16,.061,1.8,'metal');b.ball(0,0,33.19,.169,.169,.21,'bronze')
        b.put('悬钟 · 铜钟与钟舌',tower,0,41)
    makeTower()
    log('tower')
    def gallery():
        cx=18.5;cy=33;R=27.5;down=-12
        a=asin(R/hypot(cx,cy-down))-atan(cx/(cy-down))
        x=R*cos(a);y=down+R*sin(a)
        length=hypot(x-cx,y-cy);arcR=R*(pi+2*a)
        # Nine equal straight spans on each side, single central gate span between ten curved bays per side
        halfGate=2.73;ns=9;nc=10
        def pt(d):
            if abs(d)<=arcR/2+.00001:return (R*sin(d/R),down-R*cos(d/R))
            u=(abs(d)-arcR*.5)/length
            return ((1 if d>0 else -1)*(x*(1-u)+cx*u),y+(cy-y)*u)
        ds=[halfGate+(arcR/2-halfGate)*i/nc for i in range(nc)]+[arcR/2+length*i/ns for i in range(ns+1)]
        seq=[-v for v in reversed(ds)]+ds
        loc=[pt(i) for i in seq]
        store={}
        for i,(p,q) in enumerate(zip(loc,loc[1:])):
            dx=q[0]-p[0];dy=q[1]-p[1];L=hypot(dx,dy);theta=atan2(dy,dx)
            cls='中央拱' if i==nc+ns else ('直廊' if i<ns or i>=len(seq)-1-ns else '曲廊')
            mid=cls=='中央拱'
            if cls not in store:
                m=Mesh();r=(L-(.76 if mid else .577))/2;h=2.71;rise=1.15 if mid else 1.03;top=4.59 if mid else 4.35
                for s in [-1,1]:
                    yy=s*1.125
                    m.spandrel(0,yy,h,r,rise,top,.492,'brick')
                    for j in [-1,1]:
                        m.arch(0,yy+j*.264,h,r,rise,.232 if mid else .166,.116,'wh',24)
                        archivolt(m,yy,h,r,rise,j,mid)
                        if mid:m.arch(0,yy+j*.273,h,r+.241,rise+.241,.06,.12,'sill',24)
                    for t in [-1,1]:
                        m.box(t*(r+(L/2-r)/2),yy,h,L/2-r,.604,top-h,'pil')
                    m.box(0,yy,top-.194,L,.706,.18,'sill')
                m.box(0,0,top-.041,L,2.96,.17,'wh')
                if mid:
                    m.box(0,0,top+.115,L+.68,3.33,.17,'wh')
                    m.rectroof(0,0,top+.284,L+.621,3.16,.921,.122,.512,'tile')
                store[cls]=m.mesh(cls+' · 双排拱券')
            link(store[cls],cls+' · %02d'%(i+1),arcade,(p[0]+q[0])/2,(p[1]+q[1])/2,0,theta)
        for i,(xx,yy) in enumerate(loc):
            heavy=i in (nc+ns,nc+ns+1)
            th=max(-arcR/2,min(arcR/2,seq[i]))/R
            key='门柱' if heavy else '廊柱'
            if key not in store:
                m=Mesh()
                for side in [-1,1]:
                    arcadePier(m,0,side*1.125,.753 if heavy else .62,.641,2.71,heavy)
                    m.box(0,side*1.125,2.72,.634 if heavy else .51,.587,1.631,'pil')
                store[key]=m.mesh(key)
            link(store[key],key+' · %02d'%i,arcade,xx,yy,0,th)
        m=Mesh()
        def section(d):
            x,y=pt(d);t=max(-arcR/2,min(arcR/2,d))/R
            return x,y,t
        steps=[arcR*.5+length]+[arcR*.5-i*arcR/120 for i in range(121)]+[-arcR*.5-length]
        for profile,k in [([(-1.61,.013),(1.61,.013),(1.61,.098),(-1.61,.098)],'pave'),([(-1.612,4.46),(1.612,4.46),(1.612,4.58),(-1.612,4.58)],'wh'),([(-1.54,4.57),(1.54,4.57),(1.08,5.32),(-1.08,5.32)],'tile'),([(-1.09,5.31),(1.09,5.31),(1.09,5.36),(-1.09,5.36)],'light')]:
            m.loft([[(xx-sin(t)*j,yy+cos(t)*j,z) for j,z in profile] for xx,yy,t in map(section,reversed(steps))],k)
        m.put('连续弧顶 · R27.5 · 切线 %.2f°'%math.degrees(a),arcade)
        return loc
    galleryPts=gallery()
    log('arcade')

    def colonnadeWall(n,c,p,q,h=5.7,d=3.1,side2=True,pitch='tile'):
        dx=q[0]-p[0];dy=q[1]-p[1];L=hypot(dx,dy)
        m=Mesh();m.box(0,0,0,L,d,h-.7,'brick')
        m.box(0,0,.02,L+.12,d+.18,.5,'sill')
        cap(m,0,0,L,d,h-.28,.74,pitch,False)
        for j in range(max(2,round(L/4.61))):
            cell=L/max(2,round(L/4.61));x=cell*(j+.5)-L*.5
            window(m,x,-d*.5,.87,min(2.0,.41*cell),min(h-2.26,3.28),rows=2)
            for s in [-1,1]:
                xx=x+cell*.336*s
                m.opening(xx,-d*.5-.039,.82,.49*h,.364,.315,.162,'pil')
                m.opening(xx,-d*.5-.117,.949,.49*h,.25,.191,.052,'brick')
            m.box(x-cell*.5+.082,-d*.5,0,.26,.34,h-1,'pil')
            if side2:
                m.box(x,d*.5,1,1.58,.16,h-2.76,'wh')
                m.box(x,d*.5+.094,1.1,1.38,.06,h-2.96,'gl2')
                m.box(x,d*.5+.18,1.06,.091,.07,h-2.93,'wh')
        return m.put(n,c,(p[0]+q[0])*.5,(p[1]+q[1])*.5,0,atan2(dy,dx))
    mat('dado','弧厅 · 赭红墙脚','aa6653',.65,0,0,('noise','c1896d',4))
    mat('canopy','亚麻篷布','fffaf1',.71,.04,0,('noise','e4e4e8',38))
    def drum(s,c):
        tagname='TD516B9214B95 · T52E8906C30E6'
        c['参考']=tagname
        m=Mesh()
        def band(r,h,t,k):
            N=112
            m.loft([[(r*cos(a),r*sin(a),z) for a in [pi*(i/N-.5) for i in range(N+1)]] for z in [h,h+t]],k,True)
        for r,h,t,k in [(6.879,.0,.693,'dado'),(6.935,.691,.071,'sill'),(6.987,4.284,.162,'pil'),(7.107,4.435,.271,'pil'),(7.214,4.689,.325,'wh'),(7.196,5.006,.164,'rim'),(7.244,5.166,.774,'pil'),(7.258,5.925,.086,'wh'),(7.185,5.999,.027,'deck')]:band(r,h,t,k)
        tag(m.put('半圆侧厅 · 叠檐与勒脚',c,s*57,2,0,0 if s<0 else pi),tagname)
        for i in range(-3,4):
            a=-s*(pi/2+i*pi/7);door=i==1;w=3.029
            m=Mesh()
            m.box(0,.156,.73,w,.321,3.684,'brick')
            if not door:
                m.opening(0,-.041,1.018,2.943,1.324,1.025,.077,'wal',34)
                m.opening(0,-.096,1.103,2.943,1.244,.94,.048,'glass',38)
                m.arch(0,-.116,2.94,1.247,.946,.094,.148,'line',48)
                m.box(0,-.125,2.883,2.632,.137,.118,'line')
                m.box(0,-.137,1.01,2.642,.131,.1,'line')
                for side in [-1,1]:m.box(side*1.292,-.127,1.076,.092,.123,1.87,'line')
                for t in [pi*.25,pi*.5,pi*.75]:
                    m.rod((0,-.135,2.938),(1.267*cos(t),-.135,2.938+.958*sin(t)),.055,'line',6)
                m.box(0,-.096,.947,2.718,.319,.081,'lightstone')
            else:
                m.box(0,-.056,.027,2.32,.116,3.337,'wal')
                m.box(0,-.125,.113,2.168,.06,3.056,'glass')
                m.box(0,-.177,2.356,2.19,.105,.119,'line')
                for j in [-2,-1,0,1,2]:m.box(j*.536,-.171,.083,.071,.095,3.125,'line')
                for j in [-1,1]:
                    for z in [1.0,1.394]:m.rod((j*.126,-.19,z),(j*.126,-.317,z),.026,'rim')
                    m.cyl(j*.126,-.318,.97,.029,.456,'sill',16)
                for j in range(10):
                    rows=[]
                    for k in range(6):
                        th=pi*(j+k*.2)/10;rows.append([(1.345*cos(v)*cos(th),-.042-1.167*cos(v)*sin(th),3.075+.972*sin(v)) for v in [pi*.499*t/18 for t in range(19)]])
                    last=None
                    for row0 in rows:
                        z=m.verts(row0)
                        if last:m.bridge(z,last,'canopy',True,False)
                        last=z
                    m.tube(rows[0],.009,'pil',6)
                m.tube([(1.35*cos(a),-.042-1.169*sin(a),3.075) for a in [t*pi/64 for t in range(65)]],.033,'wh')
                m.box(0,-.58,.008,2.743,1.307,.081,'sill')
            m.put('侧厅 · '+('伞形雨篷与双开门' if door else '放射扇窗'),c,57*s+6.785*sin(a),2-6.785*cos(a),0,a,bev=.005)
        m=Mesh()
        m.loft([[(r*cos(a),r*sin(a),z) for r,z in [(6.772,.0),(8.171,0),(8.171,.06),(6.772,.06)]] for a in [pi*(j/64-.5) for j in range(65)]],'pave')
        m.put('弧厅门前石道',c,57*s,2,0,0 if s<0 else pi)

    def sidebuilds():
        for s in [-1,1]:
            sc=coll(('01.4 L' if s<0 else '01.5 R')+' ｜ 本馆教学翼 · 低廊相接',core)
            x=66*s;y=65.5
            b=Mesh();shell(b,x,y,0,12,57,19.78,'brick');cap(b,x,y,12,57,19.94)
            for side in [-1,1]:
                row(sc,'侧廊教室',x+side*6.004,y,side*pi/2,55.72,10,'long')
            row(sc,'教学楼北端',x,94.004,pi,11.72,2)
            b.put('端楼屋面与采光箱',sc)
            a=Mesh()
            for j in [-1,1]:
                for z,h in [(0,6.6),(6.6,6.27),(12.87,6.15)]:piers(a,j*5.05,-.246,z,1.04,.743,h)
            bigWindow(a,0,-.06,13.31,4.46,4.67)
            window(a,0,-.099,7.64,4.46,3.98,rect=True,k='gl2',cols=7,rows=5)
            for xx in [-1.52,0,1.52]:
                a.box(xx,-.286,11.74,.209,.354,1.41,'pil')
            for z in [5.89,6.26,18.49]:a.box(0,-.2,z,10.42,.68,.33,'pil')
            window(a,0,-.08,.23,3.41,4.49,k='dark',cols=4)
            a.box(0,-.59,.03,4.06,1.28,.23,'pil')
            a.put('端楼山墙 · 大拱窗',sc,x,37)
            colonnadeWall('本馆东西连廊',sc,(19*s,39.28),(60*s,39.28)) if s==1 else colonnadeWall('本馆东西连廊',sc,(-60,39.28),(-19,39.28))
            colonnadeWall('横翼至教学翼 · 一层连通段',sc,(50,52.25),(60,52.25),5.9,3.55) if s>0 else colonnadeWall('横翼至教学翼 · 一层连通段',sc,(-60,52.25),(-50,52.25),5.9,3.55)
            sc=coll('食堂 '+('A' if s<0 else 'B')+' · 半圆前厅 G06',wings,gap='二创图暂名')
            if s<0:colonnadeWall('弧廊至侧厅',sc,(-57,-19),(-26.45,-19),5.25)
            else:colonnadeWall('弧廊至侧厅',sc,(26.45,-19),(57,-19),5.25)
            hall=Mesh()
            shell(hall,x,1.5,0,18,53,6.51,'brick')
            cap(hall,x,1.5,18,53,6.72,.92,units=False)
            belt(hall,x,1.5,0,18.24,53.2,.65,'sill')
            hall.put('侧厅主体 G06',sc)
            drum(s,sc)
            for angle,count,xx,yy in [(0,4,x,-25),(pi,4,x,28),(pi/2,12,x+9,1.5),(-pi/2,12,x-9,1.5)]:
                m=Mesh()
                for j in range(count):
                    d=(j-(count-1)*.5)*4.37
                    if angle*s<0 and abs(angle)==pi/2 and (abs(d)<7.9 or abs(d+20.5)<2.3):continue

                    window(m,d,-.015,1.12,2.03,3.46)
                    m.box(d+2.13,-.13,.5,.38,.35,5.22,'pil')
                m.put('侧厅窗列',sc,xx,yy,0,angle)
    sidebuilds()
    def furniture():
        m=Mesh()
        m.lathe(0,0,[(.168,0),(.168,.08),(.123,.14),(.109,.51),(.089,.64),(.073,.68),(.055,3.97),(.116,4.08),(.123,4.19)],'metal',12)
        for h,r in [(.12,.149),(.56,.104),(3.91,.095),(4.06,.118)]:m.hoop(0,0,h,r,.018,'bronze',12)
        m.cyl(0,0,4.18,.118,.462,'lamp',6,.226)
        for i in range(6):
            a=tau*i/6;m.rod((cos(a)*.123,sin(a)*.123,4.15),(cos(a)*.249,sin(a)*.249,4.68),.018,'metal',5)
        m.cyl(0,0,4.634,.296,.061,'metal',6)
        m.cyl(0,0,4.695,.302,.153,'metal',6,.076)
        m.ball(0,0,4.885,.062,.062,.112,'gold')
        lamp=m.mesh('六棱灯 · 共享构件')
        m=Mesh()
        for i in range(5):m.box(0,(i-2)*.129,.503,2.08,.117,.084,'honey')
        for s in [-1,1]:
            for d in [-1,1]:
                m.box(.785*s,.211*d,.016,.092,.096,.45,'metal')
                m.box(.785*s,.211*d,.007,.161,.148,.041,'metal')
                m.rod((s*.356,d*.222,.471),(s*.793,d*.222,.181),.035,'metal')
            m.box(s*.784,0,.41,.147,.63,.093,'metal')
            for i in range(5):m.cyl(s*.782,(i-2)*.129,.586,.016,.004,'bronze',7)
        m.box(0,0,.428,1.56,.103,.072,'metal')
        return lamp,m.mesh('公园椅 · 柚木五板')
    lamp,bench=furniture()
    mat('argent','泉像 · 月白铜绿','93a8a1',.34,.52,0,('noise','d1d7c9',6))
    mat('shadowAg','錾刻处 · 铜绿','465e60',.46,.38)
    mat('hairAg','泉像 · 发带','788f90',.36,.48)
    mat('urn','紫褐斑岩','75453b',.21,.36,0,('noise','c79679',11))
    mat('rill','叠水 · 银蓝','61c7e3',.13,.33,.24)
    mat('foam','薄沫','d9fbff',.21,.11,.76)
    def spline(ps,n=4):
        a=[V(i) for i in ps];out=[]
        for j in range(len(a)-1):
            b,c=a[j:j+2];d=(c-a[max(0,j-1)])*.5;e=(a[min(len(a)-1,j+2)]-b)*.5
            for i in range(n):
                t=i/n;out.append(b+(c-b)*t*t*(3-2*t)+d*t*(1-t)**2-e*t*t*(1-t))
        return out+[a[-1]]
    def tendril(m,p,k='argent',n=12):
        a=spline(p,3);v=None;R=[]
        for i,q in enumerate(a):
            w=(a[min(i+1,len(a)-1)].xyz-a[max(i-1,0)].xyz).normalized()
            if v==None:v=w.orthogonal().normalized()
            u=w.cross(v).normalized();v=u.cross(w)
            R.append([tuple(q.xyz+max(.0004,q.w)*(v*cos(tau*j/n)+u*sin(tau*j/n))) for j in range(n)])
        m.loft(R,k,True)
    def figure(m,i):
        # 造型以正面剪影为准。共用基点，各尊站姿与裙摆褶线略异。
        K='argent';H='hairAg';D='shadowAg';N=64 if WEB else 112
        keys=[(2.153,.346,.268,-.018),(2.22,.323,.237,.002),(2.49,.267,.199,.061),(2.82,.239,.184,.049),(3.018,.254,.195,.005),(3.297,.244,.17,-.026),(3.489,.177,.132,-.032),(3.61,.163,.127,-.023),(3.804,.221,.181,-.013),(3.945,.25,.139,-.014),(4.037,.212,.105,-.019),(4.073,.115,.085,-.029)]
        rows=spline(keys,6)
        def mantle(t,a,bias=0):
            z,r,d,x=t;u=(z-2.153)/1.92;am=.14-.093*u
            ph=a+.35*sin(6.12*u+i*.34)+.62*u
            b=1+am*(sin(11*ph)+.42*cos(16*ph+.7)+.26*sin(23*ph))+.026*sin(7*a+z)
            y=-.294-.038*cos(7*u)+.018*i
            return (x+(r*b+bias)*cos(a),y+(d*b+bias)*sin(a),z+.046*max(0,1-u*4)*sin(5*a))
        m.loft([[mantle(t,j*tau/N) for j in range(N)] for t in rows],K,True)
        # Layered fabric falling diagonally from hip and across the chest
        for side in [-1,1]:
            layers=[]
            for j in range(21):
                t=j/20;layer=[]
                for l in range(50):
                    a=l*pi/49-pi;z=3.5-t*(.425+side*.241*cos(a)+.071*sin(a*3+side))
                    idx=next(q for q in range(len(rows)-1) if rows[q+1].x>=z)
                    row=rows[idx].lerp(rows[idx+1],(z-rows[idx].x)/(rows[idx+1].x-rows[idx].x))
                    layer.append(mantle(row,a,.021+.014*sin(5*a+side*t*1.2)+.034*t+.013*side))
                layers.append(layer)
            first=None
            for layer in layers[::-1]:
                nxt=m.verts(layer)
                if first:m.bridge(first,nxt,K,True,False)
                first=nxt
            m.tube(layers[-1],.012,K)
            tendril(m,[(.21*side,-.237,4.02,.097),(.28*side,-.192,3.8,.085),(.337*side,-.14,3.24,.091),(.31*side,-.203,2.97,.085),(.346*side,-.254,2.79,.057),(.482*side,-.208,2.58,.034),(.516*side,-.19,2.557,.003)])
            for j in range(3):
                m.tube(spline([(.195*side,-.38,4.021-.056*j),(.088*side,-.507,3.846-.057*j),(-.054*side,-.481,3.739-.05*j),(-.153*side,-.409,3.666-.049*j)]),.012,K)
        for j in range(3):
            z=3.525+.043*j
            m.tube([(-.036+.186*cos(a),-.306+.167*sin(a),z+.026*cos(a+.25)) for a in [q*tau/50 for q in range(50)]],.021 if j!=1 else .014,H if j==1 else K,9,True)
        x=-.039;y=-.34
        m.lathe(x,y+.047,[(.132,4),(.081,4.101),(.091,4.235)],K,24)
        face=[(4.124,.017,.019,-.112),(4.148,.06,.066,-.069),(4.214,.114,.113,-.033),(4.303,.139,.126,-.019),(4.382,.142,.139,-.001),(4.46,.093,.111,.008),(4.485,.026,.044,0)]
        m.loft([[(x+w*cos(a*tau/40),y+d*sin(a*tau/40)+o,z) for a in range(40)] for z,w,d,o in spline(face,4)],K,True)
        m.ball(x,y+.055,4.351,.175,.164,.205,H,34)
        tendril(m,[(x,y-.138,4.301,.008),(x,y-.15,4.246,.012),(x,y-.163,4.229,.018),(x,y-.145,4.223,.008)])
        for s in [-1,1]:
            m.tube(spline([(x+s*.023,y-.148,4.281),(x+s*.056,y-.139,4.273),(x+s*.086,y-.12,4.289)]),.004,D,7)
            m.tube(spline([(x+s*.018,y-.146,4.311),(x+s*.057,y-.139,4.323),(x+s*.093,y-.115,4.315)]),.006,H)
            m.tube(spline([(x,y-.154,4.193),(x+.014*s,y-.154,4.196),(x+.035*s,y-.144,4.199)]),.004,D,7)
            tendril(m,[(x+s*.061,y+.03,4.432,.054),(x+s*.085,y+.03,4.523,.049),(x+s*.115,y+.032,4.632,.002)],K,16)
            tendril(m,[(x+s*.082,y-.004,4.498,.018),(x+s*.095,y-.009,4.539,.013),(x+s*.108,y+.015,4.59,.001)],D)
            for j in range(7):
                d=j*.021
                tendril(m,[(x+.019*s,y-.074+d*.67,4.474,.04),(x+.103*s,y-.113+d,4.407+d*.33,.036),(x+(.121+d*.37)*s,y-.077+1.51*d,4.284,.033),(x+(.137+d*.6)*s,y-.036+1.56*d,4.079,.032),(x+(.221+.034*cos(j))*s,y-.054+1.44*d,3.844+.04*j,.022),(x+.284*s,y+.042+1.33*d,3.748+.041*j,.002)],H if j%3 else K)
        # Raised arms and fingers steady a tilted, hollow water vessel
        J=V((.239,-.492,4.276));ax=V((.144,-.954,-.269)).normalized()
        B=V((0,0,1)).cross(ax).normalized();C=ax.cross(B)
        def point(t,r,a):return tuple(J+ax*t+(B*cos(a)+C*sin(a))*r)
        shape=[(-.274,.044),(-.252,.113),(-.224,.12),(-.188,.106),(-.15,.167),(-.084,.211),(-.019,.212),(.076,.17),(.116,.127),(.168,.111),(.176,.134),(.206,.128),(.213,.111),(.201,.087),(.144,.081),(.113,.084)]
        m.loft([[point(t,r*(1+.028*sin(16*j*tau/48)),j*tau/48) for j in range(48)] for t,r in shape],K,True)
        m.rod(J+ax*.108,J+ax*.129,.084,D,36)
        for t,r in [(.111,.135),(.173,.125),(-.2,.123)]:m.tube([point(t,r,j*tau/36) for j in range(36)],.011,H,8,True)
        for s in [-1,1]:
            m.tube(spline([point(t,s*r,.4 if s>0 else -1.396) for t,r in [(-.14,.14),(-.043,.255),(.043,.263),(.118,.124)]]),.026,K,10)
        for s,arm,wrist in [(-1,[(-.229,-.29,3.956,.104),(-.331,-.422,3.898,.081),(-.383,-.539,3.834,.072),(-.222,-.629,3.979,.058)],(.089,-.591,4.123)),(1,[(.173,-.281,3.983,.094),(.304,-.259,3.867,.084),(.438,-.317,3.816,.072),(.456,-.361,4.008,.057)],(.447,-.486,4.247))]:
            end=V(wrist);tendril(m,arm+[(end.x-.045*s,end.y+.011,end.z-.074,.042),(*wrist,.052)],K,20)
            for j in range(4):
                a=end+V((0,(j-1.5)*.021,0));b=a+V((-.035*s,-.015,.053));c=b+V((-.041*s,.008,.022))
                tendril(m,[(*a,.012),(*b,.011),(*c,.007)],K,8)
        return J+ax*.173
    def fountain():
        f=coll('04.1 ｜ 三女神泉 · 持水罐群像',yard,ref='TF852211982ED · T1CFDBDA87FBC · T18D95F38328F',gap='G01 背部、手势及雕像细部推定')
        m=Mesh();q=random.Random(333)
        m.cyl(0,0,.074,4.07,.203,'ash',128)
        for j in range(52):
            u=tau*j/52
            m.loft([[(r*cos(t),r*sin(t),z) for r,z in [(3.812,.084),(3.812,.327),(4.057,.327),(4.057,.27),(4.091,.257),(4.091,.088)]] for t in [u+.0015+v*(tau/52-.003)/4 for v in range(5)]],'sill',False)
        for r,z,k,w in [(4.065,.281,'rim',.024),(4.055,.321,'wh',.037),(3.826,.315,'pil',.03),(1.77,.646,'pil',.033)]:m.hoop(0,0,z,r,w,k,180)
        m.cyl(0,0,.261,3.827,.027,'water',180)
        m.cyl(0,0,.275,1.744,.362,'pool',132);m.cyl(0,0,.637,1.779,.031,'water',144)
        m.put('分缝石池 · 双层溢流堰',f)
        m=Mesh()
        m.lathe(0,0,[(.717,.66),(.888,.718),(.993,.859),(1.002,1.069),(.976,1.241),(.888,1.394),(.734,1.538),(.455,1.605),(.392,1.677),(.432,1.741)],'urn',112)
        m.lathe(0,0,[(.433,1.683),(.471,1.705),(.462,1.749),(.395,1.76),(.618,2.026),(.636,2.061),(.635,2.117)],'urn',12,False)
        for j in range(12):
            t=tau*j/12;m.rod((.421*cos(t),.421*sin(t),1.753),(.636*cos(t),.636*sin(t),2.059),.017,'bronze')
        m.cyl(0,0,2.104,.68,.065,'lightstone',12)
        for r,z in [(.459,1.721),(.635,2.066),(.666,2.118)]:m.hoop(0,0,z,r,.023,'bronze',60)
        m.put('斑岩球座 · 十二棱束腰',f)
        for ix in range(3):
            u=tau*ix/3-.153
            m=Mesh();src=figure(m,ix)
            m.put('泉像 %d · 披帛与双耳水罐'%(ix+1),f,0,0,0,u)
            m=Mesh()
            for j in range(8):
                p=[]
                for i in range(45):
                    t=i/44;a=j*tau/7+6*t
                    p.append((src.x+.07*t+.029*sin(a)*(j!=0),src.y-.379*(1-(1-t)**4)+.03*cos(a)*(j!=0),src.z-3.25*t**1.64-.085*t))
                m.tube(p,.032 if not j else q.uniform(.004,.013),['rill','spray','foam','rill'][j%4])
            for i in range(85):
                a=q.uniform(-pi,pi);r=q.random()*.26;d=q.uniform(.006,.024)
                m.ball(.295+r*cos(a),-1.02+r*sin(a),q.uniform(.71,1.405),d,d,d*q.uniform(1,2.7),q.choice(['spray','foam','rill']),6)
            m.put('罐口水束与飞沫 %d'%(ix+1),f,0,0,0,u)
        m=Mesh()
        m.lathe(0,0,[(1.837,.288),(1.802,.427),(1.795,.608),(1.777,.661),(1.756,.669)],'rill',144,True)
        for i in range(242):
            a=tau*i/242;d=q.uniform(.004,.022)
            m.tube([(r*cos(a),r*sin(a),z) for r,z in [(1.757,.659),(1.789,.642),(1.805,.591),(1.817,.433),(1.836+q.random()*.082,.282)]],d,q.choice(['spray','spray','foam','rill']),6)
            m.ball(1.838*cos(a),1.838*sin(a),.297,d*2,.044,d,q.choice(['foam','spray']),6)
        for j in range(77):
            a=q.uniform(0,tau);r=q.uniform(1.91,3.8)
            m.tube([(r*cos(a+.003*t),r*sin(a+.003*t),.288) for t in range(q.randrange(5,35))],q.uniform(.002,.009),q.choice(['spray','rill']),5)
        m.put('环瀑 · 飞白 · 波纹',f)


    def greensward():
        c=coll('04.2 ｜ 石铺主轴与草坪桌组',yard,ref='T1CFDBDA87FBC · T8D336D5811B5 · T079230C538B2')
        m=Mesh();q=random.Random(189)
        for j,col in enumerate(['aaaf99','d1d4b9','afb4a1','ccd5bd','adb99e','bfc7a6']):
            mat('path'+str(j),'灰绿自然石','c4cbb9',.76,0,0,('noise',col,5))
        m.box(0,-44.9,.002,5.041,71.111,.043,'ash')
        for first,last,W,n,r,grid in [(-78.6,-44.87,11.89,12,34,True),(-44.87,-41.04,5.05,6,4,True),(-41.04,-37.91,5.05,6,3,True),(-37.91,-9.39,8.235,10,67,False)]:
            m.box(0,(first+last)*.5,.016,W,last-first,.038,'ash')
            d=(last-first)/r;w=W/n
            for j in range(r):
                y=first+(j+.5)*d
                shift=(j%2)*.5 if not grid else 0
                for i in range(n+int(shift>0)):
                    l=max(0,i-shift)*w;u=min(i+1-shift,n)*w
                    m.box(-W/2+(l+u)/2,y,.048,u-l-.021,d-.021,.023+q.random()*.0022,'path'+str(q.randrange(6)))
                if y>=-10.1:continue
                for s in [-1,1]:m.box(s*(W/2+.068),y,.02,.142,d-.009,.089,'sill')
        for s in [-1,1]:
            for start,end in [(-48.22,-44.87),(-78.6,-75.8)]:
                w=3.41
                for j in range(6):
                    for i in range(7):
                        m.box(s*(2.525+(i+.5)*w/7),start+(j+.5)*(end-start)/6,.012,w/7-.009,(end-start)/6-.009,.039,'path4')
            m.box(9.949*s,-60.782,.003,2.16,35.626,.04,'pave')
            for y in [-73.5,-57.69]:
                m.box(7.562*s,y,.009,3.352,1.438,.041,'pave')
                m.tube([(s*6.288,y-.535,.021),(s*6.288,y-.535,.468),(s*6.288,y-.512,.537),(s*6.288,y-.456,.557),(s*6.288,y+.452,.557),(s*6.288,y+.506,.533),(s*6.288,y+.534,.493),(s*6.288,y+.534,.021)],.046,'rim',12)
        m.put('分块石路 · 两种铺法与挡车杆',c,bev=.003)
        m=Mesh()
        for i in range(7):m.box(0,(i-3)*.149,.842,2.574,.141,.089,'honey')
        m.box(0,0,.426,1.99,.087,.12,'metal')
        for s in [-1,1]:
            m.box(s*.924,0,.751,.09,1.106,.095,'rim')
            for t in [-1,1]:
                m.rod((s*.924,-t*.503,.024),(s*.924,t*.47,.803),.063,'rim',4)
                m.rod((s*.924,t*.043,.417),(s*.924,t*.083,.417),.044,'bronze')
            for i in range(7):m.cyl(s*.924,(i-3)*.149,.929,.016,.006,'bronze')
        table=m.mesh('交叉腿长桌')
        for s in [-1,1]:
            for x,y in [(10.47,-19.7),(17.266,-8.97),(14.14,14.25)]:
                link(table,'草坪餐桌',c,s*x,y,0,0,1,.006)
                for t in [-1,1]:link(bench,'餐桌边凳',c,s*x,y+t*.981,0,0,(1.145,.746,.928),.005)

    def patio():
        m=Mesh();m.cyl(0,0,.002,10.31,.069,'sill',96);m.cyl(0,0,.071,10.14,.016,'pave',96)
        m.hoop(0,0,.078,10.08,.057,'wh',96)
        greensward()
        m.box(0,17.88,.002,4.94,15.84,.032,'pave')
        m.box(0,0,.003,101,4.57,.036,'pave')
        m.box(0,28.56,.001,37.66,4.77,.038,'pave')
        for s in [-1,1]:

            m.box(s*2.525,17.9,.023,.163,15.9,.06,'wh')
            m.box(0,s*2.29,.04,100.8,.132,.038,'sill')
            m.box(s*36.82,31.05,.006,38.3,4.02,.039,'con')
            m.box(s*53.6,15.81,.001,4.25,26.62,.042,'con')
            m.box(s*54.34,-10.8,.001,3.48,9.81,.042,'con')
            for i,y in enumerate([-69,-58,-47,-31,-20,-11.7,11.6,21.4]):
                if y>-40:link(lamp,'泉庭 · 六棱灯',yard,s*(4.59 if y<0 else 3.52),y,.042)
            for y in [-71.87,-64.19,-56.57,-48.72]:
                link(lamp,'大道 · 六棱灯',yard,s*6.475,y,.003,0,.993)
            for i,y in enumerate([-27,-21.58,-15.08,-7,7,16.6]):
                link(bench,'广场 · 五板长椅',yard,s*(3.686 if y< -12 else 2.99 if y>12 else 9.21),y,.075 if y< -12 else .01,s*pi/2 if abs(y)>12 else .25*pi*s*(1 if y>0 else -1))

            for xx in [13.1,19,33,44]:
                link(lamp,'横路 · 庭灯',yard,xx*s,3.48,0)
                link(bench,'横路 · 长椅',yard,xx*s,-3.42,0)
        m.put('庭院铺地与缘石',yard)
        fountain()
    patio()
    log('court')

    import numpy as np
    from mathutils import Vector
    WEB=os.getenv('DETAIL_WEB')=='1'
    FAST=os.getenv('DETAIL_FAST')=='1'
    def tri_mesh(name,vertices,indices,materials,slots):
        v=np.ascontiguousarray(vertices,dtype=np.float32).reshape(-1,3)
        f=np.ascontiguousarray(indices,dtype=np.int32).reshape(-1,3)
        m=bpy.data.meshes.new(name)
        for k in slots:m.materials.append(mats[k])
        m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
        m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
        m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype=np.int32))
        m.polygons.foreach_set('material_index',np.ascontiguousarray(materials,dtype=np.int32).ravel())
        m.update(calc_edges=True)
        return m

    # 4.2 | contour-grown allées. The same framework is used bare and in leaf.
    rig42=coll('00 ｜ 环境控制 · 选控制器看自定义属性')
    ctl42=bpy.data.objects.new('环境 · 叶季与湿度',None);rig42.objects.link(ctl42)
    ctl42.empty_display_type='CIRCLE';ctl42.empty_display_size=.08;ctl42.hide_render=True
    ctl42['叶季']=0;ctl42.id_properties_ui('叶季').update(min=0,max=3,description='0 夏叶   1 秋叶   2 冬枝   3 春花')
    ctl42['植被湿度']=0.;ctl42.id_properties_ui('植被湿度').update(min=0.,max=1.,description='额外湿度，雨后光照自动全湿')

    def bind42(thing,prop,expr,field='叶季'):
        d=thing.driver_add(prop).driver
        d.type='SCRIPTED'
        q=d.variables.new();q.name='s';q.type='SINGLE_PROP'
        q.targets[0].id=ctl42;q.targets[0].data_path='["'+field+'"]'
        d.expression=expr
    def show42(obj,expr):
        for field in ['hide_viewport','hide_render']:
            bind42(obj,field,expr)
        return obj
    def init42(k,c,n):
        mat(k,n,c,.76)
    for _k,_c,_n in [('trunk','8b795a','榉木 · 层皮'),('shoot','765d36','越冬枝梢'),('sprig','788e31','嫩梗'),('sakura','ffbed6','浅红花瓣'),('sakura2','ffe4ef','重瓣高光'),('pollen','e89750','蕊心'),('soil42','8b6542','根际腐殖土'),('stem42','678337','花茎'),('clover','58a53e','三叶草'),('clover2','96c955','叶缘'),('ivory','fff9d7','雏菊'),('butter','ffe06b','黄花'),('gold42','efa233','花心'),('bedding','916344','腐叶'),('flakes','b89966','风化皮'),('moss42','98a35c','苔绿')]:
        init42(_k,_c,_n)
    for _k,_cs in [('canopy',['14584f','1c735e','318955','4fa957','72bc5c','a9db6b']),('hedge',['144935','1e693e','368643','54a345','7cb757','a1d36a']),('blade',['2f6a34','428742','5e9f3f','6db441','89c34e','a9cf5b'])]:
        for j,c in enumerate(_cs):init42(_k+str(j),c,'色阶 '+str(j))
    stems42=coll('10.1 ｜ 大枝与须根',nature)
    crowns=coll('10.2 ｜ 四季 · 行道树与前庭',nature,ref='T8D336D5811B5 · T079230C538B2 · TF852211982ED')
    hedges=coll('10.3 ｜ 常绿篱 · 交错新梢',nature)
    flowers42=coll('10.4 ｜ 春季 · 枝头小花',nature,ref='T017149CAD609',gap='花簇与花瓣为推定')
    bits42=coll('10.5 ｜ 庭地与根际',nature)
    floor42=coll('10.6 ｜ 草丛与小花',nature)
    season42=coll('10.7 ｜ 秋冬 · 散落叶片',nature)
    up42=V((0,0,1))
    def radial42(a):
        return V((cos(a),sin(a),0))
    def limb42(m,pts,rads,n,seed,k='trunk',root=False):
        rings=[];u=None
        for i,(p,r) in enumerate(zip(pts,rads)):
            tangent=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
            if u is None:u=tangent.orthogonal().normalized()
            v=tangent.cross(u).normalized();u=v.cross(tangent).normalized()
            g=i/(len(pts)-1);row=[]
            for j in range(n):
                a=j*tau/n
                h=a+.143*sin(3*g+seed)+.048*sin(7*g)
                bulge=.05*sin(h*5+seed)+.044*cos(h*3-.41)+.026*sin(h*8+g)
                if root:bulge+=.013*sin(17*h+seed+g)+.009*sin(31*h+g+seed)+.118*max(0,1-g*1.84)*cos(7*h+seed)
                row.append(tuple(p+(u*cos(a)+v*sin(a))*(r*(1+bulge))))
            rings.append(row)
        m.loft(rings,k,True)
    def arch42(m,p,b,r,t,q,steps,n,rise=0,k='trunk'):
        d=b-p;w=d.orthogonal().normalized();v=w.cross(d.normalized())
        a=w*q.uniform(-.12,.12)+v*q.uniform(-.139,.139)
        pts=[p];rads=[r*1.18]
        for i in range(1,steps):
            u=i/steps
            off=a+(w*q.uniform(-.026,.026)+v*q.uniform(-.023,.023))
            pts.append(p+d*u+sin(u*pi)*(d.length*off+up42*rise))
            rads.append((t+(r-t)*(1-u)**.78)*q.uniform(.944,1.062))
        pts.append(b);rads.append(t)
        limb42(m,pts,rads,n,q.uniform(0,tau),k)
        return pts
    def spray42(name,pads,seed,kind):
        q=np.random.default_rng(seed);hedge=kind=='hedge';avenue=kind=='avenue';far=kind=='far'
        pads=np.asarray(pads)
        ns=10 if hedge else 6 if far else 11 if avenue else 9
        inds=np.repeat(np.arange(len(pads)),ns)
        a=np.tile(np.arange(ns)*2.39996,len(pads))+np.repeat(q.uniform(-.8,.8,len(pads)),ns)
        p=pads[inds,:3];size=pads[inds,3];M=len(p)
        # All terminal shoots start on the wood. A short fan dips or rises from each branchlet.
        dz=q.uniform(-.66,1.08,M) if not hedge else q.uniform(-.43,1.44,M)
        cs=np.cos(a);sn=np.sin(a)
        radial=q.uniform(.42,1.04,M)*size
        tip=p+np.stack((cs*radial,sn*radial,dz*size*.93),1)
        if hedge:
            tip[:,2]=np.maximum(.12,tip[:,2])
        shoot_tips=tip.copy();unit=(tip-p);lens=np.linalg.norm(unit,axis=1)[:,None]
        unit=unit/lens
        side=np.stack((-sn,cs,np.zeros(M)),1)
        front=np.cross(side,unit)
        wid=(.0042 if hedge else .0066)*q.uniform(.74,1.26,(M,1))
        v=[p+wid*(np.cos(a)*side+np.sin(a)*front) for a in [0,2.0944,4.18879]]
        v.extend([tip+(x-p)*.25 for x in v[:3]])
        vertices=np.stack(v,axis=1)
        fi=np.arange(M,dtype=np.int32)[:,None,None]*6+np.array([[0,1,3],[1,4,3],[1,2,4],[2,5,4],[2,0,5],[0,3,5]])[None,:,:]
        twig=tri_mesh(name+' · 当年枝',vertices,fi,np.zeros(M*6),['shoot'])
        twig['末梢']=M
        cnt=15 if hedge else 10 if far else 14
        ii=np.repeat(np.arange(M),cnt);n=len(ii)
        step=np.tile(np.arange(cnt),M)
        h=(step+q.uniform(.17,.88,n))/cnt
        root=p[ii]+(tip[ii]-p[ii])*h[:,None]
        ang=a[ii]+np.where(step%2,1.,-1.)*(1.13-h*.47)+q.normal(0,.205,n)
        pitch=.44*dz[ii]+q.normal(-.049,.308,n)+(.56 if hedge else .12)
        u=np.stack([np.cos(ang)*np.cos(pitch),np.sin(ang)*np.cos(pitch),np.sin(pitch)],1)
        v=np.stack([-np.sin(ang),np.cos(ang),np.zeros(n)],1)
        alpha=q.normal(.0,.39,(n,1))
        v=v*np.cos(alpha)+np.cross(u,v)*np.sin(alpha)
        w=np.cross(u,v)
        L=(.135 if hedge else .233 if avenue else .285 if far else .188)*q.uniform(.786,1.189,(n,1))*(1.05-.184*h[:,None])
        mid=u*L
        wide=v*L*q.uniform(.231 if not hedge else .29,.344 if not hedge else .41,(n,1))
        curve=w*L*q.uniform(.037,.11,(n,1))
        # Blade profile has a folded midrib, rolled edges and curved tip.
        tip=root+mid-curve*.37
        tip[:,2]-=L[:,0]*q.uniform(.02,.254,n)
        nodes=[root];coords=[(0,0)];faces=[]
        profile=[(.23,.68),(.48,1),(.72,.87),(.888,.53)] if hedge else [(.312,.90),(.629,.819)]
        for j,(t,r) in enumerate(profile):
            center=root+mid*t+curve*(.56*sin(t*pi))+(tip-root-mid)*(t**3)
            off=curve*r
            nodes.extend([center+off-wide*r,center,center+off+wide*r])
            coords.extend([(-r,t),(0,t),(r,t)])
            if j==0:faces.extend([[0,1,2],[0,2,3]])
            else:
                a0=1+3*(j-1)
                for x in [a0,a0+1]:faces.extend([[x,x+3,x+4],[x,x+4,x+1]])
        j=len(nodes);nodes.append(tip);coords.append((0,1));faces.extend([[j-3,j,j-2],[j-2,j,j-1]])
        shade=pads[inds,4][ii]+.84*(h-.36)+q.normal(0,.422,n)+.41*dz[ii]
        if hedge:shade=shade+.71*(h-.52)
        tones=np.clip(np.rint(shade),0,5)
        leaves=tri_mesh(name+' · 叶脉',np.stack(nodes,axis=1),np.arange(n,dtype=np.int32)[:,None,None]*(j+1)+np.array(faces)[None,:,:],np.repeat(tones,len(faces)),[('hedge' if hedge else 'canopy')+str(i) for i in range(6)])
        leaves['叶片数']=int(n)
        xyz=leaves.attributes.new('rib42','FLOAT_VECTOR','POINT')
        coord=np.zeros((n,j+1,3),dtype=np.float32);coord[:,:,:2]=coords;coord[:,:,2]=q.random((n,1))
        xyz.data.foreach_set('vector',coord.ravel())
        log(name,n,'leaves',M,'shoots')
        return leaves,twig,shoot_tips
    def make42(kind,seed):
        q=random.Random(seed);U=q.uniform;m=Mesh();pads=[]
        hedge=kind=='hedge';avenue=kind=='avenue';far=kind=='far'
        name={'court':'庭树','avenue':'林荫道','far':'林缘','hedge':'低篱'}[kind]+' %d'%seed
        H=U(10.57,11.36) if avenue else U(9.42,10.52)
        W=U(3.88,4.46) if avenue else U(2.64,3.13)
        if hedge:
            for j in range(11):
                a=j*2.4
                x=radial42(a)*U(.03,.61)
                b=x+radial42(a)*U(.041,.292)+up42*U(.459,1.175)
                stem=arch42(m,x-.046*up42,b,.027,.008,q,5,7,k='shoot')
                for k in range(3,9):
                    vec=radial42(a+U(-1.6,1.6))
                    shoot=stem[k%4+1];p=shoot+vec*U(.064,.242)+up42*U(.079,.202)
                    arch42(m,shoot,p,.007,.003,q,2,4,k='shoot')
                    pads.append([*p,U(.195,.346),.3+p.z*2.47+U(-.71,.53)])
        else:
            fork=U(2.15,2.77) if avenue else U(2.15,2.59)
            base=(.376 if avenue else .282)*U(.95,1.082);phase=U(0,tau)
            def center(z):
                return V((.066*sin(z*1.23)+.103*cos(phase)*z,.038*sin(z*2.14)-.073*sin(phase)*z,z))
            zs=[-.188,-.01,.075,.15,.23,.34,.45,.63,.86,1.16,1.46,1.74,1.93,fork-.062,fork+.187,fork+.467,fork+.65]
            radii=[1.85,1.68,1.536,1.43,1.336,1.236,1.162,1.058,1.024,.99,.956,.95,.979,1.045,1.015,.676,.242]
            limb42(m,[center(z) for z in zs],[r*base for r in radii],16 if far else 88,phase,root=True)
            if not far:
                for j in range(9):
                    a=j*tau/9+U(-.131,.134);d=radial42(a);v=radial42(a+pi*.5)
                    rr=U(.84,1.24)*base*2.62
                    start=center(.782)+d*base*.427
                    steps=[start,center(.446)+d*base*.741,center(.222)+d*base*1.084,d*rr*.622+v*U(-.079,.079)+.075*up42,d*rr*.822+v*.05+.012*up42,d*rr+v*.11-.05*up42]
                    limb42(m,steps,[base*r*U(.919,1.091) for r in (.49,.535,.421,.314,.132,.035)],16,a,root=True)
                    arch42(m,steps[3],steps[3]+radial42(a+.68)*.361-.129*up42,.061,.019,q,5,8)
            # Diverging scaffold branches; each lateral departs from a sampled joint on the leader.
            for j in range(6):
                a=phase+j*2.39996+U(-.242,.242);d=radial42(a);v=radial42(a+pi*.5)
                limbHeight=H-U(.34,1.36) if j>2 else H-U(1.92,3.04)
                radius=W*([.76,.86,.69,.35,.47,.089][j])
                src=center(fork+U(-.31,.26))
                apex=d*radius+v*U(-.42,.49)+up42*limbHeight
                post=arch42(m,src,apex,base*U(.432,.672),.038,q,11,11 if far else 23,U(-.56,.64))
                for k in range(4 if far else 6):
                    t=[3,4,6,7,9,11][k];orig=post[t]
                    az=a+(-1 if k%2 else 1)*U(.382,1.162)
                    level=max(4.11 if avenue else 3.04,min(H-.23,orig.z+U(.06,1.878)))
                    radius=W*U(.839,1.161)*max(.176,(1-(max(0,level/H-.5)*1.865)**2)**.59)
                    desc=V((cos(az)*radius,sin(az)*radius,level))
                    arm=arch42(m,orig,desc,.054+(1-k/6)*.043,.017,q,6,10 if not far else 6,U(-.429,.293))
                    for ix in range(4 if far else 7):
                        side=radial42(az+(-1 if ix%2 else 1)*U(.278,1.552))
                        twig=arm[2+ix%5]
                        angle=side*U(.33,1.05)
                        tip=twig+angle+up42*U(-.34,1.11)
                        twig2=arch42(m,twig,tip,.018,.005,q,3,5,U(-.09,.09),'shoot')
                        for k2 in range(1 if far else 2):
                            end=tip if not k2 else twig2[2]+radial42(az+U(-2,2))*.42+up42*U(-.48,.47)
                            if k2:m.rod(twig2[2],end,.011,'shoot',5,.005)
                            tone=1.33+2.05*max(0,(end.z-3)/(H-2))+.56*hypot(end.x,end.y)/W+U(-.879,.581)
                            pads.append([*end,(.803 if avenue or far else .625)*U(.705,1.103),tone])
        le,sp,ex=spray42(name,pads,seed+369,kind)
        return m.mesh(name+' · 主干'),le,sp,ex

    def blooms42(coords,seed):
        # Five bilobed petals about an inclined flower axis. Small corymbs share a branch tip.
        rr=np.random.default_rng(seed)
        p=np.repeat(coords[rr.random(len(coords))<.51],4,axis=0)
        start=p.copy();p=p+rr.normal(0,.032,p.shape)
        n=len(p);ang=rr.uniform(-pi,pi,(n,1));b=rr.uniform(-.601,1.3,(n,1))
        u=np.hstack((np.cos(ang),np.sin(ang),np.zeros_like(b)))
        v=np.hstack((-np.sin(ang)*np.sin(b),np.cos(ang)*np.sin(b),np.cos(b)))
        w=np.cross(u,v);r=rr.uniform(.028,.058,(n,1));off=rr.uniform(-1,1,(n,1))
        pts=[p];faces=[];idx=[]
        for ix in range(5):
            a=off+tau*ix/5;g=(u*np.cos(a)+v*np.sin(a))*r;h=(v*np.cos(a)-u*np.sin(a))*r
            x=len(pts)
            for t,z,bend in [(.69,-.41,.18),(1.,-.19,.32),(.915,0,.28),(1.,.217,.32),(.69,.402,.18)]:
                pts.append(p+g*t+h*z+w*bend*r)
            for j in range(4):faces.append([0,x+j,x+j+1]);idx.append(ix%2)
        x=len(pts)
        for i in range(6):pts.append(p+(u*cos(i*tau/6)+v*sin(i*tau/6))*.247*r+w*.085*r)
        pts.append(p+w*.253*r)
        for i in range(6):faces.append([x+i,x+(i+1)%6,x+6]);idx.append(2)
        z=len(pts)
        for x0 in [start,p]:
            for ix in range(3):pts.append(x0+(u*cos(ix*tau/3)+v*sin(ix*tau/3))*.00167)
        for ix in range(3):
            a1=z+ix;b1=z+(ix+1)%3
            faces.extend([[a1,b1,a1+3],[a1+3,b1,b1+3]]);idx.extend([3,3])
        me=tri_mesh('春 · 五瓣花穗',np.stack(pts,1),np.arange(n,dtype=np.int32)[:,None,None]*len(pts)+np.asarray(faces)[None,:,:],np.tile(idx,n),['sakura','sakura2','pollen','sprig'])
        me['花数']=n
        return me
    def greenery42():
        cache={};counts={};trees=[];nleaf=nflower=0
        def plant(x,y,h,kind):
            nonlocal nleaf,nflower
            ix=counts.get(kind,0);counts[kind]=ix+1
            n={'avenue':5,'court':3,'hedge':3,'far':2}[kind];j=ix%n
            key=kind,j
            seed={'avenue':435,'court':822,'hedge':79,'far':62}[kind]+j*19
            if key not in cache:
                trunk,le,sp,tips=make42(kind,seed)
                flower=blooms42(tips,seed) if kind=='avenue' else None
                cache[key]=trunk,le,sp,flower
            m,le,sp,flower=cache[key]
            ang=rng.random()*tau
            sc=(h,h,h*rng.uniform(.945,1.046))
            if kind=='avenue':
                sc=h*.975,h*.935,h*.921
                trees.append((x,y,h))
            elif kind=='court':
                sc=h*1.116,h*1.10,h*.936
                trees.append((x,y,h))
            elif kind=='hedge':
                ang=rng.choice([0,pi])+rng.uniform(-.22,.22)
                sc=(1.08*h,1.317*h,h*rng.uniform(.877,1.043))
            c=hedges if kind=='hedge' else stems42
            args=(x,y,-.024,ang,sc)
            link(m,m.name,c,*args)
            link(sp,sp.name,c,*args)
            obj=link(le,le.name,hedges if kind=='hedge' else crowns,*args)
            nleaf+=le['叶片数']
            if kind!='hedge':show42(obj,'s==2')
            if flower:
                show42(link(flower,'四月 · 花穗',flowers42,*args),'s!=3')
                nflower+=flower['花数']
        for side in [-1,1]:
            for x,y,h in [(10.75,20.1,.95),(15.2,8.1,.91),(11.7,-14,.94),(35,17.53,1.08),(42,13.43,.92),(39,-8.11,1.02),(46,-10,.8),(43,21,1.2)]:
                plant(x*side,y,h,'court')
            for y in [-46.15,-53.32,-60.41,-67.69,-74.84]:plant(side*7.51,y,1.203+rng.random()*.093,'avenue')
            for lo,hi,count in [(-76.5,-75.28,2),(-71.85,-59.29,8),(-56.064,-44.89,8)]:
                for j in range(count):
                    y=lo+(hi-lo)*j/(count-1)
                    plant(side*(12.013+rng.uniform(-.045,.085)),y,rng.uniform(.764,.862),'hedge')
            for x in range(13,53,2):plant(side*x,-79.106,.934,'hedge')
            for x in range(16,53,6):plant(x*side,-76.762+rng.uniform(-1.93,1.93),rng.uniform(.854,1.185),'far')
            for j in range(7):plant(side*rng.uniform(17.8,24.6),-72.041+j*4.714,rng.uniform(.674,1.05),'far')
            for j in range(7):plant(side*rng.uniform(35.8,43.2),-70.11+j*5.34,rng.uniform(.92,1.39),'far')
        S['42 · 叶片']=nleaf;S['42 · 春花']=nflower
        S['42 · 乔木与绿篱']=json.dumps(counts,sort_keys=True)
        log('Placement',counts,nleaf,nflower)
        globals()["campus_plant"]=plant
        return trees
    trees42=greenery42()
    def falling42():
        q=random.Random(1515);leaf=Mesh()
        for i in range(489):
            x=q.choice([-1,1])*q.uniform(4.245,5.86)*(1 if i%6 else .42)
            y=q.uniform(-77.72,-45.22)
            p=V((x,y,.0641));a=q.uniform(0,6.28);r=q.uniform(.04,.094);d=radial42(a)*r;v=radial42(a+pi/2)*r
            k=q.choice(['bedding','flakes','wood','bedding'])
            pts=leaf.verts([p+d*u+v*l+up42*w*r for u,l,w in [(-1,0,0),(-.26,-.44,.097),(.41,-.364,.205),(1,0,.146),(.42,.324,.091),(-.24,.43,.148),(0,0,.055)]])
            for j in range(6):leaf.face([pts[j],pts[(j+1)%6],pts[6]],k)
        show42(leaf.put('凋叶 · 路缘',season42),'s==0 or s==3')
    falling42()



    land=Mesh();land.box(0,54,-1.1,807,774,1.097,'field')
    land.box(0,0,-1.33,5300,5300,.2,'mead')
    land.put('校园草地 · 外缘未定 G09',ext)



    log('botany')








    def gates():
        m=Mesh()
        m.box(0,-89.5,.001,643,9.71,.057,'road')
        m.box(0,-83.65,.001,643,2.01,.082,'pave')
        m.box(0,-95.4,.001,643,2.07,.082,'pave')
        m.box(0,-79.4,.005,13.66,6.36,.037,'pave')
        for i in range(-5,6):m.box(0,-89.5+i*.863,.059,5.21,.42,.016,'wh')
        for i in range(-14,15):
            if i:m.box(i*8,-89.5,.059,3.6,.134,.016,'wh')
        for s in [-1,1]:
            m.box(0,-89.5+s*4.17,.059,246,.122,.016,'wh')
            # 双侧斜收的门墙，入口让出一段浅色石坪
            m.box(s*63.15,-81.86,0,104.2,.66,.355,'sill')
            m.box(s*63.15,-81.86,.355,104.2,.515,2.119,'br2')
            m.box(s*63.15,-81.86,2.47,104.2,.67,.133,'pil')
            for i in range(18):
                x=s*(11.16+i*6.075)
                w=.87 if i else 1.04
                m.box(x,-81.86,0,w+.16,w+.16,.37,'sill')
                m.box(x,-81.86,.365,w,w,2.48,'br2')
                m.box(x,-81.86,2.836,w+.101,w+.101,.189,'pil')
                if i>1:
                    m.box(x-s*3.03,-81.86,2.918,6.04,.13,.068,'metal')
                    for j in range(19):m.cyl(x-s*(.29*j+.461),-81.86,2.577,.028,.343,'metal',6)
            for z,w,h,k in [(0,.593,.363,'sill'),(.36,.469,2.115,'br2'),(2.472,.566,.132,'pil')]:
                m.box(s*9.39,-81.099,z,3.874,w,h,k,-s*.411)

            for i in range(5):link(lamp,'路侧灯',gate,s*(16+19*i),-83.28,.083)
        m.put('正门围墙 · 沥青路与斑马线 G04',gate)
        m=Mesh()
        for s in [-1,1]:
            x=s*7.6
            for z,w,h,k in [(0,1.56,.48,'sill'),(.48,1.316,3.79,'br2'),(4.24,1.56,.18,'pil'),(4.42,1.38,.23,'ash'),(4.65,1.57,.13,'pil')]:
                m.box(x,0,z,w,w,h,k)
            m.rectroof(x,0,4.78,1.28,1.28,.319,.358,.358,'sill')
            m.box(x,0,5.08,.67,.67,.12,'metal')
            m.box(x,0,5.19,.54,.54,.84,'lamp')
            for i in [-1,1]:
                for j in [-1,1]:m.box(x+.263*i,.263*j,5.18,.052,.05,.87,'metal')
            m.rectroof(x,0,6.019,.857,.857,.282,.314,.314,'metal')
            m.ball(x,0,6.477,.039,.039,.104,'metal')
            m.box(x,-.672,1.01,.587,.07,2.81,'gold')
            m.box(x,-.712,1.052,.531,.047,2.72,'metal')
            for dz in [1.16,3.652]:m.ball(x,-.756,dz,.033,.024,.033,'gold')
            for z,w,h,k in [(.36,1.501,.08,'pil'),(4.319,1.492,.091,'sill'),(4.576,1.553,.067,'pil'),(4.803,1.447,.061,'sill'),(5.116,.78,.053,'metal'),(5.207,.59,.052,'metal'),(6.004,.624,.055,'metal')]:m.box(x,0,z,w,w,h,k)
            m.rectroof(x,0,6.036,.699,.699,.482,.337,.337,'metal')
            m.box(x,-.742,1.116,.486,.018,2.545,'bronze')
            m.box(x,-.753,1.135,.451,.016,2.502,'metal')
        tag(m.put('正门 · 灯柱、灰岩柱冠与竖牌',gate,0,-80.312,bev=.011),'T9E64684733D3 · TBB1CA54252EB')
        m=Mesh();mat('rail','拉丝钢轨','818592',.241,.77)
        for yy in [.943,1.231]:
            m.box(0,yy,.067,27.21,.102,.032,'rim')
            m.box(0,yy,.091,27.203,.048,.022,'rail')
        for s in [-1,1]:
            for h in [.201,1.673,1.839]:m.box(s*9.817,.943,h,6.771,.096,.1,'metal')
            for i in range(33):
                xx=s*(6.511+.208*i)
                m.box(xx,.943,.251,.034,.047,1.616,'metal')
            for i in range(4):
                xx=s*(6.49+2.222*i)
                m.box(xx,.943,.211,.092,.137,1.73,'metal')
                for yy in [.943,1.231]:
                    m.rod((xx,yy-.044,.21),(xx,yy+.044,.21),.105,'metal',24)
                    m.rod((xx,yy-.053,.21),(xx,yy+.05,.21),.049,'rail',20)
                m.box(xx,1.095,.218,.246,.488,.117,'metal')
            m.rod((s*6.49,.943,1.864),(s*5.807,.943,.364),.06,'metal',8)
            m.box(6.14*s,.943,.284,.763,.115,.102,'metal')
            m.box(5.78*s,.943,.263,.092,.127,.455,'metal')
            m.box(s*6.487,.75,1.221,.089,.298,.088,'rail')
            m.box(s*6.487,.75,.836,.089,.298,.088,'rail')
            m.rod((s*6.487,.601,.856),(s*6.487,.601,1.286),.034,'rail',12)
            m.box(0,0,.069,14.25,1.85,.017,'sill') if s>0 else None
        m.put('双轨伸缩门 · 斜撑、导轮与拉手',gate,0,-80.312,bev=.005)
        m=Mesh();mat('walk','红褐人行砖','a86659',.78,0,0,('pave','c78c73','ecd9bc',.432,.209,.006))
        m.box(0,-84.135,.079,31.1,1.021,.017,'walk')
        m.box(0,-81.547,.048,21.853,4.19,.037,'sill')
        m.put('正门 · 红砖与石铺过渡带',gate)

        m=Mesh()
        for s in [-1,1]:
            x=16*s
            m.box(x,-96.68,.074,11,.48,2.69,'br2')
            for hh in [.1,2.72]:m.box(x,-96.68,hh,11.55,.67,.24,'sill')
            m.box(10.47*s,-96.68,0,1.19,1.19,3.66,'br2')
            m.box(10.47*s,-96.68,3.61,1.33,1.31,.21,'pil')
            for i in range(13):m.box(s*(8.63+i*.32),-97.49,.16,.081,.081,2.17,'metal')
            for h in [.13,2.206]:m.box(s*10.52,-97.49,h,4.09,.143,.13,'metal')
        m.box(0,-157.8,.01,21.1,122.98,.044,'road')

        for i in range(8):
            for s in [-1,1]:
                link(lamp,'宿舍道灯',res,s*9.46,-105-i*14.7,.062)
                m.box(s*10.54,-157,.028,.23,120,.111,'pil')
        m.put('宿舍入口及中路',res)
    gates()
















































































    for c in [core,tower,arcade,yard,wings,gate,ext,nature,cams]:
        c.color_tag=('COLOR_04' if c==nature else 'COLOR_05')
    for p in bpy.data.screens:
        for a in p.areas:
            if a.type=='OUTLINER' and a.spaces.active.display_mode=='VIEW_LAYER':
                a.spaces.active.show_restrict_column_viewport=True
                a.spaces.active.show_restrict_column_render=True
            if a.type=='TEXT_EDITOR':
                a.spaces.active.show_word_wrap=True
    assert len(galleryPts)==40 and max(hypot(x+u,y-v) for (x,y),(u,v) in zip(galleryPts,reversed(galleryPts)))<1e-5
    # Kiln-fired veneer, modeled individual quoin blocks with tooled margins.
    for typ,palette in {'brick':['cf906a','d59a6f','dfaa7b','dca078','d1916b','cf996f','dfa77c','dca275'],'br2':['9b493e','b1533d','b65745','ba674b','a14e3c','b4614b','ae523f','a75643']}.items():
        for j,tint in enumerate(palette):
            key='clay'+str(typ=='brick')+str(j)
            mat(key,'釉面烧砖 · %02d'%j,tint,.79)
            ntm=mats[key].node_tree;N=ntm.nodes.new;L=ntm.links.new;p=ntm.nodes['Principled BSDF']
            xyz=N('ShaderNodeNewGeometry');xyz.location=(-1260,220)
            n=N('ShaderNodeTexNoise');n.location=(-1020,260);n.inputs['Scale'].default_value=23;n.inputs['Detail'].default_value=3.75
            L(xyz.outputs['Position'],n.inputs[0])
            r=N('ShaderNodeValToRGB');r.location=(-731,300)
            for ni,fac in enumerate([.79,1.18]):r.color_ramp.elements[ni].color=tuple(c*fac for c in srgb(tint)[:3])+(1.,)
            L(n.outputs[0],r.inputs[0]);L(r.outputs[0],p.inputs['Base Color'])
            bump=N('ShaderNodeBump');bump.location=(-286,-72);bump.inputs['Strength'].default_value=.43;bump.inputs['Distance'].default_value=.0075
            L(n.outputs[0],bump.inputs['Height']);L(bump.outputs[0],p.inputs['Normal'])
    def brickwork():
        if WEB:return
        rnd=np.random.default_rng(982)
        cache={};used=0
        for obj in list(S.objects):
            if obj.type!='MESH' or obj.users_collection[0].name.startswith(('10','15','16','17','18','19','20')) or obj.users_collection[0]==nature:continue
            mesh=obj.data
            slots={j:('brick' if slot==mats['brick'] else 'br2') for j,slot in enumerate(mesh.materials) if slot in (mats['brick'],mats['br2'])}
            if not slots:continue
            if mesh not in cache:
                verts=[];tints=[];num=0
                for f in mesh.polygons:
                    if f.material_index not in slots or len(f.vertices)!=4 or abs(f.normal.z)>.001:continue
                    k=slots[f.material_index]
                    u=V((-f.normal.y,f.normal.x,0));n=f.normal;ofs=f.center.dot(n)
                    vs=[mesh.vertices[i].co for i in f.vertices]
                    x0=min(v.dot(u) for v in vs);x1=max(v.dot(u) for v in vs)
                    z0=min(v.z for v in vs);z1=max(v.z for v in vs)
                    w=x1-x0;h=z1-z0
                    if w<.465 or h<.21 or f.area<w*h*.9999:continue
                    # Thin applied wall panels only need one face. Backing behind the modular facade is entirely concealed.
                    if mesh.name.startswith('模数窗墙') and n.y>-.999:continue
                    if k=='brick' and h>18 and w>14:continue
                    if k=='brick' and h>18 and abs(n.y)>.9 and w>11:continue
                    if k=='brick' and h>18 and w>7:continue
                    if h>6 and k=='br2' and w>14:continue
                    if obj.users_collection[0].name.startswith('11'):continue
                    if k=='brick' and (max(abs(obj.location.x),abs(obj.location.y))>90 or w>60):continue
                    if k=='br2' and (h>11 or abs(obj.location.y)>110 or w>122):continue
                    # Local coordinates of half-bond courses
                    pw,ph=(.401,.17) if k=='brick' else (.39,.149)
                    nz=round(h/ph);ph=h/nz
                    nx=int(w/pw)+3
                    row,col=np.mgrid[0:nz,0:nx].reshape(2,-1)
                    lo=(col-.5*(row%2))*pw+x0
                    hi=np.minimum(x1,lo+pw);lo=np.maximum(x0,lo)
                    ok=hi-lo>.048
                    lo=lo[ok]+.0046;hi=hi[ok]-.0046
                    base=z0+row[ok]*ph+.0048
                    top=base+ph-.0096
                    count=len(lo);num+=count
                    def layer(inset,depth):
                        U=np.stack([lo+inset,hi-inset,hi-inset,lo+inset],1)
                        VZ=np.stack([base+inset,base+inset,top-inset,top-inset],1)
                        return (U[:,:,None]*np.array(u)[None,None,:]+VZ[:,:,None]*np.array([0,0,1])[None,None,:]+np.array(n)[None,None,:]*(ofs+depth))
                    d=rnd.uniform(.012,.0185,(count,1,1))
                    verts.append(np.concatenate([layer(0,-.002),layer(.0002,d-.004),layer(.0044,d)],1))
                    tints.append(rnd.integers(0,8,count)+(0 if k=='brick' else 8))
                if num:
                    v=np.concatenate(verts)
                    quads=[[8,9,10,11],[3,2,1,0]]+[[i+j,i+(j+1)%4,i+(j+1)%4+4,i+j+4] for i in (0,4) for j in range(4)]
                    f=np.asarray(quads,dtype=np.int32)[None,:,:]+12*np.arange(num,dtype=np.int32)[:,None,None]
                    m=bpy.data.meshes.new('逐皮砌筑 · '+mesh.name)
                    for kind in ('True','False'):
                        for i in range(8):m.materials.append(mats['clay'+kind+str(i)])
                    m.vertices.add(v.size//3);m.vertices.foreach_set('co',v.astype(np.float32).ravel())
                    m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
                    m.polygons.add(f.size//4);m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32))
                    m.polygons.foreach_set('material_index',np.repeat(np.concatenate(tints),len(quads)).astype(np.int32))
                    m.update(calc_edges=True);m['砖数']=num
                    cache[mesh]=m
                else:cache[mesh]=None
            if cache[mesh]:
                m=cache[mesh];used+=m['砖数']
                link(m,'砌体 · '+obj.name,obj.users_collection[0],*obj.location,obj.rotation_euler.z,obj.scale)
        log('BRICKS',used,'UNIQUE',sum(m['砖数'] for m in cache.values() if m))
        S['砌体总数 • 含复用']=used
    brickwork()
    def meadows42():
        q=random.Random(8041);U=q.uniform;R=q.randrange
        def grass(id):
            rr=np.random.default_rng(256+id)
            n=1888;loc=rr.uniform(-.487,.487,(n,3));loc[:,2]=-.006
            ht=rr.uniform(.025,.075,(n,1))*(1+.248*np.sin(loc[:,:1]*11+np.sin(loc[:,1:2]*8))+.135*np.cos(9*loc[:,1:2]))
            base=np.repeat(loc,4,axis=0);n*=4
            yaw=rr.uniform(0,tau,(n,1))
            D=np.hstack((np.cos(yaw),np.sin(yaw),np.zeros((n,1))))
            wid=np.hstack((-np.sin(yaw),np.cos(yaw),np.zeros((n,1))))*rr.uniform(.00286,.00586,(n,1))
            H=np.repeat(ht,4,axis=0)*rr.uniform(.61,1.412,(n,1))
            U=H*np.array([[0.,0.,1.]])
            base+=D*rr.uniform(.0,.009,(n,1))
            bend=D*H*rr.uniform(.16,1.214,(n,1))
            mid=base+U*.541+bend*.176;top=base+U*.862+bend*.62
            rows=[base-wid,base+wid,mid-wid*.749,mid+wid*.749,top-wid*.337,top+wid*.337,base+U+bend]
            fi=np.arange(n,dtype=np.int32)[:,None,None]*7+np.array([[0,1,2],[2,1,3],[2,3,4],[4,3,5],[4,5,6]])[None,:,:]
            tone=rr.integers(0,4,(n,1))
            return tri_mesh('草丛 %d · 四叶分蘖'%id,np.stack(rows,axis=1),fi,tone+np.array([0,0,1,1,2]),['blade'+str(i) for i in range(6)])
        patches=[grass(j) for j in range(5)]
        cnt=0
        def strip(x0,x1,y0,y1,sign):
            nonlocal cnt
            nx=max(1,round((x1-x0)/1.59));ny=max(1,round((y1-y0)/1.58))
            w=(x1-x0)/nx;d=(y1-y0)/ny
            for i in range(nx):
                for j in range(ny):
                    x=x0+(i+.5)*w;y=y0+(j+.5)*d
                    if y>-43 and (hypot(x-w*.5,y+d*.5)<10.38 or hypot(x+w*.5,y-d*.5+12)>24.98):continue
                    mode=R(4)
                    s=(d,w) if mode%2 else (w,d)
                    link(q.choice(patches),'草丘 %03d'%cnt,floor42,sign*x,y,0,mode*pi/2,(s[0],s[1],U(.829,1.204)))
                    cnt+=1
        for s in [-1,1]:
            for a,b in [(-77.88,-74.27),(-72.72,-58.468),(-56.921,-45.18)]:strip(6.118,8.83,a,b,s)
            strip(4.287,21.48,-35.174,-2.449,s)
            strip(10.741,20.196,2.49,24.994,s)
            strip(2.676,10.734,10.421,24.89,s)
        log('blade patches',cnt)
        S['42 · 草叶']=cnt*1888*4
        def daisy(m,p,R,petals,d):
            u=d.orthogonal().normalized();v=d.cross(u);w=up42
            k='butter' if q.random()<.198 else 'ivory'
            for j in range(petals):
                a=tau*j/petals
                G=R*(u*cos(a)+v*sin(a))*U(.91,1.114);B=R*(-u*sin(a)+v*cos(a))
                pts=m.verts([p+G*x+B*y+d*z*R for x,y,z in [(0,0,0),(.661,-.229,.163),(.92,-.136,.212),(1,.026,.255),(.903,.186,.212),(.574,.213,.163),(.53,0,.013)]])
                for l in range(6):m.face([pts[l],pts[(l+1)%6],pts[6]],k,True)
            m.ball(*tuple(p+d*(.081*R)),R*.362,R*.362,R*.196,'gold42',7)
        def flora(i):
            m=Mesh()
            for j in range(R(22,39)):
                a=U(0,tau);r=U(0,.236);pos=radial42(a)*r
                length=U(.041,.095);dir=radial42(U(0,tau))
                p=pos+up42*length+dir*length*.325
                m.rod(pos-up42*.005,p,.0016,'stem42',4,.0012)
                for k in range(3):
                    angle=a+tau*k/3
                    G=radial42(angle)*U(.015,.036);B=radial42(angle+pi/2)*G.length
                    pts=m.verts([p+G*x+B*y+up42*z*G.length for x,y,z in [(0,0,0),(.48,-.489,.292),(.885,-.427,.342),(1,-.157,.368),(.944,.0,.311),(1,.191,.335),(.867,.427,.363),(.48,.45,.292),(.51,0,.054)]])
                    for l in range(8):m.face([pts[l],pts[(l+1)%8],pts[8]],'clover2' if l in [1,6] else 'clover',True)
            for j in range(R(3,10)):
                base=radial42(U(0,tau))*U(.0,.162);tilt=radial42(U(0,tau))
                height=U(.086,.174);stem=base+up42*height+tilt*height*.314
                m.tube([base-up42*.012,base.lerp(stem,.6)-tilt*.009,stem],.00129,'stem42',5)
                daisy(m,stem,U(.013,.027),R(9,14),(up42+tilt*U(.195,1.031)).normalized())
            return m.mesh('白花与酢浆草 %02d'%i)
        wild=[flora(i) for i in range(8)]
        positions=[(6.533,-17.497),(6.782,-17.527),(6.91,-17.146),(7.064,-17.234),(6.792,-75.312),(6.528,-75.19),(6.62,-74.7),(7.877,-75.34)]
        for s in [-1,1]:
            for i in range(121):
                x=U(4.628,16.83);y=U(-30,-4.348)
                if hypot(x,y)>10.74 and hypot(x,y+12)<22.6:positions.append((x*s,y))
            for i in range(46):
                y=U(-77.48,-45.48)
                if min(abs(y+73.5),abs(y+57.69))>1.036:positions.append((s*U(6.424,8.57),y))
        for x,y in positions:
            obj=show42(link(q.choice(wild),'林间花丛',floor42,x,y,0,U(0,tau),U(.784,1.249)),'s==2')
            obj['花丛']=True
        m=Mesh()
        for x,y,h in trees42:
            if y> -42 and abs(x)>18:continue
            p=V((x,y,0))
            ri=U(.61,.754)*h
            # Low, scalloped bed with exposed earth in the hollows between root buttresses
            rings=[]
            for r,z in [(.02,.107),(.52,.079),(.79,.034),(1.,-.018)]:
                ring=[]
                for i in range(56):
                    a=i*tau/56
                    ring.append(tuple(p+radial42(a)*ri*r*(1+.122*cos(a*8+y)+.108*sin(5*a+x))+up42*(z+U(-.012,.013))))
                rings.append(ring)
            for aa,bb in zip(rings,rings[1:]):m.bridge(m.verts(bb),m.verts(aa),'soil42',True)
            for i in range(112):
                a=U(0,tau);d=radial42(a);f=U(.626,1.094);r=ri*f;b=U(.008,.041)
                loc=p+d*r;loc.z=max(-.003,.065-(f-.612)*.192)
                m.ball(*tuple(loc),b,b*.698,b*.422,q.choice(['soil42','flakes','moss42','bedding']),6)
        m.put('林床 · 砾屑与裸土',bits42)
    meadows42()


    inscription=[[[(253,352),(752,352),(752,71),(253,71)],[(253,426),(253,697),(752,697),(752,426)],[(176,772),(176,-69),(253,-69),(253,-4),(752,-4),(752,-64),(832,-64),(832,772)]],[[(460,839),(460,629),(65,629),(65,553),(413,553),(339,427),(247,312),(143,214),(31,140),(45,127),(60,110),(73,94),(85,78),(192,154),(293,250),(383,363),(460,489),(460,183),(264,183),(264,107),(460,107),(460,-80),(539,-80),(539,107),(730,107),(730,183),(539,183),(539,488),(615,363),(704,250),(806,154),(915,80),(927,97),(942,115),(957,132),(972,146),(857,218),(751,314),(659,428),(585,553),(937,553),(937,629),(539,629),(539,839)]],[[(882,607),(828,641),(817,638),(802,635),(784,634),(759,633),(535,633),(535,726),(535,742),(536,760),(538,779),(541,801),(445,801),(447,779),(449,760),(450,742),(450,726),(450,633),(229,633),(204,633),(180,634),(158,635),(136,637),(138,619),(139,598),(139,578),(139,560),(139,522),(139,471),(139,420),(139,384),(139,369),(138,352),(137,335),(136,320),(223,320),(221,334),(220,349),(219,365),(219,380),(219,415),(219,465),(219,518),(219,559),(778,559),(767,489),(747,413),(719,336),(683,267),(629,200),(562,143),(488,98),(412,66),(387,57),(361,49),(334,43),(308,38),(373,-37),(502,10),(612,74),(701,154),(769,246),(806,322),(834,402),(854,480),(867,547),(870,562),(874,578),(878,594)]],[[(458,159),(508,107),(558,52),(603,-1),(638,-45),(711,13),(676,54),(633,101),(586,150),(540,197),(656,297),(757,403),(840,508),(904,603),(909,610),(915,618),(922,626),(929,634),(866,685),(854,682),(839,679),(821,678),(801,677),(673,677),(485,677),(306,677),(205,677),(178,678),(151,680),(126,682),(103,685),(103,595),(122,597),(147,599),(175,600),(205,601),(309,601),(487,601),(672,601),(793,601),(744,524),(673,435),(585,342),(481,254),(428,300),(376,344),(329,381),(294,408),(229,356),(279,318),(341,266),(404,210)]],[[(528,653),(821,653),(821,548),(528,548)],[(528,376),(528,485),(821,485),(821,376)],[(897,287),(866,260),(830,231),(791,202),(753,175),(736,206),(721,240),(708,274),(696,310),(893,310),(893,720),(710,720),(710,839),(636,839),(636,720),(457,720),(457,13),(379,-1),(398,-71),(470,-56),(551,-39),(636,-21),(722,-2),(716,64),(528,27),(528,310),(630,310),(675,181),(737,71),(819,-17),(922,-80),(932,-64),(945,-46),(959,-30),(972,-16),(918,9),(868,42),(825,81),(786,126),(827,152),(870,182),(911,213),(950,246)],[(178,840),(170,791),(161,740),(151,688),(141,634),(41,634),(41,564),(127,564),(108,472),(89,384),(70,304),(52,234),(114,199),(125,242),(148,224),(172,205),(196,185),(219,165),(183,105),(143,54),(98,13),(48,-20),(61,-33),(73,-49),(85,-66),(94,-81),(147,-44),(194,1),(237,53),(274,114),(301,87),(325,61),(346,37),(364,14),(412,75),(391,100),(366,127),(338,155),(307,184),(338,275),(362,379),(380,497),(391,629),(347,636),(334,634),(212,634),(250,832)],[(197,564),(317,564),(307,470),(292,383),(272,305),(249,234),(222,256),(196,276),(169,296),(143,315),(156,374),(170,436),(184,500)]],[[(337,88),(337,58),(335,27),(333,-3),(330,-30),(427,-30),(424,-2),(422,30),(421,61),(421,88),(420,418),(513,386),(617,346),(721,302),(813,257),(847,342),(755,385),(644,429),(528,472),(420,507),(420,670),(421,695),(422,722),(425,749),(427,774),(329,774),(333,749),(335,721),(337,694),(337,670),(337,552),(337,368),(337,191)]],[[(222,32),(280,-18),(292,-11),(303,-6),(313,-3),(322,0),(500,64),(659,145),(796,243),(907,357),(862,427),(751,313),(614,214),(464,137),(315,86),(315,183),(315,353),(315,532),(315,653),(316,676),(317,700),(319,723),(322,744),(223,744),(226,725),(229,701),(231,675),(232,653),(232,532),(232,355),(232,183),(232,81),(231,67),(230,55),(227,44)]],[[(102,433),(102,335),(129,337),(162,339),(200,340),(241,340),(348,340),(516,340),(683,340),(790,340),(823,339),(853,338),(878,336),(897,335),(897,433),(878,431),(854,430),(824,428),(789,428),(683,428),(515,428),(347,428),(241,428),(200,428),(162,430),(128,431)]],[[(178,651),(178,561),(202,562),(226,563),(251,564),(277,564),(358,564),(491,564),(624,564),(705,564),(730,564),(756,563),(781,562),(804,561),(804,651),(782,649),(758,648),(732,647),(705,647),(625,647),(496,647),(363,647),(277,647),(252,647),(227,648),(202,650)],[(92,156),(92,60),(118,62),(144,63),(170,64),(197,65),(307,65),(496,65),(686,65),(796,65),(817,65),(840,64),(864,62),(887,60),(887,156),(865,154),(842,152),(819,151),(796,151),(686,151),(496,151),(307,151),(197,151),(170,152),(144,153),(118,154)]],[[(227,733),(170,672),(233,626),(304,568),(369,511),(419,463),(482,526),(429,575),(360,633),(289,689)],[(141,63),(194,-19),(311,9),(415,46),(507,90),(587,136),(694,214),(786,303),(863,397),(923,492),(875,577),(820,481),(744,383),(650,290),(541,209),(463,165),(371,124),(264,88)]],[[(765,800),(712,777),(733,745),(755,709),(776,672),(793,639),(847,663),(829,697),(808,733),(785,769)],[(875,840),(822,817),(844,786),(866,751),(887,714),(905,680),(958,704),(941,736),(920,772),(896,808)],[(496,752),(404,783),(398,762),(390,740),(381,719),(373,703),(330,627),(264,539),(174,449),(58,365),(128,314),(206,371),(273,432),(332,496),(382,560),(719,560),(697,486),(661,404),(615,322),(560,248),(485,171),(395,103),(287,44),(160,-3),(233,-69),(361,-13),(468,52),(557,124),(631,203),(692,289),(743,378),(781,467),(808,548),(813,561),(818,575),(825,589),(831,601),(765,641),(752,637),(737,634),(719,633),(700,632),(429,632),(452,674),(461,690),(472,710),(484,731)]],[[(886,575),(827,621),(817,616),(804,611),(790,607),(774,603),(720,592),(628,573),(513,550),(387,525),(387,681),(387,704),(389,727),(391,750),(394,773),(299,773),(302,751),(304,727),(306,704),(306,681),(306,510),(229,496),(160,483),(103,473),(60,467),(75,384),(306,432),(306,129),(314,64),(346,18),(413,-9),(526,-18),(615,-17),(696,-12),(771,-6),(840,2),(844,88),(769,75),(694,66),(616,61),(532,59),(459,64),(414,79),(393,107),(387,150),(387,448),(765,524),(735,471),(693,408),(642,343),(587,286),(657,244),(716,313),(772,390),(822,466),(862,535),(867,545),(874,556),(880,566)]],[[(227,733),(170,672),(233,626),(304,568),(369,511),(419,463),(482,526),(429,575),(360,633),(289,689)],[(141,63),(194,-19),(311,9),(415,46),(507,90),(587,136),(694,214),(786,303),(863,397),(923,492),(875,577),(820,481),(744,383),(650,290),(541,209),(463,165),(371,124),(264,88)]],[[(536,785),(445,814),(439,793),(430,772),(421,751),(413,735),(367,657),(299,567),(208,474),(92,387),(159,335),(239,396),(310,463),(371,531),(424,600),(762,600),(741,534),(711,463),(672,391),(626,323),(573,359),(519,395),(466,428),(415,458),(361,403),(411,371),(464,336),(518,298),(573,259),(498,188),(409,122),(305,64),(186,18),(258,-44),(376,8),(478,70),(566,137),(639,210),(669,186),(698,162),(724,140),(748,119),(807,188),(782,208),(754,230),(724,253),(693,276),(746,355),(790,435),(824,514),(849,587),(854,600),(860,615),(866,629),(873,641),(807,681),(793,676),(778,673),(760,672),(741,671),(470,671),(491,707),(500,723),(511,743),(523,764)]],[[(102,433),(102,335),(129,337),(162,339),(200,340),(241,340),(348,340),(516,340),(683,340),(790,340),(823,339),(853,338),(878,336),(897,335),(897,433),(878,431),(854,430),(824,428),(789,428),(683,428),(515,428),(347,428),(241,428),(200,428),(162,430),(128,431)]],[[(463,347),(463,275),(60,275),(60,204),(463,204),(463,11),(462,2),(458,-4),(450,-7),(438,-9),(414,-10),(376,-10),(327,-9),(272,-8),(282,-25),(291,-44),(299,-64),(305,-81),(367,-81),(418,-79),(458,-76),(490,-69),(513,-58),(528,-42),(537,-20),(539,10),(539,204),(945,204),(945,275),(539,275),(539,301),(606,336),(671,378),(732,423),(784,470),(735,506),(719,502),(228,502),(228,436),(644,436),(611,412),(576,388),(539,367),(502,347)],[(406,820),(428,785),(449,747),(467,709),(480,674),(276,674),(308,690),(292,722),(268,758),(241,794),(212,828),(149,799),(173,769),(196,736),(217,704),(234,674),(80,674),(80,450),(152,450),(152,606),(853,606),(853,450),(928,450),(928,674),(772,674),(798,705),(824,739),(850,773),(874,807),(795,834),(774,795),(747,753),(717,712),(688,674),(512,674),(553,690),(539,726),(520,766),(496,807),(471,845)]],[[(331,403),(668,403),(668,323),(331,323)],[(462,707),(462,652),(261,652),(261,604),(462,604),(462,542),(203,542),(203,494),(794,494),(794,542),(531,542),(531,604),(741,604),(741,652),(531,652),(531,707)],[(267,448),(267,278),(451,278),(393,237),(327,201),(257,169),(185,143),(196,132),(208,119),(220,105),(228,93),(284,116),(341,143),(397,174),(450,208),(450,59),(517,59),(517,223),(572,174),(636,131),(705,94),(775,67),(783,80),(794,94),(805,107),(816,117),(775,129),(735,144),(696,162),(658,182),(690,201),(722,222),(754,244),(784,268),(735,297),(735,448)],[(616,209),(594,225),(573,242),(555,260),(538,278),(712,278),(690,261),(666,243),(641,225)],[(82,796),(82,-80),(153,-80),(153,-38),(844,-38),(844,-80),(918,-80),(918,796)],[(153,30),(153,728),(844,728),(844,30)]]]

    # The sign lettering is a removable reconstruction; the plate itself is identifiable, its type is unresolved.
    def signletters():
        staff=coll('06.1 ｜ 长铭牌 · 日文内容暂排 G04',gate,gap='G04')
        mat('letter','金箔暂排','f7c573',.28,.62,.19)
        text=bpy.data.curves.new('仮銘','CURVE');text.dimensions='2D';text.fill_mode='BOTH';text.extrude=.0057;text.resolution_u=1
        for ig,cs in enumerate(inscription):
            for path in cs:
                line=text.splines.new('POLY');line.points.add(len(path)-1);line.use_cyclic_u=True
                for pt,(x,y) in zip(line.points,path):pt.co=((x-500)*.00015,((len(inscription)-1)/2-ig)*.135+(y-380)*.00015,0,1)
        temp=bpy.data.objects.new('金字',text);staff.objects.link(temp)
        me=bpy.data.meshes.new_from_object(temp);me.materials.append(mats['letter'])
        bpy.data.objects.remove(temp,do_unlink=True)
        bpy.data.curves.remove(text)
        for s in [-1,1]:
            o=link(me,'门柱 · 暂排金字 · 正文未核 G04',staff,s*7.6,-81.076,2.394)
            o.rotation_euler.x=pi/2
            o['依据']='T9E64684733D3 · TBB1CA54252EB。待核正文，隐藏 06.1 恢复无字。'
    signletters()
    def cam(name,pos,target,lens=48,shift=0,ortho=None):
        ca=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,ca);cams.objects.link(o)
        o.location=pos;o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
        ca.lens=lens;ca.shift_y=shift;ca.clip_start=.12;ca.clip_end=1800;ca.passepartout_alpha=.91
        if ortho:ca.type='ORTHO';ca.ortho_scale=ortho
        return o
    school_context=dict(globals())
    S.world=bpy.data.worlds.new('初夏 ｜ 晴空')
    world=S.world;world.use_nodes=True
    nt=world.node_tree;nodes=nt.nodes
    bg=nodes.get('Background');bg.inputs[0].default_value=(.426,.651,1.,1.);bg.inputs[1].default_value=.82
    path=nodes.new('ShaderNodeLightPath');mx=nodes.new('ShaderNodeMixShader')
    skybg=nodes.new('ShaderNodeBackground');coords=nodes.new('ShaderNodeTexCoord');znode=nodes.new('ShaderNodeSeparateXYZ')
    ramp=nodes.new('ShaderNodeValToRGB');cr=ramp.color_ramp;cr.elements[0].position=.005;cr.elements[0].color=(.83,1.47,2.25,1);cr.elements[1].position=.24;cr.elements[1].color=(.017,.29,.876,1)
    l=nt.links.new
    l(coords.outputs['Normal'],znode.inputs[0]);inv=nodes.new('ShaderNodeMath');inv.operation="ABSOLUTE";inv.inputs[1].default_value=1;l(znode.outputs['Z'],inv.inputs[0]);l(inv.outputs[0],ramp.inputs[0]);l(ramp.outputs[0],skybg.inputs[0]);l(path.outputs['Is Camera Ray'],mx.inputs[0]);l(bg.outputs[0],mx.inputs[1]);l(skybg.outputs[0],mx.inputs[2]);l(mx.outputs[0],nodes.get('World Output').inputs[0])
    for no,n in enumerate([coords,znode,inv,ramp,skybg]):n.location=(-1320+no*244,460)
    bg.location=(-368,160);path.location=(-372,-44);mx.location=(10,275);nodes.get('World Output').location=(269,258)
    vn=nodes.new('ShaderNodeVectorMath');vn.operation='MULTIPLY';vn.inputs[1].default_value=(3.8,3.8,11)
    cloud=nodes.new('ShaderNodeTexNoise');cloud.inputs['Scale'].default_value=2.34;cloud.inputs['Detail'].default_value=5;cloud.inputs['Roughness'].default_value=.58
    cm=nodes.new('ShaderNodeValToRGB');cm.color_ramp.elements[0].position=.524;cm.color_ramp.elements[1].position=.71
    cm.color_ramp.interpolation='EASE'
    mix=nodes.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(2.61,3,3.36,1)
    l(coords.outputs['Normal'],vn.inputs[0]);l(vn.outputs[0],cloud.inputs[0]);l(cloud.outputs[0],cm.inputs[0]);l(cm.outputs[0],mix.inputs[0]);l(ramp.outputs[0],mix.inputs[1]);l(mix.outputs[0],skybg.inputs[0])
    for j,n in enumerate([vn,cloud,cm,mix]):n.location=(-1240+244*j,885)
    cr.elements[0].color=(.48,1.16,2.52,1);cr.elements[1].position=.17
    sun=bpy.data.lights.new('午前 · 日光','SUN');sun.energy=4.63;sun.angle=.066;sun.color=(1.,.922,.821)
    light=bpy.data.objects.new('午前 · 日光',sun);cams.objects.link(light);light.rotation_euler=V((-.58,.62,-1)).to_track_quat('-Z','Y').to_euler()
    light.location=(30,-45,95)
    def glazing(k,low,mid,high):
        m=mats[k];nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
        p=nt.nodes['Principled BSDF']
        a=N('ShaderNodeTexCoord');a.location=(-1450,440)
        b=N('ShaderNodeSeparateXYZ');b.location=(-1200,200);L(a.outputs['Reflection'],b.inputs[0])
        u=N('ShaderNodeVectorMath');u.location=(-1240,670);u.operation='MULTIPLY';u.inputs[1].default_value=(.122,.122,.282);L(a.outputs['Object'],u.inputs[0])
        n=N('ShaderNodeTexNoise');n.location=(-1000,710);n.inputs['Scale'].default_value=1.65;n.inputs['Detail'].default_value=3;L(u.outputs[0],n.inputs[0])
        mix=N('ShaderNodeMath');mix.operation='MULTIPLY_ADD';mix.location=(-794,396);mix.inputs[1].default_value=.54;L(n.outputs[0],mix.inputs[0]);L(b.outputs[2],mix.inputs[2])
        r=N('ShaderNodeValToRGB');r.location=(-479,388);L(mix.outputs[0],r.inputs[0])
        r.color_ramp.elements[0].color=srgb(low);r.color_ramp.elements[1].color=srgb(high);r.color_ramp.elements[1].position=.91
        r.color_ramp.elements.new(.31).color=srgb(mid)
        L(r.outputs[0],p.inputs['Base Color']);L(r.outputs[0],p.inputs['Emission Color'])
        p.inputs['Metallic'].default_value=.21;p.inputs['Roughness'].default_value=.229;p.inputs['Emission Strength'].default_value=.217
    glazing('glass','274564','406088','73b9e0')
    glazing('gl2','1a354e','305b7a','529dd3')
    glazing('at','406089','6398c6','a0e1fd')
    def stone(k,sz,dist,strength):
        nt=mats[k].node_tree;N=nt.nodes.new;L=nt.links.new;p=nt.nodes['Principled BSDF']
        a=N('ShaderNodeNewGeometry');a.location=(-1240,-439)
        n=N('ShaderNodeTexNoise');n.location=(-1030,-461);n.inputs['Scale'].default_value=sz;n.inputs['Detail'].default_value=4.2;L(a.outputs['Position'],n.inputs[0])
        b=N('ShaderNodeBump');b.location=(-297,-513);b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist;L(n.outputs[0],b.inputs['Height'])
        if p.inputs['Normal'].links:L(p.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
        L(b.outputs[0],p.inputs['Normal'])
        mul=N('ShaderNodeMixRGB');mul.location=(-259,340);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.174 if k not in ('field','pave') else .278
        if p.inputs['Base Color'].links:L(p.inputs['Base Color'].links[0].from_socket,mul.inputs[1])
        else:mul.inputs[1].default_value=mats[k].diffuse_color
        L(n.outputs[0],mul.inputs[2]);L(mul.outputs[0],p.inputs['Base Color'])
    for k in ['pil','sill','lightstone','sand','ash','dorm','panel','con','pave','field','lime','wh','deck']:
        stone(k,16 if k!='field' else 46,.008 if k!='field' else .046,.285 if k!='field' else .69)
    for k in ['argent','urn','dado','honey']+['path'+str(jj) for jj in range(6)]:stone(k,23,.006,.226)
    cr.elements[0].color=(.57,1.52,2.65,1);cr.elements[1].position=.179;cr.elements[1].color=(.047,.461,1.29,1)
    cm.color_ramp.elements[0].position=.508
    cm.color_ramp.elements[1].position=.696
    mix.inputs[2].default_value=(3.78,4.62,5.24,1)
    vn.inputs[1].default_value=(3.36,3.36,6.51)
    sun.angle=.054
    S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.018

    for me in list(bpy.data.meshes):
        if me.users==0:bpy.data.meshes.remove(me)

    # Lighting-only controls, Blender native constant keys. Final key is the original 03 state.
    modes=['晴昼','阴天','雨后','晚霞','星夜','03 原光']
    def key(ob,field,vals):
        assert len(vals)==6
        for frame,val in enumerate(vals,1):
            setattr(ob,field,val)
            ob.keyframe_insert(data_path=field,frame=frame)
        setattr(ob,field,vals[0]);ob.keyframe_insert(data_path=field,frame=11)
    def drive(ob,*vals):key(ob,'default_value',list(vals))
    def colors(ob,vals):drive(ob,*[tuple(x)+(1.,) for x in vals])
    def node(tree,typ,xy,title):
        n=tree.nodes.new(typ);n.location=xy;n.label=title
        return n
    def paint(n,title):n.label=title;return n
    world.name='主轴 ｜ 天光、云层与夜空'
    light.name='01 ｜ 主光 · 方向与色温'
    srcs=[(.47,-.62,1.385),(.29,-.69,1.3),(-.89,-.44,.69),(-.82,-.49,.36),(.4,.62,.81),(.58,-.62,1)]
    key(light,'rotation_euler',[(-V(d)).to_track_quat('-Z','Y').to_euler() for d in srcs])
    key(sun,'energy',[5.67,.14,2.69,5.31,.327,4.63])
    key(sun,'angle',[.022,1.065,.105,.051,.079,.054])
    key(sun,'color',[(1,.902,.763),(.893,.94,1),(1,.875,.716),(1,.445,.162),(.354,.547,1),(1,.922,.821)])
    # Upper and lower sky radiance are kept independent of the visible sky to protect white stone.
    env=node(nt,'ShaderNodeMixRGB',(-685,42),'上空与低空 · 漫射')
    l(inv.outputs[0],env.inputs[0]);l(env.outputs[0],bg.inputs[0])
    colors(env.inputs[1],[(.483,.706,1.113),(.79,.917,1.086),(.533,.735,.989),(.971,.557,.522),(.044,.077,.212),(.426,.651,1.)])
    colors(env.inputs[2],[(.219,.398,.894),(.666,.812,1.04),(.31,.52,.879),(.232,.317,.861),(.021,.035,.136),(.426,.651,1.)])
    drive(bg.inputs[1],.768,1.245,.946,.591,.692,.82)
    paint(bg,'天空照度');paint(ramp,'天空渐变');paint(cm,'云边控制');paint(mix,'云色')
    horizon=[(1.142,2.271,3.551),(1.426,1.65,1.88),(1.902,2.329,2.493),(4.78,1.528,.366),(.064,.143,.369),(.57,1.52,2.65)]
    top=[(.025,.479,1.623),(.382,.558,.76),(.086,.354,.757),(.25,.167,.521),(.005,.013,.084),(.047,.461,1.29)]
    for e,vals in zip(cr.elements,[horizon,top]):key(e,'color',[(*v,1) for v in vals])
    key(cr.elements[1],'position',[.222,.352,.304,.276,.336,.179])
    # Keep ramp order during animation
    key(cm.color_ramp.elements[0],'position',[.513,.32,.403,.449,.529,.508])
    key(cm.color_ramp.elements[1],'position',[.66,.696,.631,.632,.719,.696])
    colors(mix.inputs[2],[(3.52,4.713,5.33),(.922,1.107,1.216),(1.89,2.094,2.266),(3.814,1.316,.518),(.046,.084,.186),(3.78,4.62,5.24)])
    drive(vn.inputs[1],(3.36,3.36,7.35),(2.8,2.8,5.0),(3.5,3.5,6.8),(2.68,2.68,11.55),(2.9,2.9,7.93),(3.36,3.36,6.51))
    # Directional scattering at low incidence. World normals point inward.
    def dotglow(axis,pos,power):
        vec=node(nt,'ShaderNodeVectorMath',pos,'天空亮部方向');vec.operation='DOT_PRODUCT';l(coords.outputs['Normal'],vec.inputs[0])
        vec.inputs[1].default_value=tuple(-V(axis).normalized())
        fac=node(nt,'ShaderNodeMath',(pos[0]+206,pos[1]),'方向衰减');fac.operation='MAXIMUM';fac.inputs[1].default_value=0.;l(vec.outputs['Value'],fac.inputs[0])
        bright=node(nt,'ShaderNodeMath',(pos[0]+394,pos[1]),'方向辉光');bright.operation='POWER';bright.inputs[1].default_value=power;l(fac.outputs[0],bright.inputs[0])
        return bright
    skyglow=dotglow((-.59,.81,.165),(-1072,1315),5)
    shellSky=node(nt,'ShaderNodeMixRGB',(363,1166),'云隙余辉');shellSky.blend_type='ADD'
    l(skyglow.outputs[0],shellSky.inputs[0]);l(mix.outputs[0],shellSky.inputs[1])
    colors(shellSky.inputs[2],[(.066,.081,.1),(0,0,0),(.695,.54,.322),(1.458,.426,.062),(.002,.006,.018),(0,0,0)])
    stars=node(nt,'ShaderNodeTexVoronoi',(-691,1713),'星点');stars.feature='F1';stars.inputs['Scale'].default_value=81;l(coords.outputs['Normal'],stars.inputs[0])
    starmask=node(nt,'ShaderNodeMapRange',(-427,1713),'星等');starmask.clamp=True
    starmask.inputs[1].default_value=.009;starmask.inputs[2].default_value=.079;starmask.inputs[3].default_value=1.;starmask.inputs[4].default_value=0.;l(stars.outputs[0],starmask.inputs[0])
    staradd=node(nt,'ShaderNodeMixRGB',(593,1166),'蓝夜星空');staradd.blend_type='ADD';l(starmask.outputs[0],staradd.inputs[0]);l(shellSky.outputs[0],staradd.inputs[1])
    colors(staradd.inputs[2],[(0,0,0)]*4+[(.527,.797,1.046),(0,0,0)])
    skybg.location=(818,912);mx.location=(1060,786);nodes.get('World Output').location=(1290,800)
    l(staradd.outputs[0],skybg.inputs[0])
    # Sky colours in glancing reflections
    reflect=node(nt,'ShaderNodeMath',(116,222),'镜面反射权重');reflect.operation='MULTIPLY';l(path.outputs['Is Glossy Ray'],reflect.inputs[0])
    drive(reflect.inputs[1],.303,.32,.655,.418,.278,0.)
    view=node(nt,'ShaderNodeMath',(401,232),'视线与光泽');view.operation='MAXIMUM';l(path.outputs['Is Camera Ray'],view.inputs[0]);l(reflect.outputs[0],view.inputs[1]);l(view.outputs[0],mx.inputs[0])
    density=node(nt,'ShaderNodeMath',(-56,1786),'星色差异');density.operation='MULTIPLY'
    l(starmask.outputs[0],density.inputs[0]);l(stars.outputs['Color'],density.inputs[1]);l(density.outputs[0],staradd.inputs[0])


    # Shared practicals. Power is carried by real light sources so the walls, ground and trees receive light.
    lamps=coll('15 ｜ 庭灯、壁灯与水下灯');lamps.color_tag='COLOR_03'
    def fixture(name,xyz,watts,tint=(1,.635,.332),size=.321,aim=None):
        ld=bpy.data.lights.new(name,'POINT' if aim is None else 'AREA');ld.color=tint
        o=bpy.data.objects.new(name,ld);lamps.objects.link(o);o.location=xyz
        if aim is None:ld.shadow_soft_size=size
        else:
            ld.shape='DISK';ld.size=size;o.rotation_euler=(V(aim)-V(xyz)).to_track_quat('-Z','Y').to_euler()
        key(ld,'energy',[0,0,0,watts*.106,watts,0])
        return o
    for o in list(S.objects):
        if o.type=='MESH' and o.data==lamp and abs(o.location.x)<24:
            x,y,z=o.location
            fixture('庭灯 · 漫反射',(x-(.254 if x>0 else -.254),y,z+4.035),239,(1,.794,.512),.427)
    for s0 in (-1,1):
        fixture('柱顶方灯',(s0*7.6,-81.13,5.53),119,(1,.73,.411),.397)
        fixture('拱门壁灯',(s0*1.49,27.202,3.716),99,(1,.601,.252),.365)
        fixture('门厅暖光',(s0*2.519,28.7,4.182),97,(1,.643,.283),1.73,(s0*2.48,25,1.1))
        fixture('水下小射灯',(s0*2.597,-1.3,.39),46,(.482,.867,1.),.53,(0,0,2.7))
        for j in range(3):fixture('回廊 · 漫射',(s0*(6.15+j*5.873),-12-sqrt(27.5**2-(6.15+j*5.873)**2),4.14),73,(1,.73,.453),.483)
    fixture('池畔雕像 · 低位反照',(0,-2.29,.361),29,(1,.789,.466),.58,(0,0,2.16))
    fixture('门廊内光',(0,28.318,4.2),112,(1,.647,.322),1.88,(0,26,.42))
    for k,m in mats.items():
        p=m.node_tree.nodes.get('Principled BSDF')
        if p is None: continue
        e=p.inputs['Emission Strength']
        if k=='lamp':
            drive(e,.04,.069,.092,1.714,9.8,1.3)
            colors(p.inputs['Emission Color'],[(.83,.953,1.),(.87,.923,1),(.957,.961,1),(1,.653,.297),(1,.681,.332),srgb('fff1bf')[:3]])
        if k in ['water','rill','spray','foam','letter'] or k.startswith(('fol','grass')):
            old=e.default_value
            fac=[.759,.62,.636,.425,.041,1.] if k.startswith(('fol','grass')) else [.822,.483,.565,.56,.175,1.]
            drive(e,*[old*f for f in fac])
        if k in ['glass','at','gl2']:
            # A spatially stable light mask by bay and floor keeps a pane group together.
            nt=m.node_tree;L=nt.links.new
            pos=node(nt,'ShaderNodeNewGeometry',(-1740,-362),'窗位')
            sca=node(nt,'ShaderNodeVectorMath',(-1530,-364),'层高与开间');sca.operation='MULTIPLY';sca.inputs[1].default_value=(0.,0.,.157);L(pos.outputs[0],sca.inputs[0])
            loc=node(nt,'ShaderNodeObjectInfo',(-1740,-771),'整组窗框的锚点')
            coord=node(nt,'ShaderNodeVectorMath',(-1512,-738),'轴线定位');coord.operation='MULTIPLY';coord.inputs[1].default_value=(.241,.241,0.);L(loc.outputs['Location'],coord.inputs[0])
            merged=node(nt,'ShaderNodeVectorMath',(-1302,-738),'开间与楼层');merged.operation='ADD';L(sca.outputs[0],merged.inputs[0]);L(coord.outputs[0],merged.inputs[1])
            phase=node(nt,'ShaderNodeVectorMath',(-1320,-364),'分区');phase.operation='ADD';phase.inputs[1].default_value=(.508,.491,.032);L(merged.outputs[0],phase.inputs[0])
            quant=node(nt,'ShaderNodeVectorMath',(-1110,-364),'分格');quant.operation='FLOOR';L(phase.outputs[0],quant.inputs[0])
            ran=node(nt,'ShaderNodeTexWhiteNoise',(-892,-364),'窗光分布');L(quant.outputs[0],ran.inputs[0])
            choose=node(nt,'ShaderNodeMath',(-684,-364),'亮窗比例');choose.operation='GREATER_THAN';choose.inputs[1].default_value=.477;L(ran.outputs[0],choose.inputs[0])
            glow=node(nt,'ShaderNodeMixRGB',(-447,-302),'夜间室内照明');L(choose.outputs[0],glow.inputs[0])
            glow.inputs[1].default_value=(.013,.048,.125,1);glow.inputs[2].default_value=(1.19,.778,.365,1)
            ec=p.inputs['Emission Color'];src=ec.links[0].from_socket
            blend=node(nt,'ShaderNodeMixRGB',(-186,-201),'开灯');L(src,blend.inputs[1]);L(glow.outputs[0],blend.inputs[2]);L(blend.outputs[0],ec)
            drive(blend.inputs[0],0.,0.,0.,.22,1.,0.)
            drive(e,.362,.134,.218,.294,1.302,.217)
    # Transient surface films only on the rain study. Matching normal seams and subdued, irregular glints.
    for k in ['road','pave','con','walk','honey']+['path'+str(i) for i in range(6)]:
        nt=mats[k].node_tree;L=nt.links.new;p=nt.nodes['Principled BSDF']
        g=node(nt,'ShaderNodeNewGeometry',(-1355,-920),'积水分布 · 全局位置')
        n=node(nt,'ShaderNodeTexNoise',(-1133,-923),'水痕尺度');n.inputs['Scale'].default_value=.625;n.inputs['Detail'].default_value=4.2;n.inputs['Roughness'].default_value=.565;L(g.outputs[0],n.inputs[0])
        wet=node(nt,'ShaderNodeMapRange',(-885,-924),'薄膜厚度');wet.clamp=True;L(n.outputs[0],wet.inputs[0])
        for j,x in enumerate([.312,.636,.164,.956]):wet.inputs[j+1].default_value=x
        power=node(nt,'ShaderNodeMath',(-624,-923),'雨后湿润度');power.operation='MULTIPLY';L(wet.outputs[0],power.inputs[0])
        drive(power.inputs[1],0.,0.,1. if k!='honey' else .53,0.,0.,0.)
        L(power.outputs[0],p.inputs['Coat Weight'])
        p.inputs['Coat Roughness'].default_value=.092;p.inputs['Coat IOR'].default_value=1.335
        if p.inputs['Normal'].links:L(p.inputs['Normal'].links[0].from_socket,p.inputs['Coat Normal'])
        damp=node(nt,'ShaderNodeMixRGB',(-259,-757),'湿润后漫反射');damp.blend_type='MULTIPLY'
        L(power.outputs[0],damp.inputs[0]);bc=p.inputs['Base Color']
        if bc.links:L(bc.links[0].from_socket,damp.inputs[1])
        else:damp.inputs[1].default_value=bc.default_value
        damp.inputs[2].default_value=(.195,.268,.338,1.);L(damp.outputs[0],bc)
    log('Rig',len(lamps.objects))


    S.cycles.transparent_max_bounces=38



    # Compositing stays in linear space before AgX. Mist is distance dependent.
    S.use_nodes=True
    S.view_layers[0].use_pass_mist=True
    world.mist_settings.start=3.
    world.mist_settings.depth=111.
    world.mist_settings.falloff='LINEAR'
    # 4.2 | Botanical shaders. Per-vertex rib coordinates avoid bitmap cut-outs.
    def finish42(k):
        m=mats[k];nt=m.node_tree;nt.nodes.clear();link42=nt.links.new
        def N(t,x,y,name):return node(nt,'ShaderNode'+t,(x,y),name)
        def setv(s,v):
            if isinstance(v,bpy.types.NodeSocket):link42(v,s)
            elif isinstance(v,str):s.default_value=srgb(v)
            else:s.default_value=v
        def op(ty,x,y,n,a,b=0):
            ob=N('Math',x,y,n);ob.operation=ty;setv(ob.inputs[0],a);setv(ob.inputs[1],b);return ob.outputs[0]
        def mix(x,y,n,a,b,w,how='MIX'):
            ob=N('MixRGB',x,y,n);ob.blend_type=how
            for j,c in enumerate([w,a,b]):setv(ob.inputs[j],c)
            return ob.outputs[0]
        def noise(x,y,n,c,f,d=3,warp=0):
            ob=N('TexNoise',x,y,n);setv(ob.inputs[0],c)
            ob.inputs['Scale'].default_value=f;ob.inputs['Roughness'].default_value=.643
            ob.inputs['Detail'].default_value=d;ob.inputs['Distortion'].default_value=warp
            return ob.outputs[0]
        def ramp(x,y,n,s,colors):
            ob=N('ValToRGB',x,y,n);setv(ob.inputs[0],s)
            r=ob.color_ramp;r.elements.remove(r.elements[1])
            for j,(pos,color) in enumerate(colors):
                e=r.elements.new(pos) if j else r.elements[0]
                e.position=pos;e.color=srgb(color)
            return ob.outputs[0]
        def mapr(x,y,n,s,a,b,c,d):
            ob=N('MapRange',x,y,n);ob.clamp=True
            for j,v in enumerate([s,a,b,c,d]):setv(ob.inputs[j],v)
            return ob.outputs[0]
        season=N('Value',-2220,1414,'叶季 · 环境控制器')
        bind42(season.outputs[0],'default_value','s')
        def which(x,i):
            o=N('Math',-1925,x,'叶季 '+str(i));o.operation='COMPARE';setv(o.inputs[0],season.outputs[0]);setv(o.inputs[1],i);setv(o.inputs[2],.1)
            return o.outputs[0]
        au=which(1570,1);wi=which(1341,2);sp=which(1112,3)
        wet=N('Value',-831,-1011,'雨后 · 环境控制器')
        bind42(wet.outputs[0],'default_value','max(s,1.0 if frame%10==3 else 0.0)','植被湿度')
        pos=N('NewGeometry',-2362,404,'场景坐标').outputs['Position']
        matout=N('OutputMaterial',1474,321,'Cycles')
        p=N('BsdfPrincipled',868,338,'叶蜡与表面')
        bark=k=='trunk'
        canopy=k.startswith('canopy')
        hedge=k.startswith('hedge')
        leaf=canopy or hedge
        grass=k.startswith('blade') or k in ['clover','clover2','stem42','field']
        col=m.diffuse_color[:]
        if bark:
            stretched=N('VectorMath',-2091,574,'纵裂方向');stretched.operation='MULTIPLY'
            setv(stretched.inputs[0],pos);setv(stretched.inputs[1],(5.7,5.7,1.176))
            field=stretched.outputs[0]
            wash=noise(-1909,895,'斜向层理',field,.691,5,.58)
            broad=ramp(-1644,898,'榉木 · 明暗',wash,[(.239,'443c2f'),(.406,'756448'),(.51,'a3906b'),(.659,'c1ad84'),(.82,'d4c595')])
            granular=noise(-1902,373,'斑块',pos,6.72,4,.631)
            flakes=ramp(-1620,392,'浅色剥皮',granular,[(.213,'695742'),(.337,'968063'),(.416,'d5c397'),(.433,'8e785c'),(.568,'847353'),(.58,'59432e'),(.593,'b19a78'),(.689,'dfceaa')])
            patt=mix(-1232,719,'老干与新皮',broad,flakes,.376)
            fiss=noise(-1924,-11,'树皮裂沟',field,3.79,4,.423)
            fissure=mapr(-1603,-18,'窄缝',fiss,.32,.451,.84,.016)
            marked=mix(-965,532,'深沟',patt,'443226',fissure,'MULTIPLY')
            lich=noise(-1883,-426,'树衣',pos,16.06,6,.401)
            height=N('SeparateXYZ',-2149,-853,'高度');setv(height.inputs[0],pos)
            factor=mapr(-1576,-713,'贴地湿度',height.outputs[2],.059,1.109,.147,.0)
            moss=mapr(-1181,-243,'根际苔藓',op('ADD',-1415,-454,'青苔斑点',lich,factor),.603,.684,0,.86)
            col=mix(-679,474,'根颈青苔',marked,'849963',moss)
            micro=noise(-937,-179,'微裂纹',field,19.132,3,.152)
            r1=op('MULTIPLY',-599,-97,'细纤维',micro,.355)
            r2=op('ADD',-377,-149,'纵向高度',r1,fiss)
            b=N('Bump',-128,-175,'皮层裂纹');b.inputs['Strength'].default_value=.624;b.inputs['Distance'].default_value=.043
            setv(b.inputs['Height'],r2);setv(p.inputs['Normal'],b.outputs[0])
            col=mix(-345,613,'地衣与春苔',col,'b0c99d',op('MULTIPLY',-1024,1036,'春芽',sp,.076))
        elif leaf:
            t=int(k[-1])
            attribute=N('Attribute',-2175,504,'主脉与叶距');attribute.attribute_name='rib42'
            coords=N('SeparateXYZ',-1945,486,'叶宽 · 叶距 · 个体');setv(coords.inputs[0],attribute.outputs[1])
            cross=op('ABSOLUTE',-1734,539,'中轴',coords.outputs[0])
            var=mapr(-1653,95,'个体色差',coords.outputs[2],.05,.96,.017,.163)
            tint=mix(-1482,762,'嫩黄叶缘',col,'aff076' if t>2 else '62b57d',var)
            pal=['713e38','a7553c','c46942','da854b','eba557','f4c86e'] if canopy else ['3e602c','58732c','737f30','9c9d3a','acb24d','bdc55f']
            fresh=['885d83','ac7395','d797b6','eeb9d3','f4d9e3','fceef9'] if canopy else ['20673f','377b3f','549d3c','7fbe45','b1d55a','c7e275']
            bronze=pal[t]
            if canopy:
                uniq=N('ObjectInfo',-1931,2080,'单株秋色')
                g=mapr(-1645,2181,'叶黄素',uniq.outputs['Random'],.13,.92,.0,.94)
                bronze=mix(-1397,1960,'金红相间',bronze,['725535','986938','bf8534','d89740','f2b54b','f6d06c'][t],g)
            warm=mix(-1166,1159,'秋色',tint,bronze,au)
            pink=mix(-869,1133,'春梢',warm,fresh[t] if hedge else ['287542','469447','74ae49','9bcc47','bfda54','d8e478'][t],sp)
            if canopy:
                obj=N('ObjectInfo',-1244,1771,'树列')
                z=N('SeparateXYZ',-1046,1758,'大道');setv(z.inputs[0],obj.outputs['Location'])
                on=op('LESS_THAN',-830,1699,'春花树',z.outputs[1],-42.)
                pink=mix(-525,1309,'春花缀树',pink,fresh[t],op('MULTIPLY',-636,1660,'春天',on,sp))
            else:pink=mix(-515,1313,'冬季青篱',pink,'38553a',op('MULTIPLY',-932,1587,'冬色',wi,.42))
            var2=op('MULTIPLY',-1342,277,'叶缘',cross,.103)
            fine=mapr(-1234,-42,'窄脉',cross,.005,.062,.64,0.)
            if hedge:
                diag=op('SUBTRACT',-1462,-348,'支脉角度',coords.outputs[1],op('MULTIPLY',-1685,-426,'斜率',cross,.157))
                bands=op('SINE',-1013,-403,'分叶脉',op('MULTIPLY',-1269,-544,'细脉',diag,41.6))
                lines=mapr(-804,-462,'细脉宽度',bands,.904,.999,.0,.231)
                fine=op('ADD',-598,-89,'叶脉网',fine,lines)
                b=N('Bump',-331,-443,'细脉起伏');b.inputs['Distance'].default_value=.00071;b.inputs['Strength'].default_value=.313;setv(b.inputs['Height'],fine)
                setv(p.inputs['Normal'],b.outputs[0])
            amount=op('ADD',-248,217,'叶缘与主脉',fine,var2)
            col=mix(-66,789,'叶筋光色',pink,'d4d880' if t>2 else '98ba66',amount)
        elif grass or k=='soil42':
            n=noise(-1844,482,'草色疏密',pos,.864,4,.214)
            if k=='soil42':
                sub=noise(-1677,16,'细砂',pos,94.,4,.197)
                col=ramp(-1455,274,'枯枝与腐殖土',sub,[(.361,'433727'),(.542,'785638'),(.686,'997554')])
                b=N('Bump',-328,-361,'土粒');b.inputs['Distance'].default_value=.007;b.inputs['Strength'].default_value=.475
                setv(b.inputs['Height'],sub);setv(p.inputs['Normal'],b.outputs[0])
            else:
                gradient=ramp(-1498,378,'草甸层次',n,[(.227,'2c7943'),(.451,'5d9a35'),(.559,'8bc343'),(.763,'bed952')])
                if k=='field':col=gradient
                col=mix(-1135,735,'明暗草斑',col,gradient,.267)
                col=mix(-894,968,'入秋',col,'b6a547',op('MULTIPLY',-1342,1144,'秋色',au,.433))
                col=mix(-574,966,'枯草',col,'bfb08b',op('MULTIPLY',-1028,1401,'冬色',wi,.794))
                col=mix(-343,913,'新生',col,'94c846',op('MULTIPLY',-660,1371,'早春',sp,.245))
        wetfac=op('MULTIPLY',-146,-854,'吸水强度',wet.outputs[0],.63 if bark else .396)
        damp=mix(363,528,'湿润后色调',col,'606979',wetfac,'MULTIPLY')
        setv(p.inputs['Base Color'],damp)
        rough=mapr(248,-274,'叶片与水膜',wet.outputs[0],0.,1.,.773 if bark else .552,.581 if bark else .261)
        setv(p.inputs['Roughness'],rough);p.inputs['Specular IOR Level'].default_value=.161 if leaf else .123
        setv(p.inputs['Coat Weight'],op('MULTIPLY',482,-827,'表面水膜',wetfac,.279 if bark else .576))
        p.inputs['Coat Roughness'].default_value=.151
        setv(p.inputs['Emission Color'],damp)
        gl=.389 if canopy else .223 if hedge else .143 if grass else .114 if bark else .12
        drive(p.inputs['Emission Strength'],*[gl*val for val in [1.,.67,.616,.473,.029,.938]])
        if leaf or k in ('ivory','butter','sakura','sakura2'):
            through=N('BsdfTranslucent',857,715,'透光');setv(through.inputs[0],damp)
            bs=N('MixShader',1218,630,'薄叶')
            setv(bs.inputs[0],.36 if leaf else .27);setv(bs.inputs[1],p.outputs[0]);setv(bs.inputs[2],through.outputs[0])
            setv(matout.inputs[0],bs.outputs[0])
        else:setv(matout.inputs[0],p.outputs[0])
        if canopy:
            # Fixed sun direction only for the first lighting study. Spatially coherent translucent shadow gaps.
            z=N('SeparateXYZ',-1616,-1452,'枝头');setv(z.inputs[0],pos)
            axis=N('VectorMath',-1356,-1458,'晨光方向');axis.operation='SCALE';setv(axis.inputs[0],(.47/1.385,-.62/1.385,1.));setv(axis.inputs['Scale'],z.outputs[2])
            cast=N('VectorMath',-1104,-1458,'投影空间');cast.operation='SUBTRACT';setv(cast.inputs[0],pos);setv(cast.inputs[1],axis.outputs[0])
            gaps=noise(-869,-1461,'叶隙尺度',cast.outputs[0],1.079,3,.271)
            lightmap=mapr(-596,-1459,'斑驳边缘',gaps,.537,.601,.016,.998)
            rays=N('LightPath',-345,-1271,'光线类型')
            visible=op('MULTIPLY',-61,-1512,'林隙',lightmap,rays.outputs['Is Shadow Ray'])
            value=N('Value',-344,-1789,'仅晴昼');drive(value.outputs[0],1.,0.,0.,0.,0.,0.)
            thru=op('MULTIPLY',239,-1448,'照度',value.outputs[0],visible)
            clear=N('BsdfTransparent',1292,-331,'叶隙透光');clear.inputs[0].default_value=(.996,1.,.996,1.)
            stack=N('MixShader',1581,212,'树下光斑');setv(stack.inputs[0],thru);setv(stack.inputs[1],bs.outputs[0]);setv(stack.inputs[2],clear.outputs[0])
            matout.location=(1827,401);setv(matout.inputs[0],stack.outputs[0])

    for _k in list(mats):
        if (_k[-1].isdigit() and _k.startswith(('canopy','hedge','blade'))) or _k in ['trunk','shoot','sakura','sakura2','pollen','field','soil42','stem42','clover','clover2','butter','ivory','gold42','bedding','flakes','moss42']:finish42(_k)
    log('Grove shading')


    nt=S.node_tree;nt.nodes.clear();L=nt.links.new
    r=node(nt,'CompositorNodeRLayers',(-782,172),'主轴实景')
    w=node(nt,'CompositorNodeMath',(-491,411),'空气浓度')
    w.operation='MULTIPLY';L(r.outputs['Mist'],w.inputs[0])
    drive(w.inputs[1],.057,.194,.156,.145,.143,0.)
    fog=node(nt,'CompositorNodeMixRGB',(-236,192),'远景透色')
    L(w.outputs[0],fog.inputs[0]);L(r.outputs['Image'],fog.inputs[1])
    colors(fog.inputs[2],[(.628,.977,1.46),(.78,.898,1.036),(.493,.731,.95),(1.138,.435,.283),(.054,.111,.303),(0,0,0)])
    color=node(nt,'CompositorNodeHueSat',(0,192),'色彩与曝光')
    drive(color.inputs['Saturation'],1.169,1.006,1.108,1.035,1.069,1.)
    drive(color.inputs['Value'],1.042,1.17,1.094,1.061,1.36,1.)
    L(fog.outputs[0],color.inputs['Image'])
    halo=node(nt,'CompositorNodeGlare',(232,192),'高光柔晕')
    halo.glare_type='FOG_GLOW';halo.quality='HIGH'
    drive(halo.inputs['Threshold'],1.48,1.57,1.246,1.041,.624,20.)
    drive(halo.inputs['Strength'],.175,.104,.196,.293,.349,0.)
    halo.inputs['Size'].default_value=.334
    L(color.outputs[0],halo.inputs['Image'])
    cb=node(nt,'CompositorNodeComposite',(491,192),'成片 · AgX')
    L(halo.outputs[0],cb.inputs['Image'])
    log('Compositor')



    # ---- 4.1    two finishes in the same calibrated light rig ----
    # World units stay relative. All colours enter scene-linear RGB from sRGB swatches.
    def finish41(code,kind,title,palette,rough):
        brick=kind=='clay';stone=kind=='flag';joint=kind in ('lime','sand')
        floor=stone or kind=='sand'
        mat(code,title,palette[len(palette)//2],rough)
        m=mats[code];nt=m.node_tree;nt.nodes.clear();L=nt.links.new
        def add(k,x,y,name):
            n=nt.nodes.new('ShaderNode'+k);n.label=name;n.location=(x,y);n.width=174
            return n
        def bind(v,b):
            if hasattr(v,'node'):L(v,b)
            else:b.default_value=v
        def op(x,y,title,mode,a,b):
            n=add('Math',x,y,title);n.operation=mode;bind(a,n.inputs[0]);bind(b,n.inputs[1]);return n.outputs[0]
        def ranges(x,y,title,src,pts):
            n=add('MapRange',x,y,title);n.clamp=True
            for i,v in enumerate([src]+list(pts)):bind(v,n.inputs[i])
            return n.outputs[0]
        def mix(x,y,title,a,b,c,mode='MIX'):
            n=add('MixRGB',x,y,title);n.blend_type=mode
            for i,v in enumerate([a,b,c]):bind(v,n.inputs[i])
            return n.outputs[0]
        def vn(x,y,title,mode,a,b):
            n=add('VectorMath',x,y,title);n.operation=mode;bind(a,n.inputs[0]);bind(b,n.inputs[1]);return n.outputs[0]
        def grain(x,y,title,vec,scale,detail=.0,r=.59,dist=0.):
            n=add('TexNoise',x,y,title);L(vec,n.inputs['Vector'])
            for k,v in [('Scale',scale),('Detail',detail),('Roughness',r),('Distortion',dist)]:n.inputs[k].default_value=v
            return n.outputs['Fac']
        def colors41(x,y,title,src,pal):
            n=add('ValToRGB',x,y,title);n.width=210;L(src,n.inputs[0])
            cr=n.color_ramp;cr.interpolation='EASE'
            cr.elements[0].color=srgb(pal[0]);cr.elements[-1].color=srgb(pal[-1])
            for j,v in enumerate(pal[1:-1],1):cr.elements.new(j/(len(pal)-1)).color=srgb(v)
            return n.outputs[0]
        def bump(x,y,title,height,dist,strength,normal=None):
            n=add('Bump',x,y,title);n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist
            L(height,n.inputs['Height'])
            if normal is not None:L(normal,n.inputs['Normal'])
            return n.outputs[0]
        def field(x,y,title,key):
            a=add('Attribute',x,y,title);a.attribute_name=key;return a.outputs['Fac']
        pos=add('NewGeometry',-2670,640,'世界坐标 · 连续受潮').outputs['Position']
        seed=field(-2670,1023,'逐块材色 · 固定种子','Lot41') if not joint else grain(-2670,1300,'天然砂浆',pos,4.,3.)
        xyz=vn(-2435,1020,'相邻板材错相','MULTIPLY',seed,(31.7,53.27,11.09))
        ref=vn(-2210,901,'材质坐标','ADD',pos,xyz)
        variation=vn(-1980,881,'窑压纹理方向' if brick else '天然层理','MULTIPLY',ref,(1.,1.,2.81) if brick else (.79,1.31,1.))
        field1=grain(-1710,1260,'缓慢色阶 · 整片',pos,.67 if floor else 1.7,3.25,.58,.31)
        cloud1=grain(-1710,850,'烧结色斑' if brick else '矿物色带',variation,8.71 if brick else 3.16,5.5,.577,.37)
        fine1=grain(-1710,408,'表皮细粒',ref,66. if brick else 43.,4.5,.632,.16)
        sand1=grain(-1710,-43,'细砂与晶粒',ref,237. if not joint else 313.,2.1,.617)
        small=add('TexVoronoi',-1710,-479,'微孔和深色夹杂');small.feature='F1';small.inputs['Scale'].default_value=86. if brick else 64.;L(ref,small.inputs[0])
        dot=ranges(-1479,-458,'天然点状孔洞',small.outputs['Distance'],(.046,.137,1.,0.))
        patch=ranges(-1479,-124,'颗粒聚集',fine1,(.40,.61,.05,1.))
        pores=op(-1214,-432,'断续砂眼','MULTIPLY',dot,patch)
        broad=ranges(-1480,1315,'自然明暗',field1,(.203,.795,.78,1.126) if not joint else (.2,.8,.79,1.13))
        cm=ranges(-1480,1005,'云斑明度',cloud1,(.265,.726,.639,1.241) if brick else (.273,.735,.614,1.216) if stone else (.26,.744,.774,1.127))
        powder=ranges(-1480,702,'细微起伏',fine1,(.25,.73,.633,1.19) if brick else (.25,.759,.563,1.236) if stone else (.22,.8,.744,1.152))
        color=colors41(-1172,1648,'手选色阶 · 同一批次',seed,palette)
        color=mix(-937,1535,'自然分区',.78,color,broad,'MULTIPLY')
        color=mix(-703,1436,'表面云纹',.86,color,cm,'MULTIPLY')
        color=mix(-475,1335,'颗粒底色',.75,color,powder,'MULTIPLY')
        grit=ranges(-985,690,'微砂反光',sand1,(.283,.768,.746,1.26))
        color=mix(-234,1257,'砂纹',.747,color,grit,'MULTIPLY')
        color=mix(-3,1168,'小孔深色',pores,color,(.28,.255,.22,1.),'MULTIPLY')
        flecks=ranges(-665,696,'长石结晶' if stone else '浅色矿砂',fine1,(.681,.781,0.,.39 if not joint else .23))
        color=mix(220,1101,'零星浅色',flecks,color,srgb('e7c09e' if brick else 'eee9da'))
        if not joint:
            rim=field(204,1451,'磨圆切面','Edge41')
            color=mix(448,1010,'磨边',rim,color,srgb('d28e67' if brick else 'd4d5be'))
        if stone:
            # Ochre inclusions and fine interrupted veins. The direction and extent vary by slab.
            stretch=vn(-1980,2061,'沉积方向','MULTIPLY',ref,(.66,2.54,1.07))
            seam=grain(-1751,2122,'薄矿脉',stretch,4.93,3.61,.575,.419)
            v0=op(-1507,2081,'层界','SUBTRACT',seam,.488)
            v1=op(-1272,2081,'两侧','ABSOLUTE',v0,0.)
            v2=ranges(-1026,2091,'云脉宽度',v1,(.003,.023,.25,0.))
            v3=ranges(-1270,2430,'矿脉断续',cloud1,(.401,.653,0.,1.))
            vein=op(-786,2080,'石英细丝','MULTIPLY',v2,v3)
            grit1=grain(-1512,2886,'碎矿粒',ref,81.,2.3,.654,.246)
            flakes=ranges(-1256,2880,'暗色片石',grit1,(.646,.75,0.,.62))
            flakes2=ranges(-1000,2891,'浅色石英',grit1,(.249,.319,.435,0.))
            stain=ranges(-777,2532,'氧化痕迹',cloud1,(.606,.746,0.,.174))
            color=mix(435,2351,'暖色沉积',stain,color,srgb('b58a63'))
            color=mix(671,2253,'透色石英',vein,color,srgb('e5e2ca'))
            color=mix(896,2102,'角闪石斑点',flakes,color,srgb('514e42'))
            color=mix(1121,1996,'云母',flakes2,color,srgb('e9e9cf'))
        split=add('SeparateXYZ',-2430,-1001,'高度');L(pos,split.inputs[0])
        if floor:
            radius=add('VectorMath',-2170,-998,'距泉心');radius.operation='LENGTH';L(pos,radius.inputs[0])
            skirt=ranges(-1932,-1000,'池边回溅',radius.outputs['Value'],(4.1,5.72,1.,0.))
            ax=op(-2170,-1304,'偏离行走中线','ABSOLUTE',split.outputs[0],0.)
            walk=ranges(-1932,-1340,'脚步磨光',ax,(.22,3.4,1.,0.))
        else:
            skirt=ranges(-1929,-1004,'低位溅水',split.outputs[2],(.345,.971,1.,0.))
        patina=op(-1134,-1023,'积水边线','MULTIPLY',skirt,cloud1)
        color=mix(706,905,'底部微沉积',patina,color,(.617,.627,.57,1.),'MULTIPLY')
        roughness=ranges(-949,365,'粗糙度变化',fine1,(.217,.753,rough-.147,rough+.102))
        if stone:
            run=op(-706,293,'步道抛磨','MULTIPLY',walk,.084)
            roughness=op(-457,338,'通行区粗糙度','SUBTRACT',roughness,run)
        weather=add('Value',-1231,-1550,'雨后 · 原生帧').outputs[0];drive(weather,0.,0.,1.,0.,0.,0.)
        rain=grain(-1493,-1516,'雨水聚集',pos,1.237 if floor else 2.61,4.4,.586,.152)
        low=op(-964,-1289,'接收回溅','MULTIPLY',skirt,.167)
        rain=op(-723,-1367,'排水与受潮','ADD',rain,low)
        if stone:
            drop=op(-716,-1680,'逐块吸水性','MULTIPLY',seed,.086)
            rain=op(-474,-1451,'水膜分布','SUBTRACT',rain,drop)
        wet=ranges(-242,-1406,'干湿过渡',rain,(.363,.586,.063,.982) if stone else (.324,.731,.267,.856))
        wet=op(1,-1272,'雨后湿润度','MULTIPLY',weather,wet)
        color=mix(967,803,'吸水变深',wet,color,(.244,.309,.358,1.) if floor else (.422,.341,.329,1.),'MULTIPLY')
        damp=op(284,-641,'漫反射衰减','MULTIPLY',wet,.185 if stone else .118)
        roughness=op(964,460,'湿面粗糙度','SUBTRACT',roughness,damp)
        coat=op(307,-1023,'水膜覆盖','MULTIPLY',wet,.921 if stone else (.038 if joint else .184))
        gloss=ranges(632,-974,'水膜粗糙度',wet,(.215,.954,.308 if stone else .455,.052 if stone else .221))
        envelope=bump(-648,-37,'低频表面',cloud1,.0046 if brick else .0059,.57)
        mid=bump(-409,-131,'砂面',fine1,.00263 if brick else .00219,.582 if not joint else .74,envelope)
        pits=op(-856,-409,'深度','MULTIPLY',pores,-1.)
        normal=bump(-145,-262,'烧结孔隙',pits,.00119,.738,mid)
        normal=bump(110,-363,'小颗粒',sand1,.000731 if not joint else .00108,.517,normal)
        p=add('BsdfPrincipled',1261,707,title);p.width=276
        for fieldname,v in [('Base Color',color),('Roughness',roughness),('Normal',normal),('Coat Weight',coat),('Coat Roughness',gloss),('Coat Normal',envelope),('Coat IOR',1.334),('IOR',1.458 if stone else 1.469)]:bind(v,p.inputs[fieldname])
        outp=add('OutputMaterial',1611,710,'Cycles');L(p.outputs[0],outp.inputs[0])
        for n in nt.nodes:n.select=False
        nt.nodes.active=p
        return m
    red41=finish41('K41','clay','41 ｜ 手工烧成 · 朱陶',['9d5545','aa614d','b36955','bf745b','b76952','a55748','bf7b61'],.791)
    lime41=finish41('L41','lime','41 ｜ 压缝 · 暖灰砂浆',['968776','cbbb9f','ded4bd'],.856)
    slab41=finish41('P41','flag','41 ｜ 前庭 · 灰绿石',['929f8b','a8b39c','abb49f','b9c2a7','a2af99','b5bca1','98a797'],.686)
    sand41=finish41('S41','sand','41 ｜ 嵌缝 · 石粉',['4a4b40','64665a','898977'],.886)


    # A/B switches share all unaffected meshes, practicals, sky, sun and cameras.
    old41=coll('16 ｜ V4.0 对照 · 第 101 至 196 帧')
    fac41=coll('17 ｜ V4.1 正门 · 陶砖与勾缝',ref='T9E64684733D3 · TBB1CA54252EB')
    pat41=coll('18 ｜ V4.1 前庭 · 石板与嵌缝',ref='TF852211982ED · T1CFDBDA87FBC')
    for c,col in [(old41,'COLOR_02'),(fac41,'COLOR_01'),(pat41,'COLOR_04')]:c.color_tag=col
    def set41(obj,isOld):
        obj['材料方案']='4.0' if isOld else '4.1'
        for f,v in [(1,isOld),(101,not isOld),(201,isOld)]:
            for field in ['hide_render','hide_viewport']:
                setattr(obj,field,v);obj.keyframe_insert(data_path=field,frame=f)
        return obj
    def oldblock41(o):
        for c in list(o.users_collection):c.objects.unlink(o)
        old41.objects.link(o);set41(o,True)
    def clone41(obj,c):
        newobj=obj.copy();newobj.data=obj.data.copy();c.objects.link(newobj)
        newobj.name='基底 · '+obj.name
        oldblock41(obj)
        return set41(newobj,False)
    import bmesh
    def prep41():
        for o in list(gate.objects):
            if o.type!='MESH':continue
            if o.name.startswith('砌体 · '):
                oldblock41(o)
            elif mats['br2'].name in o.data.materials:
                obj=clone41(o,fac41)
                obj.data.materials[obj.data.materials.find(mats['br2'].name)]=lime41
        for o in list(S.objects):
            if o.name.startswith('分块石路 · '):
                obj=clone41(o,pat41);me=obj.data
                bm=bmesh.new();bm.from_mesh(me);tags=set()
                for f in bm.faces:
                    k=me.materials[f.material_index].name
                    y=f.calc_center_median().y
                    if k.startswith('path') and y>=-37.912:tags.update(f.verts)
                    if k.startswith('ash ') and -37.9<y<-11 and f.calc_center_median().z>.053:
                        for v in f.verts:v.co.z=.0653
                bmesh.ops.delete(bm,geom=list(tags),context='VERTS')
                bm.to_mesh(me);bm.free();me.update()
                me.materials[me.materials.find(mats['ash'].name)]=sand41
            elif o.name.startswith('庭院铺地与缘石'):
                obj=clone41(o,pat41);me=obj.data;me.materials.append(sand41)
                # Restrict changes to the fountain disk. Other crossings and paths retain the original material.
                for f in me.polygons:
                    if me.materials[f.material_index]==mats['pave'] and all(.069<v.co.z<.089 for v in [me.vertices[i] for i in f.vertices]):
                        f.material_index=len(me.materials)-1
                for v in me.vertices:
                    if abs(v.co.z-.087)<.0001 and abs(hypot(v.co.x,v.co.y)-10.14)<.003:v.co.z=.0801
                me.update()
    prep41()
    class Pieces41:
        def __init__(self,seed):
            self.r=random.Random(seed);self.v=[];self.f=[];self.edge=[];self.lot=[];self.count=0
        def prism(self,sections,amount=.17):
            tint=self.r.uniform(.015,.985);n=len(sections[0]);a=len(self.v)
            for i,ring in enumerate(sections):
                self.v.extend(ring)
                if i:
                    b=a+n*i
                    for j in range(n):
                        k=(j+1)%n
                        self.f.append((b-n+j,b-n+k,b+k,b+j))
                    self.edge.extend([amount if i==len(sections)-1 or i==1 else .045]*n)
            b=a+(len(sections)-1)*n
            self.f.extend((tuple(range(a+n-1,a-1,-1)),tuple(range(b,b+n))))
            self.edge.extend([0.,0.]);self.lot.extend([tint]*((len(sections)-1)*n+2));self.count+=1
        def solid(self,tx,ty,z,ww,dd,h,angle,near=True):
            # Stretcher units, headers and closers are solid. Alternate bed courses return at corners.
            q=self.r;u=ww/2;v=dd/2
            cs=cos(angle);sn=sin(angle)
            if near:
                cut=[q.uniform(.0017,.0042)+(q.uniform(.001,.0068) if q.random()<.072 else 0.) for _ in range(4)]
                radius=q.uniform(.0015,.0029)
                # Localised kiln chips along the long exposed edge
                pos=q.uniform(.19,.80);chip=q.uniform(.0015,.0065) if q.random()<.235 else .0
                inward=q.uniform(-.0008,.0008)
                sections=[]
                for index,(off,dz) in enumerate([(radius,0.),(0.,radius),(0.,h-radius),(radius,h)]):
                    a=u-off;b=v-off
                    pts=[(-a+cut[0],-b),(a-cut[1],-b),(a,-b+cut[1]),(a,b-cut[2]),(a-cut[2],b),(-a+cut[3],b),(-a,b-cut[3]),(-a,-b+cut[0])]
                    if ww>.112:
                        p=-a+2*a*pos
                        pts[1:1]=[(p-.011,-b+inward),(p,-b+inward+(chip if index==3 else 0.)),(p+.011,-b+inward)]
                    sections.append([(tx+x*cs-y*sn,ty+x*sn+y*cs,z+dz) for x,y in pts])
            else:
                sections=[]
                for off,dz in [(.002,0.),(0.,.002),(0.,h-.002),(.002,h)]:
                    a=u-off;b=v-off
                    sections.append([(tx+x*cs-y*sn,ty+x*sn+y*cs,z+dz) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]])
            self.prism(sections,.134)
        def panel(self,width,depth,fn,z):
            # Three-dimensional top arris with an occasional small spall
            q=self.r;u=width*.5;v=depth*.5
            damage=[q.uniform(.0024,.0055)+(q.uniform(.004,.012) if q.random()<.077 else 0.) for j in range(4)]
            r=q.uniform(.0026,.0041)
            xp=q.uniform(-.57,.57)*u;spall=q.uniform(.0026,.0074) if q.random()<.24 else 0.
            rings=[]
            for ix,(inset,dz) in enumerate([(0.,-.015),(0.,-r),(.47*r,-.28*r),(r,0.)]):
                a=u-inset;b=v-inset
                pts=[(-a+damage[0],-b),(xp-.014,-b),(xp,-b+(.0 if ix<2 else spall*(ix-1)*.5)),(xp+.012,-b),(a-damage[1],-b),(a,-b+damage[1]),(a,b-damage[2]),(a-damage[2],b),(-a+damage[3],b),(-a,b-damage[3]),(-a,-b+damage[0])]
                rings.append([(*fn(x,y),z+dz) for x,y in pts])
            self.prism(rings,.187)
        def flush(self,name,ma,group):
            if self.count<1:return
            me=bpy.data.meshes.new(name)
            me.from_pydata(self.v,[],self.f);me.materials.append(ma);me.update()
            for nm,vals in [('Lot41',self.lot),('Edge41',self.edge)]:
                att=me.attributes.new(nm,'FLOAT','FACE');att.data.foreach_set('value',np.asarray(vals,np.float32))
            ob=set41(link(me,name,group),False);ob['单元数量']=self.count
            log(name,self.count,len(self.f))
            return self.count
    def joints41(w,number,shift):
        step=w/number
        return [-w/2]+[-w/2+step*(i-.5*shift) for i in range(1,number+shift)]+[w/2]
    def wall41():
        # The main piers have 25 courses. Narrow wall segments terminate inside each buttress.
        total=0
        for sign in [-1,1]:
            for near in [True,False]:
                group=Pieces41((517 if near else 419)+sign)
                q=group.r
                def column(x,y,w,b,h,n):
                    step=h/n
                    for j in range(n):
                        angle=(j%2)*pi/2
                        height=step-.0105+q.uniform(-.0011,.0012)
                        z=b+j*step+(step-height)*.5
                        # The outer pair of bricks continues round the pier, then changes axis on alternate courses.
                        for face in range(4):
                            a=angle+face*pi*.5
                            width=w+.011 if face%2==0 else w-.261
                            pts=joints41(width,max(2,round(width/.356)),(j//2+face//2)%2)
                            for left,right in zip(pts,pts[1:]):
                                depth=.126;u=(left+right)*.5
                                v=-w*.5+depth*.5-.0054+q.uniform(-.00071,.00071)
                                group.solid(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z,right-left-.009,depth,height,a,near)
                def band(x,y,w,d,ang):
                    n=14;step=(2.472-.355)/n
                    for row in range(n):
                        pts=joints41(w,max(3,round(w/.373)),row%2)
                        for side in (-1,1):
                            for lo,hi in zip(pts,pts[1:]):
                                height=step-.0105+q.uniform(-.0016,.0016)
                                pos=(lo+hi)/2;offset=side*(d/2-.055+q.uniform(.00395,.00645))
                                px=x+pos*cos(ang)-offset*sin(ang);py=y+pos*sin(ang)+offset*cos(ang)
                                group.solid(px,py,.355+step*row+(step-height)*.5,hi-lo-q.uniform(.009,.0117),.11,height,ang+(pi if side==1 else 0.),near)
                if near:
                    column(sign*7.6,-80.312,1.316,.48,3.76,25)
                    band(sign*9.39,-81.099,3.874,.469,-sign*.411)
                for i in range(18):
                    if (i<3)!=near:continue
                    x=11.16+i*6.075;w=.87 if i else 1.04
                    column(x*sign,-81.86,w,.37,2.466,16)
                    a=x+w/2-.025;b=x+6.075-.435+.025 if i!=17 else 115.25
                    if b-a>.12:band(sign*(a+b)/2,-81.86,b-a,.515,0.)
                total+=group.flush(('东' if sign==1 else '西')+(' · 门柱、斜墙和近墙' if near else ' · 延伸墙段'),red41,fac41)
        S['41 · 红砖']=total
    wall41()
    def court41():
        walk=Pieces41(2421);q=walk.r
        n=10;W=8.235;w=W/n
        # Maintain the legacy staggered pattern, close the last course against the actual rim.
        first=-37.91;last=-10.611;r=64;d=(last-first)/r
        for j in range(r):
            y=first+(j+.5)*d
            edges=joints41(W,n,j%2)
            for x0,x1 in zip(edges,edges[1:]):
                mid=(x0+x1)*.5
                walk.panel(x1-x0-q.uniform(.010,.013),d-q.uniform(.010,.013),lambda u,v:(mid+u,y+v),.07195+q.uniform(-.00087,.00089))
        # Vary the cuts so each radial approach block terminates beneath the white rim.
        for j in range(2):
            edges=joints41(W,n,j%2)
            for x0,x1 in zip(edges,edges[1:]):
                mid=(x0+x1)*.5
                def trim(u,v):
                    x=mid+u
                    yend=-sqrt(10.087**2-x*x)
                    return x,last+(yend-last)*(j+.5+v)/2
                walk.panel(x1-x0-.011,.967,trim,.072+q.uniform(-.00064,.00064))
        n1=walk.flush('41 · 前庭错缝石板与弧形切口',slab41,pat41)
        disk=Pieces41(457);q=disk.r
        nr=14;span=(10.025-4.076)/nr
        for row in range(nr):
            rad=4.076+(row+.5)*span
            count=round(rad*tau/.831)
            for i in range(count):
                a=tau*(i+.5*(row%2))/count
                def circular(u,v):
                    ang=a+u/rad
                    return (rad-v)*cos(ang),(rad-v)*sin(ang)
                # curved joints, tangent first axis, inward second axis
                disk.panel(tau*rad/count-.012,span-.011,circular,.0874+q.uniform(-.00057,.00057))
        n2=disk.flush('41 · 泉池四周 · 十四圈放射切石（推定）',slab41,pat41)
        S['41 · 直道石板']=n1;S['41 · 喷泉环铺']=n2
    court41()
    log('Study 4.1')


    study41=[
        ('61 · 砖墙与门柱',(10.11,-84.53,1.924),(8.933,-81.196,2.093),36,.011),
        ('71 · 砖面与砂浆',(12.157,-82.907,1.652),(12.79,-82.111,1.591),48,0.),
        ('81 · 前庭树影与长椅',(2.217,-24.624,.781),(1.47,-16.6,.316),34,.031),
        ('91 · 石板近景',(-.881,-18.665,.873),(.184,-17.389,.073),36,0.)]


    extra42=[
        ('201 · 树干与侧光',(5.17,-76.34,1.37),(7.48,-74.75,1.43),51,.003),
        ('211 · 绿篱新梢',(10.235,-69.89,1.04),(11.48,-68.61,.858),51,.01),
        ('221 · 根系与花草',(5.964,-75.93,.34),(7.398,-74.72,.156),40,.013),
        ('231 · 草际',(6.267,-18.548,.249),(6.574,-17.428,.107),49,.005),
        ('241 · 林间仰望',(-2.85,-73.157,1.61),(-6.656,-68.276,6.68),28,.009),
        ('251 · 步道树影',(2.1,-72.427,1.503),(-4.78,-58.63,2.937),27,.043)]

    shots=[
        cam('01 · 前庭全景',(1.3,-29.26,1.88),(-1.1,11,3.2),28,.027),
        cam('11 · 林荫道',(0.6,-79.18,1.61),(9.31,25,2.077),28,.057),
        cam('21 · 正门砖墙',(14.4,-94.76,2.08),(1.15,-80.97,2.51),30,.021),
        cam('31 · 中央拱廊',(0,-54.2,1.72),(0,-39.5,1.72),34,.057),
        cam('41 · 三女神泉',(-.88,-14.65,1.71),(-.42,0,1.99),49,.022),
        cam('51 · 主楼门廊',(1.88,14.3,1.75),(0,28,4),28.5,.016)]
    shots.extend(cam(*c) for c in study41)
    for idx,ca in enumerate(shots):
        S.timeline_markers.new('4.0 / '+ca.name,frame=101+idx*10).camera=ca
        S.timeline_markers.new(ca.name,frame=10*idx+1).camera=ca
    for j,config in enumerate(extra42):
        ca=cam(*config);ca.data.clip_start=.065;shots.append(ca)
        S.timeline_markers.new(ca.name,frame=201+10*j).camera=ca
    for action in bpy.data.actions:
        for fc in (c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves):
            for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
            if fc.data_path not in {'hide_render','hide_viewport'}:fc.modifiers.new('CYCLES')
    S.frame_start=1;S.frame_end=256;hero=shots[1];S.camera=hero;S.frame_set(11)
    S.render.engine='CYCLES'
    S.cycles.samples=192;S.cycles.use_denoising=True;S.cycles.preview_samples=24;S.cycles.use_preview_denoising=True
    S.cycles.max_bounces=7;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=4
    S.cycles.sample_clamp_indirect=8.;S.cycles.adaptive_threshold=.015
    S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='16'
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.18
    # 4.3    Time-of-day relighting extension for the 4.2 court
    import bpy, math, re
    from mathutils import Vector as V
    S=bpy.context.scene
    S.name='特雷森学院 ｜ 4.3 · 光与时刻'
    S.frame_set(11)
    S['版本']='4.3 · 昼夜光照试片，详见 00_DAYLIGHT'
    S['时刻说明']='模型太阳时。美术假设纬度 +35°，赤纬 +8°，X 轴为东。叶季不改变日长。'
    S['光照范围']='第 300 帧自由调光，301 至 588 帧走时。1 至 296 保留原有取景框架，已更新为 4.3 光照。'
    def bylabel(nt,label):return next(n for n in nt.nodes if n.label==label)
    ctrl=S.objects['环境 · 叶季与湿度']
    ctrl.name='环境 · 时间、云量与季节'
    ctrl['时刻']=16.75
    ctrl.id_properties_ui('时刻').update(min=0.,max=24.,precision=2,step=10,description='第 300 帧生效。16.75 表示 16:45')
    ctrl['云量']=.29
    ctrl.id_properties_ui('云量').update(min=0.,max=1.,precision=2,step=1,description='高低云覆盖度和阳光柔化')
    ctrl['雨后湿度']=0.
    ctrl.id_properties_ui('雨后湿度').update(min=0.,max=1.,precision=2,step=1,description='砖墙、石板、草木与道路的含水量')
    ctrl['灯光倍率']=1.
    ctrl.id_properties_ui('灯光倍率').update(min=0.,max=2.0,precision=2,step=1,description='调节随天色开启的庭灯、外墙灯和窗光')
    ctrl['植被湿度']=0.
    ctrl.id_properties_ui('植被湿度').update(min=0.,max=1.,description='额外提高枝叶湿度，取此处与全局雨后湿度的较高值')
    rig=bpy.data.collections.new('15.1 ｜ 天文与调色 · 驱动器');S.collection.children.link(rig)
    def empty(label):
        obj=bpy.data.objects.new(label,None);rig.objects.link(obj);obj.empty_display_size=.035;obj.hide_render=True
        return obj
    tim=empty('43.1 ｜ 实际时刻与天空')
    sol=empty('43.2 ｜ 太阳单位向量')
    wt=empty('43.3 ｜ 光照权重')
    mood=empty('43.4 ｜ 天气与暮光权重')
    def prop(field):return '["'+field+'"]'
    # Drivers use Blender's restricted arithmetic subset. No handlers or external modules on reopening.
    keys={}
    def add(ob,key,expr,i=None):
        assert len(expr)<250,expr
        fc=ob.driver_add(key) if i is None else ob.driver_add(key,i)
        d=fc.driver;d.type='SCRIPTED'
        for var in sorted(set(re.findall(r'\b[a-z]\b',expr))):
            own,att=keys[var]
            q=d.variables.new();q.type='SINGLE_PROP';q.name=var
            q.targets[0].id=own;q.targets[0].data_path=prop(att)
        d.expression=expr
        return fc
    for var,att in [('u','时刻'),('v','云量'),('r','雨后湿度'),('p','植被湿度'),('l','灯光倍率')]:
        keys[var]=ctrl,att
    def derived(ob,var,att,expr):
        ob[att]=0.;add(ob,prop(att),expr);keys[var]=ob,att
    derived(tim,'h','小时','((frame-301)/12.0 if frame>=301 else (u if frame>=300 else (17.333 if fmod(frame,10)==4 else (21.25 if fmod(frame,10)==5 else (8.0 if fmod(frame,10)==6 else 10.5)))))')
    derived(tim,'c','实际云量','v if frame>=300 else (0.94 if fmod(frame,10)==2 else (0.59 if fmod(frame,10)==3 else (0.13 if fmod(frame,10)==5 else (0.11 if fmod(frame,10)==6 else 0.28))))')
    derived(tim,'w','湿度','r if frame>=300 else (1 if fmod(frame,10)==3 else 0)')
    # Relative campus east +X. The zenith, azimuth, projected shadows and sky disc share this direction.
    la=math.radians(35.);de=math.radians(8.)
    L=math.cos(la);B=math.sin(la);D=math.cos(de);E=math.sin(de)
    ha='((h-12)*0.2617993877991494)'
    derived(sol,'x','东向',f'-{D:.10f}*sin({ha})')
    derived(sol,'y','北向',f'{E*L:.10f}-{D*B:.10f}*cos({ha})')
    derived(sol,'z','仰角正弦',f'{E*B:.10f}+{D*L:.10f}*cos({ha})')
    def smooth(s,a,b):
        t='min(max(('+s+'-('+str(a)+'))/'+str(round(b-a,7))+',0.0),1.0)'
        return '(pow('+t+',2)*(3-2*'+t+'))'
    derived(wt,'a','明昼',smooth('z',.064,.585))
    derived(wt,'t','暖霞',smooth('z',-.145,.064)+'*(1-'+smooth('z',.064,.585)+')')
    derived(wt,'n','夜晚','1-'+smooth('z',-.29,-.117))
    derived(wt,'g','云层漫射率',smooth('c',.177,.965))
    derived(wt,'j','启灯率','1-'+smooth('z',-.125,.232))
    derived(wt,'k','太阳能量',smooth('z',-.01,.238))
    derived(mood,'b','蓝调','max(0,1-a-t-n)')
    derived(mood,'d','日照','a*(1-g)')
    derived(mood,'q','阴天','a*g')
    derived(mood,'m','夜灯','l*j')
    derived(mood,'f','红霞','t*(1-0.78*g)')
    # Total clear, cloudy, warm, twilight and night weights sum to one.
    def fmt(v):
        return str(round(float(v),7))
    def palette(v):
        day,cloud,warm,blue,night=v
        return f'({fmt(day)})*d+({fmt(cloud)})*q+({fmt(warm)})*t+({fmt(blue)})*b+({fmt(night)})*n'
    def animate_color(ob,key,pal,count=3,fac=None):
        for i in range(count):
            e=palette([v[i] for v in pal])
            if fac:e='('+e+')*('+fac+')'
            add(ob,key,e,i)
    def remove_old(ob):
        if ob.animation_data:ob.animation_data.action=None
    light=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
    sun=light.data;remove_old(sun);remove_old(light)
    light.name='43 ｜ 太阳 · 高度与方位'
    sun.name='43 ｜ 直射日光'
    moon=bpy.data.lights.new('43 ｜ 清冷月光','SUN'); moon.color=(.451,.604,1.);moon.angle=.103
    mo=bpy.data.objects.new('43 ｜ 月光 · 对向补光',moon);rig.objects.link(mo);mo.location=(-37.,54.,78.)
    for lamp,sign in [(light,1),(mo,-1)]:
        lamp.rotation_mode='XYZ';lamp.rotation_euler=(0,0,0)
        add(lamp,'rotation_euler','acos(min(1,max(-1,z)))' if sign>0 else 'acos(min(1,max(-1,-z)))',0)
        add(lamp,'rotation_euler','atan2(x,-y)' if sign>0 else 'atan2(-x,y)',2)
    add(sun,'energy','(5.7*k+1.65*(1-k)*'+smooth('z',-.01,.105)+')*(1-0.978*g)')
    add(sun,'angle','.022+g*g*.963+t*.032')
    add(sun,'color','1-.109*g',0)
    add(sun,'color','.894-.426*t-.166*max(0,1-k)+.06*g',1)
    add(sun,'color','.768-.559*t-.076*max(0,1-k)+.197*g',2)
    add(moon,'energy','.355*n*(1-.776*g)')
    for ob in list(bpy.data.collections['15 ｜ 庭灯、壁灯与水下灯'].objects):
        ld=ob.data
        watts=ld.animation_data.action.fcurves[0].evaluate(5)
        remove_old(ld)
        add(ld,'energy',fmt(watts)+'*m')
    # Stable zones for warm windows, plus smooth camera haze, vegetation and surface moisture.
    def convert(nt,code):
        ad=nt.animation_data
        if not ad:return
        if code.startswith('canopy') and code[-1].isdigit():
            axes=bylabel(nt,'晨光方向')
            axes.label='动态太阳投影'
            for j,e in enumerate(('x/max(z,0.18)','y/max(z,0.18)','1.0')):
                add(axes.inputs[0],'default_value',e,j)
        for d0 in list(ad.drivers):
            if 'frame%10' in d0.driver.expression:
                dp=d0.data_path;nt.driver_remove(dp)
                add(nt,dp,'max(w,p)')
        if not ad.action:return
        info=[(fc.data_path,fc.array_index,[fc.evaluate(i) for i in range(1,7)]) for fc in ad.action.fcurves]
        remove_old(nt)
        for dp,ix,vals in info:
            v1,v2,v3,v4,v5,v6=vals;obj=nt.path_resolve(dp)
            idx=ix if hasattr(obj,'__len__') else None
            if min(vals)==max(vals):continue
            if v1==v2==v4==v5==0 and v3>0:e='w*'+fmt(v3)
            elif code=='lamp':
                if idx is None:e='.04+9.76*m'
                else:e=fmt(v1)+'+'+fmt(v5-v1)+'*j'
            elif code in ['glass','gl2','at']:
                if v1==0:e='min(1,m)'
                else:e='.348*d+.168*q+.22*t+.133*b+.09*n+1.214*m'
            elif code.startswith('canopy') and v1==1 and v5==0:
                e='k*(1-g)*min(1,max(0,(z-.18)/.29))'
            else:
                blue=v5*.664+v4*.336
                e=palette((v1,v2,v4,blue,v5))
                if code=='composite' and '.inputs[1]' in dp and 'Math' in dp:e='('+e+')+.041*w'
            add(nt,dp,e,idx)
    for material in bpy.data.materials:
        if material.use_nodes:convert(material.node_tree,material.name.split()[0])
    convert(S.node_tree,'composite')


    # Directional, two-stratum sky. Separate environment radiance from visible luminance.
    world=bpy.data.worlds.new('43 ｜ 浮云 · 街灯 · 日月')
    prevworld=S.world;S.world=world;world.mist_settings.start=6.;world.mist_settings.depth=127.;world.mist_settings.falloff='LINEAR'
    if prevworld.users==0:bpy.data.worlds.remove(prevworld)
    world.use_nodes=True
    nt=world.node_tree;nt.nodes.clear()
    def sky43():
        def node(t,x,y,n):
            ob=nt.nodes.new('ShaderNode'+t);ob.location=(x,y);ob.label=n;return ob
        def val(socket,v):
            if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,socket)
            elif isinstance(v,str):add(socket,'default_value',v)
            elif isinstance(v,list):animate_color(socket,'default_value',v)
            else:socket.default_value=v
        def op(x,y,name,fn,a,b=0):
            k=node('Math',x,y,name);k.operation=fn;val(k.inputs[0],a);val(k.inputs[1],b);return k.outputs[0]
        def remap(x,y,name,a,lo,hi,low=0.,high=1.,soft=True):
            k=node('MapRange',x,y,name);k.clamp=True
            if soft:k.interpolation_type='SMOOTHSTEP'
            for j,it in enumerate([a,lo,hi,low,high]):val(k.inputs[j],it)
            return k.outputs[0]
        def mix(x,y,name,f,a,b,fn='MIX'):
            k=node('MixRGB',x,y,name);k.blend_type=fn
            for j,it in enumerate([f,a,b]):val(k.inputs[j],it)
            return k.outputs[0]
        def vec(x,y,label,fn,a,b):
            k=node('VectorMath',x,y,label);k.operation=fn;val(k.inputs[0],a)
            sock=k.inputs['Scale'] if fn=='SCALE' else k.inputs[1]
            if isinstance(b,tuple) and isinstance(b[0],str):
                for j,it in enumerate(b):add(sock,'default_value',it,j)
            else:val(sock,b)
            return k.outputs['Value' if fn=='DOT_PRODUCT' else 'Vector']
        def clouds(x,y,label,field,sc,detail,dist=.16):
            k=node('TexNoise',x,y,label);val(k.inputs['Vector'],field)
            for name,cn in [('Scale',sc),('Detail',detail),('Distortion',dist),('Roughness',.548)]:val(k.inputs[name],cn)
            return k.outputs[0]
        co=node('TexCoord',-3100,160,'天空方向')
        v=vec(-2862,170,'观察向量','SCALE',co.outputs['Normal'],-1.)
        sky=node('SeparateXYZ',-2639,471,'仰角');val(sky.inputs[0],v);alt=sky.outputs[2]
        z=op(-2393,410,'地平线','MAXIMUM',alt,0.)
        above=remap(-2166,558,'地平过渡',alt,-.025,.06)
        vertical=remap(-1990,905,'景深渐变',z,0.,.453)
        horiz=[(1.132,2.125,3.101),(1.38,1.66,1.91),(2.69,.755,.28),(.994,.527,.782),(.062,.129,.331)]
        upper=[(.036,.443,1.57),(.475,.664,.866),(.254,.187,.571),(.071,.086,.414),(.007,.015,.077)]
        col=mix(-1737,960,'大气散射',vertical,horiz,upper)
        hi=remap(-1736,660,'天顶浓度',z,.24,.88,.0,.571)
        col=mix(-1471,954,'天顶蓝',hi,col,[(.006,.134,.537),(.278,.427,.621),(.061,.077,.363),(.011,.024,.143),(.001,.003,.024)])
        dayDot=vec(-2279,1621,'与太阳的夹角','DOT_PRODUCT',v,('x','y','z'))
        nightDot=op(-1964,1339,'月光方向','MULTIPLY',dayDot,-1.)
        grad=remap(-2001,1631,'夕晖',dayDot,.317,1.)
        rose=mix(-1450,1393,'晨霞和夕照','min(1,max(0,0.5+x*1.5))',(1.,.288,.048,1.),(1.,.266,.274,1.))
        glow=op(-1204,1418,'朝夕明度','MULTIPLY',grad,'(1.45*f+.84*b)*(1-g*.5)')
        col=mix(-954,1206,'余晖',glow,col,rose,'ADD')
        for iy,dp,label,shine,disk,rad in [(2174,dayDot,'日','(1-g*.86)*min(1,max(0,(z+.059)*13))','(35.0+18*k)*(1-.995*g)',.999832),(3072,nightDot,'月','n*(1-.86*g)','3.25*n*(1-.966*g)',.999891)]:
            near=op(-1627,iy,label+'方向','MAXIMUM',dp,0.)
            halo=op(-1368,iy,label+'晕','POWER',near,45. if label=='日' else 128.)
            soft=op(-1110,iy,label+'边色','MULTIPLY',halo,shine)
            flare=mix(-864,iy,label+'光扩散',1.,(0,0,0,1),(2.9,1.674,.688,1) if label=='日' else (.131,.193,.42,1))
            col=mix(-524,iy,label+'光晕',soft,col,flare,'ADD')
            edge=remap(-1382,iy+291,label+'轮廓',dp,rad-.000028,rad+.000021)
            lum=op(-1097,iy+314,'圆盘亮度','MULTIPLY',edge,disk)
            disc=vec(-697,iy+307,label+'盘','SCALE',(1.,.848,.573) if label=='日' else (.79,.902,1.),lum)
            col=mix(-202,iy,label+'盘光',1.,col,disc,'ADD')
        star=node('TexVoronoi',-1785,3738,'星点散布');star.feature='F1';star.inputs['Scale'].default_value=69;val(star.inputs[0],v)
        pin=remap(-1455,3790,'星等',star.outputs[0],.008,.082,1.,0.)
        intensity=op(-1168,3748,'星点色温','MULTIPLY',pin,star.outputs['Color'])
        sh=op(-845,3707,'暮光隐星','MULTIPLY',intensity,'n*(1-g*.98)')
        col=mix(121,2655,'星空',sh,col,(1.239,1.486,2.19,1.),'ADD')
        # Project onto two cloud decks. Different speeds, gradients and detail avoid a stationary dome.
        denom=op(-2020,-134,'远端压缩','ADD',z,.135)
        inv=op(-1808,-211,'云层深度','DIVIDE',.996,denom)
        pl=vec(-1609,-238,'云层投影','SCALE',v,inv)
        p=vec(-1344,-346,'积云平面','MULTIPLY',pl,(1.,1.,.041))
        p=vec(-1108,-372,'低层平流','ADD',p,('1.3*cos(h*.261799388)','2.16*sin(h*.261799388)','1.47'))
        high=vec(-1337,-1201,'高层风切','MULTIPLY',pl,(.365,2.716,.149))
        high=vec(-1090,-1186,'高层平流','ADD',high,('1.88*sin(h*.261799388)','-.964*cos(h*.261799388)','5.67'))
        veil=clouds(-827,-1179,'高层卷云',high,1.243,4.1,.228)
        lace=remap(-541,-1115,'轻薄卷云',veil,'.578-.15*c','.762-.145*c',0.,.492)
        cloudWhite=[(3.115,4.246,5.319),(.916,1.146,1.329),(2.345,.925,.483),(.585,.386,.788),(.051,.094,.192)]
        col=mix(474,2048,'卷云透色',lace,col,cloudWhite)
        cumulus=clouds(-796,-327,'积云',p,1.253,5.28,.167)
        softness=remap(-437,-290,'低云覆盖',cumulus,'.659-c*.377','.714-c*.362',0.,.986)
        density=remap(-436,-615,'云体厚度',cumulus,'.661-c*.331','.79-c*.215')
        c1=mix(144,-368,'云底灰蓝',density,cloudWhite,[(.924,1.805,2.963),(.452,.583,.776),(.433,.227,.448),(.091,.12,.322),(.014,.029,.107)])
        edge=remap(-74,-726,'积云镶边',density,0.0,.326,1.,0.)
        lit=op(236,-795,'逆光','MULTIPLY',grad,edge)
        silver=op(476,-579,'暖色亮边','MULTIPLY',lit,'(1-.895*g)*(a+f+.234*b)')
        c2=mix(709,-184,'云边光',silver,c1,(1.228,.633,.23,1),'ADD')
        col=mix(1010,1731,'积云掩日',softness,col,c2)
        broad=mix(1050,1154,'阴天气溶胶','g*.59',col,[(.78,.999,1.4),(.765,1.028,1.18),(.528,.466,.555),(.243,.283,.45),(.025,.047,.129)])
        col=mix(1310,1272,'地平线雾带',above,horiz,broad)
        # Reflections retain sky colour. Diffuse radiance is calibrated separately, avoiding fireflies at the sun disc.
        env=mix(-1181,-1854,'上下天光',z,
           [(.483,.706,1.113),(.79,.917,1.086),(.924,.468,.368),(.275,.263,.598),(.044,.077,.212)],
           [(.219,.398,.894),(.666,.812,1.04),(.268,.348,.76),(.119,.207,.527),(.021,.035,.136)])
        over=mix(-954,-1899,'阴天漫反射','g*(.676*t+.277*b)',env,(.51,.57,.671,1.))
        bg=node('Background',-508,-1861,'天空照度');val(bg.inputs[0],over);val(bg.inputs[1],'.778*d+1.194*q+.658*t+.716*b+.731*n')
        skybg=node('Background',1714,998,'可见天穹');val(skybg.inputs[0],col)
        path=node('LightPath',373,-1619,'光线类型')
        refl=op(737,-1520,'水面与玻璃','MULTIPLY',path.outputs['Is Glossy Ray'],'.287+.324*w')
        vis=op(1097,-1117,'抬头与倒影','MAXIMUM',refl,path.outputs['Is Camera Ray'])
        mx=node('MixShader',2008,88,'独立天空与间接光')
        val(mx.inputs[0],vis);val(mx.inputs[1],bg.outputs[0]);val(mx.inputs[2],skybg.outputs[0])
        worldout=node('OutputWorld',2324,97,'世界输出');val(worldout.inputs[0],mx.outputs[0])
    sky43()


    # Atmospheric skyline, not a survey of neighbouring buildings
    def skyline43():
        from math import tau,sin,cos
        import random
        far=bpy.data.collections.new('15.2 ｜ 远山与林线 · 氛围假设 G09');S.collection.children.link(far)
        def ridge(j,r,h,w,albedo):
            rand=random.Random(30461+j)
            n=8192
            waves=[(rand.randrange(freq,2*freq),amp*w,rand.random()*tau) for freq,amp in [(3,.29),(6,.28),(11,.193),(21,.094),(38,.051),(86,.035),(167,.018),(301,.011)]]
            verts=[];faces=[]
            for i in range(n):
                a=tau*i/n
                peak=h+sum(k*sin(a*f+d) for f,k,d in waves)
                if j>=3:peak+=.49*math.sin(154*a)+.23*math.cos(223*a)+.31*math.sin(a*399)+.135*math.cos(760*a)+.54*rand.random()
                else:peak+=.72*rand.random()
                radius=(r+440 if j<3 else 655+(6-j)*36)
                verts.extend([(radius*cos(a),radius*sin(a),z) for z in (-9,peak)])
                u=2*i;v=2*((i+1)%n);faces.append((u,u+1,v+1,v))
            title='G09 · '+['云岭','远山','青黛山脊','远林','近林','侧林','北林'][j]
            mesh=bpy.data.meshes.new(title);mesh.from_pydata(verts,[],faces);mesh.update()
            ob=bpy.data.objects.new(title,mesh);far.objects.link(ob)
            ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_transmission=False;ob.visible_volume_scatter=False
            mat=bpy.data.materials.new(title);mat.use_nodes=True;mat.cycles.emission_sampling='NONE'
            nt=mat.node_tree;nt.nodes.clear()
            em=nt.nodes.new('ShaderNodeEmission')
            e=nt.nodes.new('ShaderNodeOutputMaterial');e.location=(280.,0.);nt.links.new(em.outputs[0],e.inputs['Surface'])
            animate_color(em.inputs[0],'default_value',albedo)
            mesh.materials.append(mat)
        ridge(0,705,57,57,[(.427,.949,1.586),(.714,.989,1.249),(1.612,.576,.519),(.442,.319,.649),(.036,.068,.212)])
        ridge(1,530,36,35,[(.306,.698,1.177),(.451,.693,.879),(.866,.401,.441),(.239,.211,.447),(.021,.033,.139)])
        ridge(2,389,21,15,[(.171,.506,.762),(.296,.445,.61),(.502,.231,.309),(.109,.138,.332),(.009,.024,.068)])
        ridge(3,284,14.6,5,[(.146,.437,.321),(.18,.354,.376),(.267,.141,.184),(.039,.064,.209),(.007,.018,.048)])
        ridge(4,177,12.4,4.1,[(.089,.296,.185),(.113,.239,.241),(.119,.082,.119),(.023,.038,.084),(.003,.009,.033)])
        ridge(5,152,8.5,3.1,[(.039,.171,.095),(.075,.16,.174),(.057,.042,.068),(.012,.016,.039),(.002,.005,.022)])
        ridge(6,134,9.4,2.1,[(.061,.215,.084),(.091,.197,.158),(.09,.071,.068),(.017,.022,.047),(.003,.007,.024)])
    skyline43()

    def camera43(f,name,pos,target,lens,shift=0):
        ca=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,ca); S.camera.users_collection[0].objects.link(o)
        o.location=pos;o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
        ca.lens=lens;ca.shift_y=shift;ca.clip_start=.12;ca.clip_end=1800
        S.timeline_markers.new(name,frame=f).camera=o
        return o
    front43=camera43(261,'17 · 钟塔与云海',(28,-22,14),(0,36,22),31,.04)
    west43=camera43(271,'18 · 西天暮色',(47,21,22),(-2,31.5,30),33,.045)
    east43=camera43(281,'19 · 破晓晨钟',(-47,21,22),(2,31.5,30),33,.045)
    low43=camera43(291,'20 · 泉畔',(-11,-15,2.1),(0,22,10.5),23)
    ctrl['时刻']=17.5;ctrl['云量']=.33;ctrl.update_tag()
    S.render.fps=24;S.render.fps_base=1
    S.frame_end=589
    S.timeline_markers.new('自由光照与 24 小时循环',frame=300).camera=front43
    S.camera=front43;S.frame_set(300)
    bpy.context.view_layer.update()

    hero=S.camera
    # 4.4    Precipitation, surface water and snow. All time dependencies use simple expressions.
    import bpy,math,random,re
    from math import sin,cos,pi,tau
    from mathutils import Vector as V
    S=bpy.context.scene
    ctrl=S.objects['环境 · 时间、云量与季节']
    S.name='特雷森学院 ｜ 4.4 · 雨雪与泉水'
    S['版本']='4.4 · 主轴气象切片，见 00_WEATHER'
    S['光照范围']='300 自由调光。301–588 昼夜循环。590–877 保持时刻的气象循环。'
    for var,att,tip,v0 in [('i','雨量','三维雨线、地面与池水的滴落涟漪。雨会提高全局湿度。',.6),('o','飘雪','随风飘落的雪片密度。',0.),('e','积雪','路边堆积和不同表面的留雪量。',0.),('s','水波','喷泉环瀑产生的行波与风纹。',.68)]:
        ctrl[att]=v0;ctrl.id_properties_ui(att).update(min=0.,max=1.,precision=2,step=1,description=tip)
        keys[var]=ctrl,att
    tim=keys['h'][0]
    for v,expr in [('h','(u if frame>=590 else '+next(d for d in tim.animation_data.drivers if d.data_path==prop('小时')).driver.expression+')'),('w','max(r,i) if frame>=300 else (1 if fmod(frame,10)==3 else 0)')]:
        att=keys[v][1];tim.driver_remove(prop(att));add(tim,prop(att),expr)
    def put44(c,n,vs,fs=None,material=None):
        d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs or []);d.update()
        if material:d.materials.append(material)
        ob=bpy.data.objects.new(n,d);c.objects.link(ob);return ob
    def sub44(n,root=None):
        c=bpy.data.collections.new(n);(root or S.collection).children.link(c);return c
    weather44=sub44('17 ｜ 雨雪与水体   ·   4.4')
    air44=sub44('17.1 ｜ 降水 · 真实空间',weather44)
    water44=sub44('17.2 ｜ 两级水池与落雨波',weather44)
    banks44=sub44('17.3 ｜ 积雪 · 风积与清扫边界',weather44)
    originals44=sub44('17.4 ｜ 粒子原型 · 引用',weather44)
    def visible44(ob,expr):
        for name in ['hide_render','hide_viewport']:add(ob,name,expr)
    def material44(n):
        mat=bpy.data.materials.new(n);mat.use_nodes=True
        mat.cycles.emission_sampling='NONE'
        return mat
    class Nodes44:
        def __init__(self,tree):self.nt=tree
        def set(self,sk,v):
            if isinstance(v,bpy.types.NodeSocket):self.nt.links.new(v,sk)
            elif isinstance(v,str):add(sk,'default_value',v)
            elif v is not None:sk.default_value=v
        def node(self,k,n,x,y,values=()):
            if not k.startswith(('Node','Function','Geometry')):k='ShaderNode'+k
            m=self.nt.nodes.new(k);m.label=n;m.location=(x*211,y*202)
            for a,b in enumerate(values):self.set(m.inputs[a],b)
            return m
        def op(self,n,x,y,kind,a,b=None,c=None):
            m=self.node('Math',n,x,y);m.operation=kind
            for j,value in enumerate((a,b,c)):self.set(m.inputs[j],value)
            return m.outputs[0]
        def vec(self,n,x,y,kind,a,b=None):
            m=self.node('VectorMath',n,x,y);m.operation=kind;self.set(m.inputs[0],a);self.set(m.inputs['Scale'] if kind=='SCALE' else m.inputs[1],b)
            return m.outputs['Value' if kind in ('DOT_PRODUCT','LENGTH','DISTANCE') else 'Vector']
        def mix(self,n,x,y,F,A,B):
            return self.node('MixRGB',n,x,y,(F,A,B)).outputs[0]
        def range(self,n,x,y,a,start,end,lo=0.,hi=1.):
            m=self.node('MapRange',n,x,y,(a,start,end,lo,hi));m.interpolation_type='SMOOTHSTEP';m.clamp=True
            return m.outputs[0]
        def grain(self,n,x,y,a,k,l,phase=None):
            m=self.node('TexNoise',n,x,y);m.noise_dimensions='4D' if phase is not None else '3D'
            for tag,v in [('Vector',a),('W',phase),('Scale',k),('Detail',l),('Roughness',.59)]:
                if v is not None:self.set(m.inputs[tag],v)
            return m.outputs[0]
        def attr(self,n,x,y):
            m=self.node('GeometryNodeInputNamedAttribute',n,x,y);m.data_type='FLOAT';m.inputs['Name'].default_value=n
            return m.outputs['Attribute']
    phase44='((frame-301)*.02181661564992912)'
    def mist44(n,tint,opacity,energy,end):
        mat=material44(n);m=Nodes44(mat.node_tree);m.nt.nodes.clear()
        eye=m.node('CameraData','观察距离',-5,1).outputs['View Distance']
        far=m.range('远处融入空气',-4,2,eye,end*.45,end,1.,0.)
        near=m.range('近镜淡出',-4,0,eye,.38,1.7,0.,opacity)
        amount=m.op('可见度',-3,1,'MULTIPLY',far,near)
        blur=m.node('BsdfTransparent','光隙',-2,0)
        glow=m.node('Emission','天空与灯色',-2,-1,(tint,energy))
        comb=m.node('MixShader','光线散射',-1,1,(amount,blur.outputs[0],glow.outputs[0]))
        m.node('OutputMaterial','输出',0,1,(comb.outputs[0],))
        return mat
    def proto44(n,mat,vs,fs):
        ob=put44(originals44,n,vs,fs,mat);ob.hide_render=True;ob.hide_set(True)
        return ob
    def streak44():
        mat=mist44('44 · 雨滴高光',(.62,.819,1.,1.),.585,'2.25*a+1.72*t+1.24*b+.817*n',34)
        v=[];f=[]
        for j,(z,r) in enumerate([(-.135,.00036),(-.083,.0049),(.029,.0031),(.116,.00024)]):
            for i in range(4):
                a=i*pi*.5;v.append((cos(a)*r-z*.16,sin(a)*r+z*.06,z))
                if j:
                    u=j*4+i;k=j*4+(i+1)%4;f.append((u-4,k-4,k,u))
        return proto44('原型 · 锥形雨迹',mat,v,f)
    def ice44():
        mat=mist44('44 · 水晶雪',(.934,.973,1.,1.),.96,'3.42*a+2.9*t+1.68*b+.995*n',41)
        v=[(.0,.0,.014),(.0,.0,-.014)];f=[]
        for i in range(8):
            a=i*pi*.25;v.append((.019*cos(a),.019*sin(a),.003*sin(3*a)))
            f.extend([(0,2+i,2+(i+1)%8),(1,2+(i+1)%8,2+i)])
        return proto44('原型 · 雪晶',mat,v,f)
    def ring44():
        mat=mist44('44 · 雨圈碎光',(.623,.833,.997,1.),.53,'1.72*a+1.52*t+.949*b+.79*n',21)
        m=Nodes44(mat.node_tree)
        gain=next(v for v in m.nt.nodes if v.type=='MIX_SHADER').inputs[0]
        attr=m.node('Attribute','波龄',-6,-2);attr.attribute_name='余波'
        gainByTime=m.op('消散',-4,-1,'MULTIPLY',gain.links[0].from_socket,attr.outputs['Fac'])
        m.set(gain,gainByTime)
        v=[];f=[]
        for i in range(40):
            a=i*tau/40;d=.112+.002*sin(a*5)+.001*cos(a*8)
            for r,z in [(d-.0048,0.),(d,.0038),(d+.0038,.0002)]:v.append((r*cos(a),r*sin(a),z))
            p=i*3;q=(i+1)%40*3
            if i not in [5,9,10,13,25,26,27,28,34]:f.extend([(p,q,q+1,p+1),(p+1,q+1,q+2,p+2)])
        return proto44('原型 · 残弧毛细波',mat,v,f)
    def airfield44(name,kind,points,ref):
        isring=kind=='ring';snow=kind=='snow'
        ob=put44(water44 if isring else air44,name,[v[:3] for v in points])
        bound='o' if snow else 'i'
        visible44(ob,'frame<300 or '+bound+'<.001')
        ob.visible_shadow=False;ob.visible_glossy=False;ob.visible_diffuse=False;ob.visible_transmission=False
        for j,s in enumerate(['初相','周期','大小','选择','落差']):
            att=ob.data.attributes.new(s,'FLOAT','POINT');att.data.foreach_set('value',[v[3+j] for v in points])
        ng=bpy.data.node_groups.new(name+' · 288 帧','GeometryNodeTree')
        ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        m=Nodes44(ng);M=m.op
        src=m.node('NodeGroupInput','落点',-9,5);out=m.node('NodeGroupOutput','可见粒子',6,5)
        seed=m.attr('初相',-9,2);speed=m.attr('周期',-9,0);size=m.attr('大小',-4,-5);threshold=m.attr('选择',-9,7)
        count=M('每滴相位',-7,0,'MULTIPLY_ADD',speed,'(frame-301)/288.',seed)
        age=M('连续循环',-6,0,'FRACT',count)
        selected=M('随密度增减',-6,7,'LESS_THAN',threshold,bound)
        if isring:
            span=M('着地后时间',-4,2,'DIVIDE',age,speed)
            t=M('水纹寿命',-3,1,'MULTIPLY',span,23.)
            alive=M('消散',-2,7,'LESS_THAN',t,1.)
            selected=M('活动雨圈',0,7,'MULTIPLY',selected,alive)
            scale=M('径向展开',-1,1,'SQRT',t)
            sc=M('不同波长',0,-1,'MULTIPLY',scale,size)
            vert=M('高度衰减',-1,-3,'SUBTRACT',1.,t)
            scale=m.node('CombineXYZ','波形',1,0,(sc,sc,vert)).outputs[0]
            store=m.node('GeometryNodeStoreNamedAttribute','生命周期',1,8);store.domain='POINT';store.data_type='FLOAT'
            m.set(store.inputs['Geometry'],src.outputs[0]);store.inputs['Name'].default_value='余波'
            m.set(store.inputs['Value'],m.range('碎光消退',0,9,t,.0,1.,1.,0.))
            pos=store.outputs[0]
        else:
            remain=M('剩余行程',-5,1,'SUBTRACT',1.,age)
            h=M('高度',-4,2,'MULTIPLY',remain,m.attr('落差',-6,3))
            dx=M('侧风',-3,2,'MULTIPLY',h,-.29 if snow else -.16)
            dy=M('纵深',-3,0,'MULTIPLY',h,.12 if snow else .06)
            if snow:
                theta=M('旋摆相位',-4,-2,'MULTIPLY',age,12.56637)
                vx=M('涡流东',-3,-2,'SINE',theta);vy=M('涡流北',-3,-3,'COSINE',theta)
                dx=M('慢旋',-2,2,'MULTIPLY_ADD',vx,.39,dx)
                dy=M('横漂',-2,0,'MULTIPLY_ADD',vy,.43,dy)
            offset=m.node('CombineXYZ','随风下落',-1,2,(dx,dy,h)).outputs[0]
            move=m.node('GeometryNodeSetPosition','沿轨迹移动',0,5);m.set(move.inputs[0],src.outputs[0]);m.set(move.inputs['Offset'],offset)
            pos=move.outputs[0]
            scale=m.node('CombineXYZ','尺寸',1,-1,(size,size,size)).outputs[0]
        info=m.node('GeometryNodeObjectInfo','粒子外形',1,3);info.inputs['Object'].default_value=ref
        inst=m.node('GeometryNodeInstanceOnPoints','按密度实例化',3,5)
        for k,v in [('Points',pos),('Selection',selected),('Instance',info.outputs['Geometry']),('Scale',scale)]:m.set(inst.inputs[k],v)
        real=m.node('GeometryNodeRealizeInstances','合批',5,5);m.set(real.inputs[0],inst.outputs[0]);m.set(out.inputs[0],real.outputs[0])
        ob.modifiers.new(name,'NODES').node_group=ng;ob['候选落点']=len(points)
        return ob
    def precipitation44():
        q=random.Random(440017)
        for snow,count in [(False,85000),(True,43500)]:
            row=[];drops=[]
            for k in range(count):
                rooftop=k%9==0
                x=q.uniform(-63,66) if rooftop else q.uniform(-26,29)
                y=q.uniform(-27,52) if rooftop else q.uniform(-100,26)
                r=math.hypot(x,y)
                ht=(29 if rooftop else (14 if snow else 20))
                pad=.072 if -78.6<y<-10.3 and abs(x)<(5.94 if y<-44.8 else 4.1) else (.093 if r<10.04 else .026)
                if r<3.81:pad=.306 if r>1.8 else .666
                elif -42.1<y<-37 and abs(x)<6:pad=5.3
                elif y<-80 and abs(x)>9 and y>-84:pad=3.5
                cycle=q.choice([1,1,2] if snow else [4,5,6,7])
                if rooftop:pad=17.9
                zone=[x,y,pad,q.random(),cycle,.53+q.random()**1.8*(1.12 if snow else .84),q.random(),ht]
                row.append(zone)
                if snow or rooftop:continue
                if abs(pad-.306)<.001 or (pad==.072 and y<-45.1) or (-37<y<-10.4 and pad==.072) or (4.23<r<9.94 and pad==.093):
                    z=.309 if pad>.25 else (.089 if pad>.08 else .0758)
                    drops.append([x,y,z,zone[3],cycle,.4+q.random(),zone[6],0.])
            if not snow:
                airfield44('雨 · 分层风迹','rain',row,streak44())
                airfield44('雨 · 泉池与步道毛细圈','ring',drops,ring44())
            else:airfield44('雪 · 横风与涡流','snow',row,ice44())
    precipitation44()

    def waterSurface44():
        mat=material44('44 · 泉池 ｜ 风纹、回波与折光')
        m=Nodes44(mat.node_tree);nt=m.nt;nt.nodes.clear()
        output=m.node('OutputMaterial','泉水',6,4)
        shade=m.node('BsdfPrincipled','青釉水层',4,4)
        m.set(output.inputs[0],shade.outputs[0])
        pos=m.node('NewGeometry','世界位置',-10,1).outputs['Position']
        drift=m.node('CombineXYZ','风向位移',-9,0,('.42*cos('+phase44+')','.38*sin('+phase44+')',0.)).outputs[0]
        v=m.vec('浅层扰动',-8,2,'ADD',pos,drift)
        loc=m.vec('细流拉伸',-7,2,'MULTIPLY',v,(.68,1.45,1.))
        a=m.grain('镜面波',-6,2,loc,5.17,2.8,'1.3*sin('+phase44+')')
        b=m.grain('水底光斑',-4,5,v,3.3,2.49)
        tint=m.range('波峰光斑',-2,6,b,.405,.625)
        col=m.mix('深青与冰蓝',0,6,tint,(.026,.23,.311,1),(.115,.552,.68,1))
        m.set(shade.inputs['Base Color'],col);m.set(shade.inputs['Emission Color'],col)
        m.set(shade.inputs['Emission Strength'],'.067+.105*n')
        for name,val in [('Roughness',.106),('Metallic',.285),('IOR',1.335),('Coat Weight',.92),('Coat Roughness',.046),('Coat IOR',1.339),('Transmission Weight',.162)]:m.set(shade.inputs[name],val)
        bump=m.node('Bump','风过水面',-2,2)
        for k,val in [('Strength','.38*s'),('Distance',.036),('Height',a)]:m.set(bump.inputs[k],val)
        for key in ['Normal','Coat Normal']:m.set(shade.inputs[key],bump.outputs[0])
        for k,(ri,ro,base,n,f) in enumerate([(1.814,3.828,.3035,528,92),(.947,1.776,.671,256,44)]):
            vs=[];fs=[];deltas=[[] for _ in range(4)]
            for j in range(f+1):
                r=ri+(ro-ri)*j/f;w=(r-ri)/(ro-ri)
                for l in range(n):
                    a=tau*l/n;x=r*cos(a);y=r*sin(a)
                    vs.append((x,y,base))
                    if j:
                        p=j*n+l;q=j*n+(l+1)%n;fs.append((p-n,p,q,q-n))
                    p1=29*r+.59*sin(8*a+2*r)+.19*cos(a*17)
                    p2=43*r-1.408*cos(5*a+4*r)+.403*sin(11*a+8*r)
                    amp=(.0021+.0063*math.exp(-3.*w))*(1. if not k else .51)
                    for i,amt in enumerate((sin(p1)*amp,cos(p1)*amp,.00293*cos(p2),.00293*sin(p2))):
                        deltas[i].extend((x,y,base+amt))
            obj=put44(water44,'44 · '+('外池' if not k else '上池')+'传波网格',vs,fs,mat)
            obj.data.polygons.foreach_set('use_smooth',[True]*len(fs));obj.shape_key_add(name='静水')
            for i,rate in enumerate(['cos(22*','-sin(22*','cos(17*','-sin(17*']):
                key=obj.shape_key_add(name=['出射 · 正弦','出射 · 余弦','回波 · 正弦','回波 · 余弦'][i],from_mix=False)
                key.slider_min=-1.;key.data.foreach_set('co',deltas[i]);add(key,'value','s*'+rate+phase44+')')
        # Moving highlights travel downstream on the original sculpted water ribbons.
        for material in list(bpy.data.materials):
            code=material.name.split()[0]
            if code not in ['rill','spray','foam']:continue
            m=Nodes44(material.node_tree);p=next(k for k in m.nt.nodes if k.type=='BSDF_PRINCIPLED')
            pos=m.node('NewGeometry','流面坐标',-9,-9).outputs[0]
            phase=m.vec('水柱方向',-8,-9,'MULTIPLY',pos,(4.,4.,2.7))
            v=m.grain('碎光',-6,-9,phase,4.,1.52)
            height=m.node('SeparateXYZ','水位',-7,-7,(pos,)).outputs[2]
            a=m.op('流水相位',-5,-7,'MULTIPLY_ADD',height,16.3,'17*'+phase44)
            a=m.op('水舌错落',-4,-8,'MULTIPLY_ADD',v,14.,a)
            a=m.op('光纹',-3,-8,'SINE',a)
            mask=m.range('流光线',-2,-8,a,.35,.953)
            mask=m.op('流量',-1,-8,'MULTIPLY',mask,'s')
            old=p.inputs['Emission Color'];src=old.links[0].from_socket if old.links else tuple(old.default_value)
            m.set(old,m.mix('飞珠',0,-8,mask,src,(2.22,3.18,3.9,1.)))
        # Each water curtain keeps a broad refracting base with narrow moving ridges.
            trans=p.inputs['Transmission Weight']
            m.set(trans,.58 if code=='rill' else (.46 if code=='spray' else .126))
            m.set(p.inputs['Metallic'],.102 if code=='rill' else .086)
            m.set(p.inputs['IOR'],1.333);m.set(p.inputs['Roughness'],.082 if code=='rill' else .14)
            m.set(p.inputs['Base Color'],m.mix('水丝反射',2,-8,mask,(.072,.356,.5,1.),(.721,.945,1.,1.)))
            bulge=m.node('Bump','凹凸水舌',-1,-10,(.31,.01,a))
            m.set(p.inputs['Normal'],bulge.outputs[0])
        # Break up the fixed splash beads by lifting adjacent beads at different times.
        for spray in [v for v in S.objects if v.name.startswith('罐口水束与飞沫')]:
            mesh=spray.data;pts=list(mesh.vertices)
            if len(pts)<2550:continue
            start=len(pts)-85*30
            spray.shape_key_add(name='落水');seed=random.Random(len(spray.name)+start)
            for l in range(2):
                key=spray.shape_key_add(name=['水珠纵向','水珠侧向'][l],from_mix=False)
                key.slider_min=-1.
                rng=random.Random(771+start)
                for j in range(85):
                    theta=rng.random()*tau;ang=rng.random()*tau;scale=rng.uniform(.37,1)
                    dz=sin(theta+pi*.5*l)
                    off=V((.052*cos(ang)*dz,.063*sin(ang)*dz,.155*cos(theta+pi*.5*l)))*scale
                    for ix in range(start+j*30,start+j*30+30):key.data[ix].co=pts[ix].co+off
                add(key,'value','s*'+('cos' if not l else 'sin')+'(29*'+phase44+')')
    waterSurface44()

    def snow44():
        tree=bpy.data.node_groups.new('44 · 留雪与清扫痕迹','ShaderNodeTree')
        for n,t in [('原表面','NodeSocketShader'),('路心','NodeSocketFloat'),('受雪率','NodeSocketFloat')]:
            tree.interface.new_socket(name=n,in_out='INPUT',socket_type=t)
        tree.interface.new_socket(name='表面',in_out='OUTPUT',socket_type='NodeSocketShader')
        m=Nodes44(tree);M=m.op
        source=m.node('NodeGroupInput','材质类型',-11,6);out=m.node('NodeGroupOutput','受雪后',5,3)
        geo=m.node('NewGeometry','表面朝向',-11,2);pos=geo.outputs[0]
        up=m.vec('坡度',-9,3,'DOT_PRODUCT',geo.outputs['True Normal'],(0.,0.,1.))
        slope=m.range('向上积雪',-7,4,up,.103,.743)
        broad=m.grain('吹雪带',-9,1,pos,.807,3.88)
        flakes=m.grain('冰粒',-9,-2,pos,139.,2.47)
        mottled=m.grain('雪团',-9,-5,pos,5.31,4.15)
        offset=M('松软积雪',-7,1,'MULTIPLY_ADD',broad,.92,-.457)
        factor=M('碎边',-7,-1,'MULTIPLY_ADD',mottled,.634,-.314)
        var=M('积雪差异',-6,1,'ADD',offset,factor)
        coord=m.node('SeparateXYZ','路心',-9,8,(pos,))
        ax=M('中线距离',-8,8,'ABSOLUTE',coord.outputs[0])
        width=M('不齐的边缘',-7,8,'MULTIPLY_ADD',var,3.36,ax)
        start=m.range('清扫宽度',-7,10,coord.outputs[1],-47,-39,5.01,3.04)
        d=M('清扫区域',-6,8,'SUBTRACT',width,start)
        plow=m.range('足迹磨蚀',-5,8,d,-2.11,.79,1.,0.)
        swept=M('只清扫道路',-4,8,'MULTIPLY',source.outputs[1],plow)
        depth=M('积雪深度',-4,5,'MULTIPLY',source.outputs[2],'e if frame>=300 else 0')
        strength=M('坡面附着',-3,5,'MULTIPLY',depth,slope)
        shape=M('雪面分布',-2,6,'ADD',strength,var)
        final=M('路心薄雪',-1,6,'MULTIPLY_ADD',swept,-.724,shape)
        layer=m.range('沉积',0,6,final,.318,.59)
        alpha=m.range('初雪界线',-1,8,strength,.045,.259)
        mask=M('留雪',1,6,'MULTIPLY',layer,alpha)
        tint=m.range('雪粒阴影',-5,-2,broad,.267,.753)
        tint=m.mix('冷白与浅蓝',-3,-2,tint,(.631,.781,1.,1.),(.976,.987,1.,1.))
        ice=m.range('细冰反光',-5,-5,flakes,.641,.704,0.,.88)
        tint=m.mix('冰晶亮点',-1,-2,ice,tint,(1.36,1.53,1.76,1.))
        low=m.node('Bump','细雪团',-4,0,(.45,.014,mottled))
        micro=m.node('Bump','粒状结晶',-2,0,(.251,.00134,flakes,low.outputs[0]))
        bs=m.node('BsdfPrincipled','漫射雪面',1,2)
        for field,v in [('Base Color',tint),('Roughness',.672),('Normal',micro.outputs[0]),('IOR',1.319),('Sheen Weight',.16),('Sheen Roughness',.43)]:m.set(bs.inputs[field],v)
        layered=m.node('MixShader','原材质加覆雪',3,4,(mask,source.outputs[0],bs.outputs[0]));m.set(out.inputs[0],layered.outputs[0])
        # The final rings of the leader taper inside the fork. Keep its hidden end
        # free of snow, feather cover on the continuous bark normal of each limb.
        for mesh in list(bpy.data.meshes):
            if ' · 主干' not in mesh.name or not mesh.name.startswith(('林荫道','庭树','林缘')):continue
            n=16 if mesh.name.startswith('林缘') else 88
            weights=[0.0]*(n*17)+[1.0]*(len(mesh.vertices)-n*17)
            att=mesh.attributes.new('winter_branch_44','FLOAT','POINT')
            att.data.foreach_set('value',weights)
        btree=tree.copy();btree.name='44 · 枝干覆雪 · 平滑轮廓'
        bm=Nodes44(btree)
        def bn(label):return next(it for it in btree.nodes if it.label==label)
        bm.set(bn('坡度').inputs[0],bn('表面朝向').outputs['Normal'])
        bn('向上积雪').inputs[1].default_value=.218
        bn('向上积雪').inputs[2].default_value=.922
        attr=bm.node('Attribute','主干分杈',-7,13);attr.attribute_name='winter_branch_44'
        diff=bm.grain('湿树皮',-6,14,bn('表面朝向').outputs[0],14.24,3.75)
        crystal=bm.range('细雪附着',-5,14,diff,.216,.746,.52,1.07)
        branch=bm.op('过滤主干末端',-4,13,'MULTIPLY',attr.outputs['Fac'],crystal)
        weight=bm.op('朝上部分',-3,13,'MULTIPLY',bn('向上积雪').outputs[0],branch)
        bm.set(bn('坡面附着').inputs[1],weight)
        for mat in list(bpy.data.materials):
            code=mat.name.split()[0]
            path=code.startswith('path') or code in ('P41','S41','road','pave','con','walk')
            green=code.startswith(('hedge','blade','trunk','shoot','canopy','sprig'))
            if not (path or green or code in ['ash','metal','wh','pil','deck','tile','light','blue','honey','rim','sill','field','mead','soil42','bedding','wood','moss42','flakes','lightstone','sand','wall','K41','L41','pool','aged']):continue
            if not mat.use_nodes:continue
            nt=mat.node_tree;out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
            if not out or not out.inputs[0].links:continue
            orig=out.inputs[0].links[0].from_socket;mix=nt.nodes.new('ShaderNodeGroup');mix.node_tree=btree if code=="trunk" else tree
            mix.location=out.location.copy();out.location.x+=282;mix.label='覆雪 · '+code
            mix.inputs[1].default_value=float(path)
            mix.inputs[2].default_value=1.109 if path else (1.35 if green else 1.23)
            nt.links.new(orig,mix.inputs[0]);nt.links.new(mix.outputs[0],out.inputs[0])
        mat=material44('44 · 风吹积雪')
        nt=mat.node_tree;out=nt.nodes.get('Material Output')
        nt.nodes.clear();m=Nodes44(nt)
        g=m.node('NewGeometry','坐标',-6,0)
        low=m.grain('雪窝',-4,2,g.outputs[0],2.26,4.4);grain=m.grain('粉雪颗粒',-4,-1,g.outputs[0],124.,2.2)
        a=m.node('Bump','风蚀',-2,2,(.46,.024,low));b=m.node('Bump','细晶',-1,1,(.31,.0019,grain,a.outputs[0]))
        c=m.mix('冷白',-2,-1,low,(.626,.754,.973,1.),(1.,1.,1.,1.))
        foam=m.node('BsdfPrincipled','松雪',1,2)
        for key,val in [('Base Color',c),('Normal',b.outputs[0]),('Roughness',.709),('Sheen Weight',.213)]:m.set(foam.inputs[key],val)
        m.node('OutputMaterial','光照',3,2,(foam.outputs[0],))
        vs=[];fs=[]
        def sheet(n,h,func):
            start=len(vs)
            for i in range(n+1):
                for j in range(h+1):
                    vs.append(func(i/n,j/h))
                    if i*j:
                        k=len(vs)-1;fs.append((k-h-2,k-h-1,k,k-1))
        # Low windrows along the outer edges and a broken, receding plough line.
        for side in [-1,1]:
            for ya,yb,edge in [(-78.5,-45.12,5.92),(-37.6,-10.41,4.13)]:
                def bank(a,b):
                    y=ya+(yb-ya)*a;d=side*.417
                    fx=.446*cos(y*1.488+d)+.19*sin(y*3.2)+.123*sin(y*5+d)
                    width=1.18+.51*sin(y*.461)+.2*sin(y*1.452)+fx*.34
                    x=edge+(b-.59)*2.23*width+fx*.341
                    h=.192+.081*sin(y*1.244)+.029*cos(4.73*y+2*d)+.031*sin(3.4*x+6*y)+.007*sin(18*x+7*y)
                    return side*x,y,-.04+(.131+h)*max(0,sin(pi*b))**.699*min(1.,a*44,(1-a)*44)
                sheet(349,28,bank)
        q=random.Random(4444)
        for j in range(318):
            sign=q.choice([-1,1]);y=q.uniform(-78.45,-11.1);w=5.92 if y<-43 else 4.09
            if -45.5<y<-37.8:continue
            x=sign*(w+q.uniform(-1.47,4.24))
            r=q.uniform(.13,.85);k=q.uniform(.5,1.6);z=q.uniform(.088,.221)
            def patch(a,b):
                t=tau*a;rad=r*b*(1+.117*sin(5*t+y)+.074*sin(3*t))
                return x+rad*cos(t),y+rad*k*sin(t),-.017+z*(1-b*b)**.812
            sheet(23,6,patch)
        for obj in list(S.objects):
            if not ('五板长椅' in obj.name or '横路 · 长椅' in obj.name or '草坪餐桌' in obj.name):continue
            table='餐桌' in obj.name
            def seat(a,b):
                x=(a-.5)*(2.63 if table else 2.114);y=(b-.5)*(1.074 if table else .68)
                z=(.928 if table else .582)+(.067+.011*sin(9*x+y*6)+.007*cos(y*15))*min(1.,13*a,13*(1-a),6*b,6*(1-b))**.46
                return tuple(obj.matrix_world@V((x,y,z)))
            sheet(48,17,seat)
        obj=put44(banks44,'雪脊 · 车道、池畔长椅与桌面',vs,fs,mat)
        obj.data.polygons.foreach_set('use_smooth',[True]*len(fs))
        obj.shape_key_add(name='风积');settle=obj.shape_key_add(name='消融',from_mix=False)
        settle.data.foreach_set('co',[i for x,y,z in vs for i in (x,y,(z-.093 if z>.45 else -.16))])
        add(settle,'value','1-min(1,e*1.12)')
        visible44(obj,'frame<300 or e<.16')
    snow44()

    S.frame_end=877
    def cam44(key,name,pos,focus,lens,shift=0.):
        ca=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,ca)
        S.camera.users_collection[0].objects.link(o)
        o.location=pos;o.rotation_euler=(V(focus)-V(pos)).to_track_quat('-Z','Y').to_euler()
        ca.lens=lens;ca.shift_y=shift;ca.clip_start=.038;ca.clip_end=1800
        S.timeline_markers.new(name,frame=key).camera=o
        return o
    # Camera markers after the loop can also be visited directly.
    cam44(881,'21 · 池边俯看',(2.31,-3.54,1.63),(1.7,-1.62,.298),50.)
    cam44(891,'22 · 水珠与环瀑',(2.15,-3.33,.648),(.35,-1.69,.52),48.)
    cam44(901,'23 · 雨巷',(-1.48,-26.4,.695),(.39,1.3,2.489),29.,.061)
    cam44(911,'24 · 雪中灯',(4.95,-75.4,1.22),(5.85,-62,2.29),43.,.012)
    S.frame_end=911
    marks={m.frame:m for m in S.timeline_markers}
    marks[300].camera=marks[291].camera
    S.camera=marks[291].camera;ctrl['时刻']=19.68;ctrl['云量']=.79;ctrl['雨后湿度']=.97;ctrl.update_tag();S.frame_set(300);bpy.context.view_layer.update()
    ctrl.name='环境 · 天气、时间与季节'

    hero=S.camera
    from math import exp
    def family49(prefix):
        return next(c for c in bpy.data.collections if c.name.startswith(prefix))
    def layer49(parent,name,ref,gap):
        c=bpy.data.collections.new(name);parent.children.link(c)
        c['参考']=ref;c['待核']=gap
        return c
    def mineral49(k,name,pal,metal,rough,hue=4.,stone=False):
        mat(k,name,pal[1],rough,metal)
        m=Nodes44(mats[k].node_tree)
        sh=next(n for n in m.nt.nodes if n.type=='BSDF_PRINCIPLED')
        sh.location=(255,370)
        next(n for n in m.nt.nodes if n.type=='OUTPUT_MATERIAL').location=(580,370)
        p=m.node('NewGeometry','雕刻位置',-10,2).outputs[0]
        g=m.grain('矿物色层',-8,4,p,hue,4.8)
        a=m.range('铜锈与旧色',-6,4,g,.295,.64)
        br=m.mix('包浆',-4,4,a,srgb(pal[0]),srgb(pal[1]))
        q=m.grain('颗粒晶面',-8,0,p,98 if stone else 178,3.7)
        t=m.range('矿脉裂隙',-6,1,q,.58,.74,0,.29)
        if stone:
            vm=m.vec('受力走向',-9,-3,'MULTIPLY',p,(1.9,2.2,4.5))
            fleck=m.grain('石脉',-7,-3,vm,1.8,5)
            line=m.op('裂纹边界',-5,-3,'SUBTRACT',fleck,.58)
            t=m.op('石英',-3,-3,'MAXIMUM',m.range('脉宽',-4,-2,m.op('矿脉',-5,-2,'ABSOLUTE',line),.001,.016,.52,.0),t)
        color=m.mix('明部结晶',-1,4,t,br,srgb(pal[2]))
        m.set(sh.inputs['Base Color'],color)
        m.set(sh.inputs['Roughness'],m.range('光泽分布',-2,1,q,.31,.73,rough-.07,rough+.11))
        m.set(sh.inputs['Coat Weight'],'.17+.27*w' if stone else '.085+.16*w')
        m.set(sh.inputs['Coat Roughness'],.16)
        m.set(sh.inputs['Normal'],m.node('Bump','微孔与铸造纹理',-2,-1,(.22,.0027 if stone else .00095,q)).outputs[0])
    def ring49(m,p,u,v,r,t,k='edge46',n=64):
        m.tube([V(p)+r*(V(u)*cos(tau*j/n)+V(v)*sin(tau*j/n)) for j in range(n)],t,k,9,True)
    def plate49(m,grids,k):
        prev=None
        for row in grids:
            a=m.verts(row)
            if prev:m.bridge(prev,a,k,True,False)
            prev=a
    def drop49(o):
        mesh=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        if mesh and not mesh.users:bpy.data.meshes.remove(mesh)
    WEB=False


    def model46(m,i):
        # 造型以正面剪影为准。共用基点，各尊站姿与裙摆褶线略异。
        K='cast46';H='hair46';D='etch46';N=64 if WEB else 112
        keys=[(2.153,.346,.268,-.018),(2.22,.323,.237,.002),(2.49,.267,.199,.061),(2.82,.239,.184,.049),(3.018,.254,.195,.005),(3.297,.244,.17,-.026),(3.489,.177,.132,-.032),(3.61,.163,.127,-.023),(3.804,.221,.181,-.013),(3.945,.25,.139,-.014),(4.037,.212,.105,-.019),(4.073,.115,.085,-.029)]
        rows=spline(keys,6)
        def mantle(t,a,bias=0):
            z,r,d,x=t;u=(z-2.153)/1.92;am=.14-.093*u
            ph=a+.35*sin(6.12*u+i*.34)+.62*u
            b=1+am*(sin(11*ph)+.42*cos(16*ph+.7)+.26*sin(23*ph))+.026*sin(7*a+z)
            y=-.294-.038*cos(7*u)+.018*i
            return (x+(r*b+bias)*cos(a),y+(d*b+bias)*sin(a),z+.046*max(0,1-u*4)*sin(5*a))
        m.loft([[mantle(t,j*tau/N) for j in range(N)] for t in rows],K,True)
        # Layered fabric falling diagonally from hip and across the chest
        for side in [-1,1]:
            layers=[]
            for j in range(21):
                t=j/20;layer=[]
                for l in range(50):
                    a=l*pi/49-pi;z=3.5-t*(.425+side*.241*cos(a)+.071*sin(a*3+side))
                    idx=next(q for q in range(len(rows)-1) if rows[q+1].x>=z)
                    row=rows[idx].lerp(rows[idx+1],(z-rows[idx].x)/(rows[idx+1].x-rows[idx].x))
                    layer.append(mantle(row,a,.021+.014*sin(5*a+side*t*1.2)+.034*t+.013*side))
                layers.append(layer)
            first=None
            for layer in layers[::-1]:
                nxt=m.verts(layer)
                if first:m.bridge(first,nxt,K,True,False)
                first=nxt
            m.tube(layers[-1],.012,K)
            tendril(m,[(.21*side,-.237,4.02,.097),(.28*side,-.192,3.8,.085),(.337*side,-.14,3.24,.091),(.31*side,-.203,2.97,.085),(.346*side,-.254,2.79,.057),(.482*side,-.208,2.58,.034),(.516*side,-.19,2.557,.003)])
            for j in range(0):
                m.tube(spline([(.195*side,-.38,4.021-.056*j),(.088*side,-.507,3.846-.057*j),(-.054*side,-.481,3.739-.05*j),(-.153*side,-.409,3.666-.049*j)]),.012,K)
        for j in range(3):
            z=3.525+.043*j
            m.tube([(-.036+.186*cos(a),-.306+.167*sin(a),z+.026*cos(a+.25)) for a in [q*tau/50 for q in range(50)]],.021 if j!=1 else .014,H if j==1 else K,9,True)
        # Visage in relief with an unbroken facial plane, separate lashes and folded eyelids
        x=-.043;y=-.377
        m.lathe(x,y+.05,[(.12,3.986),(.096,4.066),(.078,4.159),(.095,4.249)],K,36)
        def head46():
            nonlocal x,y
            off=len(m.v)
            shape=[(4.123,.008,.017,-.084),(4.133,.044,.048,-.067),(4.166,.087,.083,-.043),(4.21,.118,.11,-.024),(4.27,.143,.131,-.009),(4.32,.145,.137,-.003),(4.394,.14,.14,.009),(4.46,.103,.109,.011),(4.49,.029,.034,0)]
            shape=spline(shape,12)
            def skin(u,z):
                j=next((j for j in range(1,len(shape)) if shape[j].x>=z),len(shape)-1)
                l,r=shape[j-1:j+1];h,w,d,o=l.lerp(r,(z-l.x)/(r.x-l.x))
                X=abs(u)
                def bump(q,k,s,t):return exp(-((X-q)/s)**2-((z-k)/t)**2)
                relief=.011*bump(.065,4.234,.041,.036)+.01*bump(.06,4.318,.051,.021)-.009*bump(.061,4.28,.039,.024)+.007*bump(.058,4.269,.032,.013)
                relief+=.021*bump(0,4.265,.014,.043)+.028*bump(0,4.235,.015,.016)+.012*bump(.016,4.23,.011,.009)
                relief+=.009*bump(0,4.198,.041,.019)+.007*bump(.012,4.202,.019,.005)+.009*bump(0,4.192,.024,.005)+.007*bump(0,4.158,.027,.015)
                return y+o-d*sqrt(max(0,1-(u/w)**2))-relief
            rows=[]
            for z,w,d,o in shape:
                pts=[]
                for j in range(136):
                    a=tau*j/136;u=w*sin(a)
                    pts.append((x+u,skin(u,z) if cos(a)>0 else y+o-d*cos(a),z))
                rows.append(pts)
            m.loft(rows,K,True)
            m.ball(x,y+.057,4.36,.171,.177,.174,H,52)
            for s in (-1,1):
                def detail(ps,k,dlt=.001):
                    tendril(m,[(x+s*u,skin(u,z)-dlt,z,r) for u,z,r in ps],k,9)
                detail([(.023,4.27,.0005),(.042,4.263,.002),(.063,4.263,.0028),(.082,4.269,.002),(.098,4.278,.00035)],D)
                detail([(.025,4.275,.0005),(.054,4.271,.0066),(.073,4.273,.005),(.095,4.28,.0004)],K,.0002)
                detail([(.023,4.306,.001),(.05,4.313,.0024),(.075,4.317,.0033),(.103,4.306,.0005)],H)
                detail([(.009,4.227,.0005),(.014,4.226,.0019),(.021,4.228,.0006)],D)
                detail([(0,4.197,.0014),(.012,4.198,.0015),(.024,4.198,.0012),(.035,4.201,.00025)],D)
                # Cupped ears, ridged rims and a thinner recessed inner surface
                ear=[]
                for j in range(34):
                    t=j/33;w=.047*(sin(pi*(.22+.779*t))**.81);dz=4.443+.202*t
                    ear.append([(x+s*(.087+.047*t+.011*t*t)+w*cos(a),y+.001+.033*t+w*(.61*sin(a)+.46*(max(-sin(a),0)**6)),dz) for a in [q*tau/36 for q in range(36)]])
                m.loft(ear,K,True)
                tendril(m,[(x+.094*s,y,4.498,.013),(x+.106*s,y+.006,4.543,.016),(x+.129*s,y+.018,4.608,.001)],H,12)
                # Recessed strands move in broad locks rather than tubes
                for j in range(9):
                    u=j/8
                    path=spline([(x+s*(-.011+.009*u),y-.104+.142*u,4.421+.106*u,.024),(x+s*(.067+.033*u),y-.129+.14*u,4.411+.074*u,.036),(x+s*(.126+.049*u),y-.091+.134*u,4.32+.077*u,.035),(x+s*(.145+.046*u),y-.059+.213*u,4.205,.026),(x+s*(.137+.106*u),y-.066+.159*u,4.099,.026),(x+s*(.172+.112*u),y-.105+.163*u,4.008+.06*u,.017),(x+s*(.163+.157*u),y-.124+.186*u,3.928+.085*u,.001)],5)
                    layers=[]
                    for l,q in enumerate(path):
                        t=(path[min(l+1,len(path)-1)].xyz-path[max(l-1,0)].xyz).normalized()
                        vec=V((.52*s,-1,.28));side=vec.cross(t).normalized();normal=t.cross(side)
                        layers.append([tuple(q.xyz+q.w*(.76*cos(a)*normal+1.36*sin(a)*side)*(1+.089*cos(5*a+.084*l))) for a in [v*tau/22 for v in range(22)]])
                    m.loft(layers,H if j%3 else 'lock46',True)
                for j in range(3):
                    r=.018-.004*j
                    tendril(m,[(x+.007*s,y-.085,4.458+.017*j,r),(x+.075*s,y-.126,4.392+.026*j,r),(x+.13*s,y-.092,4.335+.024*j,.012),(x+.126*s,y-.074,4.229+.012*j,.001)],'lock46',10)
                m.ball(x+s*.143,y-.027,4.205,.012,.012,.023,'edge46',14)
            # Distinct pose, lowered gaze
            center=V((x,y,4.26));q=Quaternion((0,0,1),[-.057,.092,-.13][i])@Quaternion((1,0,0),[.073,.145,.098][i])
            for j in range(off,len(m.v)):m.v[j]=tuple(center+q@(V(m.v[j])-center))
        head46()

        J=V((.239,-.492,4.276));ax=V((.144,-.954,-.269)).normalized()
        B=V((0,0,1)).cross(ax).normalized();C=ax.cross(B)
        def point(t,r,a):return tuple(J+ax*t+(B*cos(a)+C*sin(a))*r)
        # Chased rings, radiating ornaments, twin cast handles and deep inner rim.
        profile=spline([(-.264,.053),(-.252,.119),(-.227,.119),(-.194,.1),(-.134,.184),(-.069,.205),(-.014,.206),(.044,.189),(.089,.163),(.131,.112),(.167,.107),(.181,.132),(.205,.134),(.216,.12),(.212,.095),(.186,.086),(.102,.083)],5)
        m.loft([[point(t,r*(1+.019*cos(18*a)*exp(-42*(t+.043)**2)),a) for a in [j*tau/108 for j in range(108)]] for t,r in profile],K,True)
        m.rod(J+ax*.102,J+ax*.115,.085,D,56)
        for t,r,th in [(.088,.164,.005),(.103,.148,.005),(.17,.115,.005),(.191,.134,.004),(.212,.117,.004),(-.216,.116,.006),(-.143,.181,.005)]:
            ring49(m,J+ax*t,B,C,r,th)
        for j in range(18):
            a=tau*j/18
            tendril(m,[(*point(t,r,a),w) for t,r,w in [(-.146,.181,.002),(-.09,.211,.009),(-.024,.21,.012),(.044,.194,.007),(.081,.17,.001)]],'lock46',9)
            m.ball(*point(.095,.158,a),.006,.006,.006,'edge46',8)
        for a in [pi*.5,-.39]:
            for b in [-.029,.029]:
                m.tube(spline([point(t,r,a+b) for t,r in [(-.143,.175),(-.121,.225),(-.054,.266),(.043,.253),(.101,.188),(.143,.112)]]),.0146,K,12)
            ring49(m,point(.107,.174,a),ax,B*cos(a)+C*sin(a),.035,.007,'edge46',26)
        # Left forearm below the chin, right wrist curls towards the outer handle
        for s,path in [(-1,[(-.19,-.315,3.959,.098),(-.281,-.413,3.853,.081),(-.33,-.551,3.793,.073),(-.303,-.633,3.849,.072),(-.14,-.666,3.958,.066),(.028,-.628,4.054,.042),(.081,-.597,4.092,.044),(.153,-.576,4.114,.039)]),(1,[(.182,-.291,3.972,.099),(.296,-.29,3.826,.077),(.393,-.344,3.769,.074),(.441,-.407,3.834,.068),(.459,-.471,3.973,.064),(.462,-.526,4.115,.041),(.45,-.541,4.181,.05),(.421,-.546,4.247,.043)])]:
            tendril(m,path,K,28)
            wrist=V(path[5][:3]);w=(V(path[6][:3])-V(path[4][:3])).normalized();u=w.orthogonal().normalized()
            for t in (-.008,.005):ring49(m,wrist+t*w,u,w.cross(u),.043,.005,'edge46',32)
            for j in range(4):
                d=(j-1.5)*.022;e=[.88,.97,1,.88][j]
                if s<0:p=[(.12,-.584+d,4.098,.017),(.153,-.592+d,4.087,.014),(.193,-.611+d,4.075,.012),(.234*e,-.606+d,4.083,.01),(.251*e,-.589+d,4.099,.007)]
                else:p=[(.44,-.55,4.214+d,.017),(.445,-.587,4.252+d,.013),(.43,-.616,4.272+d,.012),(.399,-.642,4.288+d,.01),(.39,-.645,4.309+d,.006)]
                tendril(m,p,K,11)
            tendril(m,[(.101,-.607,4.091,.021),(.103,-.632,4.126,.018),(.125,-.636,4.164,.014),(.151,-.638,4.181,.008)] if s<0 else [(.45,-.525,4.221,.021),(.436,-.5,4.256,.017),(.422,-.49,4.3,.014),(.411,-.491,4.338,.008)],K,12)
        # Folded chiton, asymmetric diagonal edge, diadem and small cast fastener
        for j in range(6):
            t=j/5
            tendril(m,[(-.24,-.335,4.018-.031*j,.009),(-.154,-.497,3.866-.045*j,.019),(.03,-.519,3.787-.039*j,.013),(.148,-.493,3.776-.033*j,.014),(.234,-.371,3.843-.039*j,.002)],'lock46' if j==5 else K,10)
        for j in range(2):
            m.tube([(.131*cos(a)+x,y+.011+.144*sin(a),4.416+.063*abs(cos(a))+.013*j) for a in [t*tau/54 for t in range(54)]],.005,'edge46',8,True)
        for cx,cy,cz,r in [(-.174,-.397,3.951,.043),(-.033,-.473,3.558,.044)]:
            m.ball(cx,cy,cz,r,.016,r,'edge46',18)
            ring49(m,(cx,cy-.008,cz),(1,0,0),(0,0,1),r*.82,.004,K,32)
            for j in range(6):m.ball(cx+r*.46*cos(tau*j/6),cy-.014,cz+r*.46*sin(tau*j/6),.009,.005,.009,'lock46',10)
        return J+ax*.178


    def install46():
        parent=family49('04.1 ｜')
        f=layer49(parent,'46 ｜ 三女神 · 肖像与水器','TF852211982ED · T18D95F38328F','G01 正面参照。背部、握姿、局部錾花推定。')
        for k,label,pal,metal,rough in [('cast46','锡白青铜',['749399','c1d0cd','efeee2'],.45,.391),('lock46','高光发绺',['739897','a1b6b3','d3dfd3'],.51,.342),('hair46','孔雀石暗面',['4c7376','88a4a6','c5d5c3'],.41,.445),('edge46','磨亮的浮雕',['997654','dac59d','f8e2b9'],.68,.3)]:mineral49(k,label,pal,metal,rough,7.)
        mat('etch46','錾线','41616a',.5,.43)
        for obj in list(parent.objects):
            if obj.name.startswith('泉像 '):drop49(obj)
        for ix in range(3):
            m=Mesh();src=model46(m,ix)
            ob=m.put('46 · '+('前','右后','左后')[ix]+'像 ｜ 披帛 · 双耳壶 · G01',f,0,0,0,tau*ix/3-.153)
            ob['说明']='铸造细节、背面与侧面待核。'+str(len(m.f))+' 面'
    install46()


    def aqua46():
        parent=family49('04.1 ｜')
        f=layer49(parent,'46 ｜ 斑岩 · 溢流与落水','TF852211982ED · T1CFDBDA87FBC','落水半径、石脉、装饰带推定。')
        mineral49('por46','紫斑岩 · 湿面',['533741','ad7362','f6dfc2'],.127,.215,3.,True)
        mineral49('lim46','泉缘白石',['adb5a8','e5e7d9','fff4ed'],.081,.414,3.8,True)
        for ob in list(parent.objects):
            if ob.name.startswith('罐口水束与飞沫'):drop49(ob);continue
            if ob.name.startswith('斑岩球座'):
                for j,q in enumerate(ob.data.materials):
                    if q==mats['urn']:ob.data.materials[j]=mats['por46']
            if ob.name.startswith('分缝石池'):
                for j,q in enumerate(ob.data.materials):
                    if q==mats['sill']:ob.data.materials[j]=mats['lim46']
        # Carved neck, fluting and stone rebates. Rolled edge at waterline.
        b=Mesh()
        for r,z,rr in [(.884,.717,.017),(.469,1.619,.014),(.435,1.651,.016),(.469,1.726,.009),(.635,2.032,.011),(.647,2.094,.009),(.674,2.163,.012)]:
            b.hoop(0,0,z,r,rr,'edge46',144)
        for j in range(12):
            a=(j+.5)*tau/12
            def rad(u,z):return (.404+(z-1.754)*.716)/cos(u-a)
            for s in (-1,1):
                path=[(a+s*t,z) for t,z in [(.0,1.815),(.071,1.877),(.135,1.945),(.098,1.985),(.026,1.961),(.047,1.931)]]
                b.tube(spline([((rad(u,z)+.003)*cos(u),(rad(u,z)+.003)*sin(u),z) for u,z in path]),.008,'edge46',8)
            for z,r in [(1.85,.01),(1.894,.014),(2.064,.015)]:
                rr=rad(a,z) if z<2 else .62
                b.ball(rr*cos(a),rr*sin(a),z,r,r,r,'edge46',10)
        for j in range(52):
            t=j*tau/52
            b.loft([[(r*cos(u),r*sin(u),z) for r,z in [(3.814,.318),(3.814,.343),(3.822,.353),(4.069,.353),(4.088,.341),(4.088,.317)]] for u in [t+.001+v*(tau/52-.002)/8 for v in range(9)]],'lim46')
        b.hoop(0,0,.217,4.091,.008,'rim',256)
        b.hoop(0,0,.194,4.091,.005,'lim46',256)
        b.put('46 · 束腰卷叶与池岸压顶',f)
        # ballistic paths, cross-section tapers as speed rises. Tip never floats above the upper pool.
        for i in range(3):
            q=random.Random(4729+i);m=Mesh();ang=i*tau/3-.153
            J=V((.239,-.492,4.276));A=V((.144,-.954,-.269)).normalized();J+=A*.178
            def loc(t):return J+V((.092*t,-.607*t,-.17*t-3.403*t*t))
            def radius(t):return .064/sqrt(sqrt(1+((.17+6.806*t)/.631)**2))
            def belt(t,a,r):
                p=loc(t);u=V((.954,.144,0)).normalized();v=(loc(t+.0001)-p).normalized().cross(u)
                return p+(u*cos(a)+v*sin(a))*r
            for j in range(9):
                a0=j*tau/8.
                layers=[]
                for l in range(95):
                    t=l/94;a=a0+sin(t*18+j*.37)*(.068+.059*t)+.68*t
                    r=radius(t);scale=0 if j==8 else (.9+.49*t*t+.116*sin(t*37+j))*(1+.6*t*t*(j%3==0))
                    layers.append([tuple(belt(t,a,r*scale)+belt(t,u,r*(1. if j==8 else .073+.046*sin(t*63+a0))*(1+.085*cos(6*u+l*.316)))-loc(t)) for u in [d*tau/(24 if j==8 else 7) for d in range(24 if j==8 else 7)]])
                m.loft(layers,'rill' if j==8 else ('spray' if j%4 else 'foam'),True)
            m.put('46 · 垂流 %d · 收束断面'%(i+1),f,0,0,0,ang)
            p=loc(1);m=Mesh();keys46=[]
            for j in range(115):
                a=q.random()*tau;R=q.uniform(.063,.395);h=q.uniform(.035,.255);z=q.uniform(.1,.84)
                def bead(t):return (p.x+cos(a)*R*t,p.y+sin(a)*R*t,.657+4*h*t*(1-t))
                size=q.uniform(.0028,.012);at=len(m.v);m.ball(*bead(z),size,size,size*q.uniform(1,2.4),'spray' if j%3 else 'foam',6)
                keys46.append((at,len(m.v),q.random()*tau,q.uniform(.009,.074),a))
                if j<17:
                    tendril(m,[(*bead(t),.011*(1-t)) for t in [0,.061,.139,.208,.27,.32]],'spray',7)
            for j in range(7):
                a=q.random()*tau;r=.065+.051*j
                m.tube([(p.x+cos(u)*r,p.y+sin(u)*r,.675+.003*sin(4*u)) for u in [a+t*.093 for t in range(19)]],.0019,'foam',6)
            ob=m.put('46 · 击水反溅 %d'%(i+1),f,0,0,0,ang)
            ob.shape_key_add(name='落水')
            for v,fn in enumerate(['cos','sin']):
                key=ob.shape_key_add(name='反溅 · '+fn,from_mix=False);key.slider_min=-1.
                for start,end,q,h,a in keys46:
                    d=q+pi*.5*v;delta=V((cos(a)*sin(d)*.027,sin(a)*sin(d)*.027,cos(d)*h))
                    for j in range(start,end):key.data[j].co=V(m.v[j])+delta
                add(key,'value','s*'+fn+'(27*'+phase44+')')
    aqua46()
    S['46 · 证据']='TF852211982ED 持罐正面、三束落水和两层溢流。G01 背面、握姿、细部纹样为推定。'


    def paint47():
        mineral49('chalk47','石灰岩 · 细凿面',['d3c7b2','f6f3e6','fffffa'],.012,.63,2.7)
        mineral49('lime47','白灰 · 阴影面',['b8aa94','e4dfcc','fffff2'],.024,.61,3.6)
        mineral49('bron47','钟铜 · 蜂蜡面',['664739','c99354','ffe594'],.745,.352,4.6)
        mineral49('trim47','镍黄铜 · 饰条',['a27b45','e5c080','fff6db'],.698,.264,3.6)
        mineral49('zinc47','钛锌蓝 · 扣边',['316893','508cc1','bbd9ed'],.412,.399,1.24)
        mat('rail47','海军蓝门漆','24394b',.32,.39)
        mat('gilt47','压暗合页','6e573a',.45,.57)
        mat('seam47','石缝灰浆','928a7e',.79)
        for id47 in ['glass','gl2']:
            src=mats[id47];new=src.copy();new.name='47 · '+id47+' ｜ 天空反光与分格透亮'
            mats[id47+'47']=new
            md=Nodes44(new.node_tree);p=next(nd for nd in md.nt.nodes if nd.type=='BSDF_PRINCIPLED')
            loc=md.node('NewGeometry','玻璃坐标',-10,-7).outputs[0]
            xyz=md.vec('大窗分格',-9,-7,'MULTIPLY',loc,(2.1,1.,2.35))
            v=md.node('TexWhiteNoise','光学差异',-7,-7,(md.vec('窗格',-8,-7,'FLOOR',xyz),)).outputs[0]
            low=md.grain('旧玻璃起伏',-8,-9,loc,1.39,2.1)
            mapp=md.range('反射透射平衡',-6,-9,v,.02,.92,.076,.155)
            md.set(p.inputs['Roughness'],mapp)
            md.set(p.inputs['Normal'],md.node('Bump','波形微差',-4,-9,(.14,.028,low)).outputs[0])
            md.set(p.inputs['Coat Weight'],.36);md.set(p.inputs['Coat Roughness'],.066)
            md.set(p.inputs['Metallic'],.31)
            for prefix in ['本馆入口','模数窗墙','钟塔高拱窗']:
                for mesh in bpy.data.meshes:
                    if mesh.name.startswith(prefix):
                        for j,o in enumerate(mesh.materials):
                            if o==src:mesh.materials[j]=new
    paint47()
    def blocks47(m,x,y,z,rx,rz,w,d,num=23):
        for j in range(num):
            a=(j+.019)*pi/num;b=(j+.981)*pi/num;c=j==num//2
            m.arch(x,y,z,rx-(.036 if c else 0),rz-(.036 if c else 0),w+(.11 if c else 0),d+(.052 if c else 0),'chalk47' if j%4!=0 else 'pil',5,(a,b))
    def border47(m,x,y,z,w,h,r,t,k):
        for s in (-1,1):
            m.box(x+s*(w-r)/2,y,z,r,t,h,k)
            m.box(x,y,z+(1+s)*(h-r)/2,w-r*2,t,r,k)
    def porch47():
        group=layer49(family49('01.1 ｜'),'47 ｜ 三拱门 · 扇窗与窗楣','TF852211982ED · T1CFDBDA87FBC · T18D95F38328F','G47 门纹及徽章原图辨识度有限，装饰按比例重绘。')
        m=Mesh()
        for j in [-1,0,1]:
            x=j*2.98
            blocks47(m,x,-.793,4.33,1.308,.753,.129,.039,19)
            m.arch(x,-.829,4.33,1.293,.738,.018,.023,'lime47',57)
            m.arch(x,1.215,4.228,1.30,.695,.057,.083,'rail47',50)
            m.arch(x,1.208,4.235,1.195,.584,.018,.044,'trim47',50)
            m.arch(x,1.203,4.197,.294,.229,.021,.067,'bron47',44)
            m.box(x,1.221,4.137,2.586,.104,.032,'bron47')
            m.box(x,1.224,4.17,2.586,.096,.027,'rail47')
            m.box(x,.086,5.604,2.89,2.43,.245,'lime47')
            for t in (-1,1):
                xx=x+t*.642
                border47(m,xx,1.261,.696,1.179,3.39,.091,.076,'rail47')
                border47(m,xx,1.229,1.08,.989,2.725,.027,.035,'bron47')
                m.box(xx,1.243,3.531,1.051,.042,.079,'rail47')
                m.box(xx,1.221,3.577,1.032,.031,.011,'trim47')
                m.box(xx,1.254,.894,1.035,.078,.172,'rail47')
                for z in (1.032,3.56,3.96):
                    for sx in (-1,1):m.ball(xx+sx*.444,1.187,z,.019,.013,.019,'trim47',12)
                for z in (1.813,2.458):
                    m.rod((x+t*.18,1.312,z),(x+t*.18,1.106,z),.025,'bron47',12)
                    m.rod((x+t*.18,1.28,z),(x+t*.18,1.219,z),.072,'trim47',24)
                    m.ball(x+t*.18,1.103,z,.039,.038,.043,'bron47',16)
                for z in (.95,2.26,3.637):m.cyl(x+t*1.218,1.172,z,.028,.182,'bron47',12)
            # Fanlight glass, reveal liner and underside segmented stone
            for a in range(13):
                b=(a+.015)*pi/13
                m.arch(x,.258,4.33,1.267,.72,.03,1.698,'chalk47' if a%3 else 'lime47',5,(b,b+.97*pi/13))
        for x in [-4.47,-1.49,1.49,4.47]:
            for z,w,h in [(1.118,.554,.043),(1.161,.478,.054),(4.071,.437,.053),(4.124,.557,.042),(4.338,.536,.048),(4.396,.505,.041)]:
                m.box(x,-.164,z,w,1.086,h,'chalk47')
            if abs(x)<2:
                for a in [j*tau/6 for j in range(6)]:
                    m.rod((x+.098*cos(a),-1.05+.098*sin(a),3.343),(x+.211*cos(a),-1.05+.211*sin(a),3.867),.014,'metal')
                for z,r in [(3.331,.123),(3.373,.098),(3.833,.208),(3.877,.251)]:
                    m.cyl(x,-1.05,z,r,.027,'bron47',6)
                m.ball(x,-1.05,3.308,.04,.04,.071,'bron47',14)
                m.rod((x,-.654,3.622),(x,-.958,3.872),.021,'metal')
                m.rod((x,-.624,3.76),(x,-.711,3.76),.133,'bron47',18)
        for i in range(5):
            for j in range(-4,5):m.box((j+.5*(i%2))*1.117,-2.688+.37*i,.135*(i+1)+.043,.008,.368,.002,'seam47')
            m.box(0,-2.763+.37*i,.135*(i+1)+.043,10.53,.017,.003,'lime47')
        m.put('47 · 三拱进深与天窗辐条 ｜ 黄铜拉手、壁灯骨架',group,0,28.5,bev=.006)
        m=Mesh()
        for j in [-3,-2,-1,1,2,3]:
            x=j*1.135
            border47(m,x,-.714,6.476,.799,.458,.026,.047,'chalk47')
            border47(m,x,-.713,6.502,.747,.399,.016,.044,'lime47')
        m.rod((0,-.624,6.729),(0,-.708,6.729),.342,'chalk47',72)
        for r,t,k in [(.44,.021,'pil'),(.389,.02,'chalk47'),(.311,.014,'trim47'),(.283,.009,'lime47')]:
            ring49(m,(0,-.708,6.729),(1,0,0),(0,0,1),r,t,k)
        for r,sgn in [(.18,-1),(.18,1)]:
            m.tube([(.106*sgn+.106*cos(a),-.747,6.736+.13*sin(a)) for a in [-.52*pi+i*.051*pi for i in range(36)]],.017,'gilt47',10)
        m.tube(spline([(-.161,-.738,6.908),(0,-.755,6.878),(.162,-.738,6.908)]),.024,'trim47',10)
        m.rod((0,-.743,6.56),(0,-.743,6.88),.022,'bron47',10)
        for j in range(5):
            a=pi*(.3+.1*j);m.ball(.248*cos(a),-.747,6.728+.242*sin(a),.016,.018,.016,'trim47',10)
        for x in [-5.46,5.46]:
            for j in range(6):
                m.box(x,-.797,.074+.92*j,1.535,.052,.862,'chalk47' if j%2 else 'pil')
            for b,h in [(6.62,6.23),(12.85,6.46)]:
                border47(m,x,-.646,b+.58,.807,h-1.138,.044,.077,'chalk47')
                for s in [-1,1]:m.box(x+.539*s,-.621,b+.55,.029,.07,h-1.033,'lime47')
        for z,d,h,w,k in [(5.797,.867,.065,9.98,'chalk47'),(6.032,.816,.048,10.443,'pil'),(6.26,.99,.051,10.562,'lime47'),(7.019,.667,.046,10.289,'wh'),(7.216,.785,.061,10.481,'chalk47'),(7.491,.923,.044,10.8,'wh')]:
            m.box(0,-d/2-.02,z,w,d,h,k)
        m.put('47 · 浮雕门楣 ｜ 中央饰章与六格壁板 G47',group,0,28.5,bev=.009)
        m=Mesh()
        blocks47(m,0,-.521,16.757,2.152,1.387,.133,.05,33)
        for x in [-2.13,-.71,.71,2.13]:
            for b,h in [(7.916,3.36),(13.764,3.04 if abs(x)>1 else 4.261)]:
                m.box(x,-.48,b,.053,.047,h,'chalk47')
                for z in (b,b+h-.093):m.box(x,-.437,z,.207,.19,.102,'pil')
        for x in [-1.44,0,1.44]:
            border47(m,x,-.659,11.657,.956,1.695,.051,.073,'chalk47')
            border47(m,x,-.664,11.72,.842,1.55,.023,.052,'lime47')
        for side in [-1,1]:
            x=side*2.446
            for j in range(7):m.box(x,-.196,13.773+j*.48,.142,.202,.46,'chalk47')
            m.box(side*4.173,-.342,7.6,.042,.12,10.833,'sill')
            m.box(side*4.268,-.292,7.6,.072,.1,10.833,'pil')
        for i in range(-12,13):m.box(.32*i,-.339,18.739,.193,.351,.244,'chalk47')
        for z,t,w,d in [(11.303,.067,4.688,.407),(13.49,.055,5.214,.781),(13.565,.041,5.306,.643),(18.562,.059,8.18,.61),(18.999,.086,8.34,.717)]:
            m.box(0,-d*.5,z,w,d,t,'chalk47')
        m.put('47 · 三联高窗 ｜ 退台窗套、齿饰与滴水沿',group,0,28.50,bev=.008)
    porch47()


    def bell47():
        tower=family49('02 ｜ 钟塔')
        g=layer49(tower,'47 ｜ 钟室 · 钟架与铸件','T563EC52BA32D · T7A9E223B0126 · T7B240432F255','G08 铜钟吊挂与铸花推定。两套塔顶分离。')
        old=next(o for o in tower.objects if o.name.startswith('悬钟 ·'));drop49(old)
        b=Mesh()
        # Hollow bell with a rolled lip and inner sound bow
        profile=[(.038,35.142),(.24,35.148),(.454,35.101),(.582,34.995),(.647,34.832),(.657,34.628),(.712,34.226),(.784,33.99),(.846,33.845),(.959,33.697),(1.126,33.568),(1.156,33.508),(1.133,33.461),(1.02,33.441),(.953,33.486),(.831,33.634),(.731,33.819),(.588,34.259),(.529,34.687),(.468,34.87),(.32,34.966),(.04,34.991)]
        b.lathe(0,0,[(p.x,p.y) for p in spline([(x,z,0) for x,z in profile],4)],'bron47',144)
        for r,z,t in [(1.141,33.54,.021),(.938,33.721,.022),(.917,33.748,.009),(.773,34.036,.017),(.758,34.073,.012),(.678,34.431,.012),(.679,34.475,.016),(.66,34.731,.025),(.653,34.81,.012),(.603,34.953,.018)]:
            b.hoop(0,0,z,r,t,'trim47',132)
        for j in range(28):
            a=j*tau/28
            b.tube([((.77-.082*t)*cos(a+.082*sin(t*pi)),(.77-.082*t)*sin(a+.082*sin(t*pi)),34.052+.395*t) for t in [u/14 for u in range(15)]],.014,'bron47',8)
            b.ball(.715*cos(a),.715*sin(a),34.247,.043,.043,.045,'trim47',10)
            b.ball(.855*cos(a),.855*sin(a),33.84,.026,.026,.026,'gilt47',10)
        b.cyl(0,0,33.101,.053,2.43,'gilt47',24)
        b.ball(0,0,33.355,.162,.162,.213,'bron47',32)
        b.lathe(0,0,[(.076,33.023),(.083,33.055),(.067,33.158)],'trim47',32)
        for s in [-1,1]:
            b.box(0,.33*s,35.588,4.792,.311,.412,'wal')
            b.box(s*1.908,0,35.402,.334,4.14,.403,'wal')
            for a in (-.67,0,.67):
                x=s*.653
                b.tube(spline([(x,a*.39,35.833),(x*.89,a*.32,35.338),(x*.51,a*.21,35.159),(x*.25,a*.11,35.111)]),.046,'gilt47',10)
            for x in (-1.94,-.66,.66,1.94):
                b.box(x,.33*s,35.572,.134,.347,.458,'metal')
                for z in (35.639,35.946):b.rod((x,.52*s,z),(x,.465*s,z),.038,'trim47',8)
        b.put('47 · 铜钟 ｜ 内腔、唇缘、钟舌、横担及吊带',g,0,41)
        m=Mesh()
        blocks47(m,0,-2.794,34.451,1.457,1.353,.13,.033,23)
        for s in (-1,1):
            x=2.105*s
            border47(m,x,-2.76,32.494,.365,3.487,.031,.094,'chalk47')
            for h in (32.363,34.44,35.986):
                m.box(x,-2.688,h,1.207,.273,.081,'chalk47')
            for j in range(3):m.box(x+.081*(j-1),-2.776,32.635,.03,.088,3.216,'lime47')
        for j in range(-9,10):
            m.box(.275*j,-2.752,36.136,.142,.263,.159,'chalk47')
        for j in range(-17,18):m.box(.292*j,-5.229,26.725,.141,.288,.202,'chalk47')
        for z,w,y in [(32.073,5.72,2.847),(36.234,5.8,2.853),(36.822,6.176,3.07),(27.054,10.652,5.422),(27.641,11.041,5.53)]:
            m.box(0,-y,z,w,.087,.052,'chalk47')
        for j in range(-4,5):
            m.rod((.581*j,-2.93,36.874),(.021*j,-.118,44.634),.022,'zinc47')
        for j in range(1,14):
            u=j/14;r=2.915-2.808*u;m.box(0,-r,36.86+7.79*u,r*2,.021,.025,'zinc47')
        me=m.mesh('47 · 钟室雕线与锌瓦')
        for j in range(4):link(me,'47 · 钟室檐口 ｜ %02d'%(j+1),g,0,41,0,pi*.5*j,bev=.005)
        for curved,roof in enumerate([family49('A ｜ 常规版'),family49('B ｜ 雪景版')]):
            m=Mesh()
            for j in range(-8,9):
                p=[]
                for n in range(15):
                    u=n/14;w=5.41-2.67*(1-sqrt(max(0,1-u*u)) if curved else u)
                    p.append((w*j/9,-w-.008,27.67+4*u))
                m.tube(p,.018,'zinc47',8)
            for j in range(1,7):
                u=j/7;w=5.41-2.67*(1-sqrt(max(0,1-u*u)) if curved else u)
                m.box(0,-w-.008,27.67+4*u,2*w,.026,.022,'zinc47')
            me=m.mesh('47 · 立缝与接茬')
            for j in range(4):link(me,'47 · '+('弧' if curved else '直')+'坡卷边',roof,0,41,0,pi*.5*j)
        for j in (-1,1):
            m=Mesh()
            for k in range(2):
                for sign in (-1,1):
                    x=sign*(.88+.054*k)
                    m.box(x,-5.365,22.36,.035,.055,3.298,'chalk47')
            for p in range(-1,2):
                blocks47(m,p*2.85,-5.383,25.68,.909,.909,.076,.032,15)
            m.put('47 · 塔基拱石',g,0,41,0,0 if j>0 else pi)
    bell47()


    def gallery47():
        arc=family49('03 ｜ 拱廊')
        g=layer49(arc,'47 ｜ 券石 · 廊下天花与方石','T2C20AED317FF · T1D0749AF11B4 · T1CFDBDA87FBC','G47 廊下拼板、接缝与天花构造推定。')
        cache={};n=0
        for obj in list(arc.objects):
            name=obj.name.split(' · ')[0]
            if name not in ['中央拱','直廊','曲廊','门柱','廊柱']:continue
            if name not in cache:
                m=Mesh()
                if name in ('门柱','廊柱'):
                    big=name=='门柱';width=.753 if big else .62;num=6 if big else 5
                    for s in (-1,1):
                        y=s*1.125
                        for a in range(num):
                            z=.365+a*2.12/num
                            m.box(0,y,z,width+.023,.66,2.12/num-.018,'lime47' if big else ['sand','sand','lightstone','sand','sand'][a])
                        for z,d,t,k in [(.076,.204,.034,'lime47'),(.209,.191,.033,'chalk47'),(.308,.123,.032,'sill'),(2.393,.086,.028,'lightstone'),(2.523,.157,.056,'lime47'),(2.688,.237,.038,'chalk47'),(2.768,.253,.045,'pil')]:
                            m.box(0,y,z,width+d,.646+d,t,k)
                else:
                    n+=1;big=name=='中央拱';L=max(v.co.x for v in obj.data.vertices)*2 if not big else 55*sin(2.73/27.5)
                    r=(L-(.753 if big else .577))/2;z=4.549 if big else 4.309;rise=1.15 if big else 1.03
                    for s in [-1,1]:
                        y=s*1.125
                        for a in (-1,1):
                            blocks47(m,0,y+a*.351,2.71,r+.043,rise+.043,.139 if big else .084,.037,17)
                            m.arch(0,y+a*.365,2.71,r+.012,rise+.012,.021,.041,'chalk47',44)
                            m.box(0,y+a*.363,4.106 if not big else 4.374,L,.064,.037,'chalk47')
                        for j in range(17):
                            m.arch(0,y,2.71,r-.017,rise-.017,.023,.545,'lime47' if j%3 else 'chalk47',5,((j+.016)*pi/17,(j+.984)*pi/17))
                    for j in range(10):m.box(0,.168*(j-4.5),z-.076,L,.164,.089,'chalk47' if j%3 else 'pil')
                    for j in (-1,1):
                        m.box(0,.757*j,z-.12,L,.11,.129,'lime47')
                        m.box(.448*j*L,0,z-.135,.09,1.54,.16,'lime47')
                    m.box(0,0,z-.109,.117,1.597,.135,'lime47')
                cache[name]=m.mesh('47 · '+name+'细部')
            link(cache[name],'47 · '+obj.name,g,*obj.location,obj.rotation_euler.z,bev=.007 if name in ('廊柱','门柱') else .003)
        S['47 · 复核']='钟室与屋顶、主立面、门廊和前庭廊下。'+str(len(g.objects))+' 个分跨细部，G47 柱头与门饰图案待核。'
    gallery47()


    cam44(921,'25 · 执壶',(.25,-4.72,4.05),(.0,-.33,4.0),62.)
    cam44(931,'26 · 水与雕像',(-1.24,-10.28,1.88),(0,0,2.435),36.)
    cam44(941,'27 · 门楣',(-3.1,16.3,3.89),(-.7,28.5,5.66),32.,.039)
    cam44(951,'28 · 铜钟',(6.3,23.7,31.6),(0,41,32.38),42.)
    cam44(961,'29 · 连廊',(.43,-50.1,1.42),(2.9,-39.7,2.78),34.)
    cam44(971,'30 · 琉璃窗',(-10,12,12.66),(-1.23,28.7,13.48),38.)


    # Direct, editable camera animation. Each cut owns its full track. X east, +Y towards the building.
    def film49():
        ctrl['调色']=.78;ctrl['景深']=1.
        for name,tag,tip in [('调色','g','冷影、暖高光和边缘补偿。0 保留原有 AgX 画面。'),('景深','d','镜头组的景深强度。0 接近全清晰，1 为镜头设计光圈。')]:
            ctrl.id_properties_ui(name).update(min=0.,max=1.,step=1,precision=2,description=tip)
            keys[tag]=(ctrl,name)
        nt=S.node_tree
        out=next(o for o in nt.nodes if o.type=='COMPOSITE');out.location=(1510,182)
        raw=out.inputs[0].links[0].from_socket
        def node49(t,x,y,name):
            n=nt.nodes.new('CompositorNode'+t);n.location=(x,y);n.label=name;return n
        balance=node49('ColorBalance',473,-60,'49   /   冷阴影 · 暖高光')
        balance.lift=(.994,.999,1.009);balance.gamma=(.993,1.008,1.012);balance.gain=(1.047,1.014,.977)
        nt.links.new(raw,balance.inputs['Image'])
        # a soft elliptical matte computed in relative frame units
        mask=node49('EllipseMask',470,-555,'视场 · 边缘补偿')
        mask.inputs['Size'].default_value=(.902,.551)
        blur=node49('Blur',685,-545,'柔边');blur.filter_type='GAUSS';blur.use_relative=True;blur.factor_x=19.;blur.factor_y=28.
        nt.links.new(mask.outputs[0],blur.inputs[0])
        val=node49('Math',878,-447,'边缘密度')
        val.operation='MULTIPLY_ADD';nt.links.new(blur.outputs[0],val.inputs[0]);val.inputs[1].default_value=.15;val.inputs[2].default_value=.881
        scale=node49('MixRGB',1044,-65,'光心过渡');scale.blend_type='MULTIPLY';scale.inputs[0].default_value=1
        nt.links.new(balance.outputs[0],scale.inputs[1]);nt.links.new(val.outputs[0],scale.inputs[2])
        mix=node49('MixRGB',1282,157,'49   /   成片混合')
        nt.links.new(raw,mix.inputs[1]);nt.links.new(scale.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
        add(mix.inputs[0],'default_value','g if frame>=1001 else 0')
        # 6 shots x 96 frames, independent lens, focus pulls, vertical framing
        track=[
        ('穿过拱廊',(-.73,-47.2,1.32),(.13,-35.47,1.79),(0,-38.2,2.12),(.23,1,5.41),26.,29.,4.,(.0,.0),(-.12,0,.16)),
        ('前庭推轨',(1.14,-24,1.63),(-.78,-13.2,2.19),(.16,.0,4.36),(0,0,3.18),30.,36.,3.2,(.0,0.),(-.22,.0,-.21)),
        ('绕行泉畔',(-5.21,-8.12,1.21),(3.76,-8.43,2.38),(0,.0,2.37),(0,.0,2.79),33.,33.5,2.,(.0,.0),(0,-.962,.158)),
        ('执壶特写',(-1.51,-5.87,3.62),(1.37,-4.53,4.15),(0,-.42,3.847),(.104,-.491,4.075),55.,61.,1.35,(.0,.0),(.26,-.201,.126)),
        ('门廊仰升',(-2.53,17.44,3.09),(2.6,13.71,13.77),(0,28.18,4.135),(.0,28.39,14.78),32.,36.,3.55,(.0,.0),(-.67,1.08,.11)),
        ('飞向钟室',(-11.41,8.9,24.97),(2.19,26.5,33.37),(.0,40.61,28.13),(.0,41,34.15),31.,48.,3.36,(0.,.0),(-1.18,-.069,1.62))]
        def blend(a,b,t):return a+(b-a)*t
        for ix,(title,start,stop,a,b,l0,l1,fs,shift,arc) in enumerate(track):
            first=1001+ix*96
            cam=cam44(first,'49 · '+str(ix+1)+'   '+title,start,a,l0)
            cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9;cam.data.dof.aperture_rotation=.175
            add(cam.data.dof,'aperture_fstop',str(fs)+'/max(.025,d)')
            cam.data.clip_start=.061;cam.data.clip_end=1950.
            cam['剪辑段']=[first,first+95];cam['说明']='可编辑位置、方向、焦距和焦点距离。相邻镜头用标记硬切。'
            prev=None
            for j in sorted(set(list(range(0,96,4))+[95])):
                u=j/95;v=u*.43+.57*u*u*(3-2*u)
                pos=V(start).lerp(V(stop),v)+V(arc)*sin(v*pi)
                target=V(a).lerp(V(b),v)
                if ix==0:
                    target.y=blend(a[1],b[1],sqrt(v))
                    target.z=pos.z+(.086+.03*v)*(target.y-pos.y)
                q=(target-pos).to_track_quat('-Z','Y')
                rot=q.to_euler('XYZ',prev) if prev else q.to_euler('XYZ')
                cam.location=pos;cam.rotation_euler=rot;prev=rot.copy()
                cam.data.lens=blend(l0,l1,v)
                focus=(target-pos).length
                if ix==0:focus=blend(7.4,36.,v)
                if ix==3:
                    t=max(0.,min(1.,(u-.15)/.69));t=t*t*(3-2*t)
                    focus=(pos-V((.21,-.79+t*.261,4.217))).length
                cam.data.dof.focus_distance=focus
                for ob,att in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens'),(cam.data,'dof.focus_distance')]:ob.keyframe_insert(att,frame=first+j)
            for obj in (cam,cam.data):
                for layer in obj.animation_data.action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for fc in bag.fcurves:
                                for pt in fc.keyframe_points:pt.interpolation='BEZIER';pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
            cam.data.display_size=.51
        S.frame_end=1576;S.render.fps=24;S.render.fps_base=1.
        S.frame_start=1001;S.frame_set(1193+43);bpy.context.view_layer.update()
        S.name='特雷森学院 ｜ 4.9 · 从拱廊到钟室'
        S['版本']='V4.6 喷泉 / V4.7 主楼 / V4.9 摄影。V4.4 主轴工程独立保留。'
        S['光照范围']='300 自由调光，301–588 昼夜，590–877 天气，1001–1576 六段运镜。'
        ctrl['时刻']=15.52;ctrl['云量']=.247;ctrl['雨量']=0.;ctrl['雨后湿度']=.196
        ctrl.update_tag();S.frame_set(1236);bpy.context.view_layer.update()
    film49()

    # East court. Its position and use are provisional, documented in the Blender notebook.
    def start410():
        global hall410,walk410,tree410,herb410,probe410,ref410
        ref410='TD516B9214B95 · T52E8906C30E6'
        side=family49('食堂 B')
        for o in list(side.objects):
            if any(k in o.name for k in ['侧厅 ·','弧厅门前石道','弧廊至侧厅']):drop49(o)
        side.name='B ｜ 半圆侧厅 · 用途待核 G06'
        family49('食堂 A').name='A ｜ 半圆侧厅 · 用途待核 G06'
        wings.name='05 ｜ 两侧厅与草庭'
        hall410=layer49(side,'B1 ｜ 弧窗与雨篷',ref410,'G06 · 侧庭方向、功能、分格和门五金暂拟')
        walk410=layer49(side,'B2 ｜ 双穿廊与接缝',ref410,'G06 · 廊深、开口数与分间暂拟')
        tree410=layer49(side,'B3 ｜ 中空老树桩','TA1B8708282C8 · TB475FB5D0E3 · TD516B9214B95','G06 · 暂放东庭，背面根形、洞深与树龄纹为推定')
        herb410=layer49(side,'B4 ｜ 林下小径与草坪',ref410,'G06 · 庭灯、花丛、铺法暂拟')
        probe410=layer49(side,'B5 ｜ 核对位置 · 不渲染',ref410,'打开叠加层查看')
        for c in [hall410,walk410,tree410,herb410]:c.color_tag='COLOR_04'
        probe410.color_tag='COLOR_02'
        for i,(a,b) in enumerate([('c88544','efb977'),('c58848','ebb87d'),('d49251','f2c37e'),('d39054','edb873'),('d4965b','f4c97c')]):
            mineral49('och'+str(i),'蜜色窑砖 '+str(i+1),[a,b,'ffdba8'],0.,.72,5.2)
        mineral49('sash410','栗色烤漆铜框',['3c2f2b','755342','b0855b'],.43,.34,3.8)
        mineral49('br410','拉丝合金',['647482','b1c0c6','e8e7da'],.78,.249,3.1)
        mineral49('grt410','浅杏灰浆',['bd956b','d2ab7d','f8e3c9'],0.,.83,4.6)
        mineral49('fl410','青灰花岗石',['a1a79d','dfddc9','fbf6e5'],.03,.64,2.3,True)
        mineral49('pl410','陶红基脚',['9d5f47','be7a59','dda779'],.02,.71,2.9)
        mineral49('can410','骨白麻布',['d7d1c5','fff9eb','fffef8'],.02,.68,4.4)
        mineral49('ed410','麻布滚边',['bcaf93','e4dac8','fbf2dc'],.04,.55,6.4)
        mat('caulk410','玻璃胶缝','312e34',.42)
        mat('gr410','砖间阴影','978c73',.8)
        mat('shade410','门下暗缝','4a3831',.7)
        for n in range(2):
            key='sky410'+str(n)
            mat(key,'天光玻璃 · 草庭','446b8c',.116,.28)
            m=Nodes44(mats[key].node_tree);sh=next(a for a in m.nt.nodes if a.type=='BSDF_PRINCIPLED')
            p=m.node('NewGeometry','窗面采样',-9,1).outputs[0]
            z=m.node('SeparateXYZ','玻璃高度',-8,3,(p,)).outputs[2]
            v=m.grain('浮法玻璃轻微起伏',-8,0,p,1.65,2.8)
            f=m.range('天空映色',-6,4,z,.37,3.64)
            blue=m.mix('庭院与天光',-4,4,f,srgb(['28518a','27416d'][n]),srgb(['80c3fc','71b7f1'][n]))
            m.set(sh.inputs['Base Color'],m.mix('窗内暖光',-2,4,'min(1,m*.93)',blue,srgb('efbc78')))
            m.set(sh.inputs['Coat Weight'],.36);m.set(sh.inputs['Coat Roughness'],.071)
            m.set(sh.inputs['Emission Color'],m.mix('傍晚',-3,-3,'min(1,m*1.32)',blue,srgb('ffd095')))
            m.set(sh.inputs['Emission Strength'],'.16+m*'+str(1.78-.66*n))
            m.set(sh.inputs['Normal'],m.node('Bump','反光起伏',-3,0,(.116,.022,v)).outputs[0])
    def courtlight410(name,loc,w,tint,sz,aim=None):
        d=bpy.data.lights.new(name,'AREA' if aim else 'POINT');d.color=tint;add(d,'energy',str(w)+'*m')
        o=bpy.data.objects.new(name,d);herb410.objects.link(o);o.location=loc
        if aim:d.shape='DISK';d.size=sz;o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
        else:d.shadow_soft_size=sz
    def patch410(m,rows,k,sm=True):
        p=None
        for row in rows:
            a=m.verts(row)
            if p is not None:m.bridge(p,a,k,sm,False)
            p=a
    def sector410(m,x,y,a,b,r,R,bottom,top,k,n=50):
        m.loft([[(x+rr*sin(u),y-rr*cos(u),z)for rr,z in [(r,bottom),(r,top),(R,top),(R,bottom)]] for u in [a+(b-a)*i/n for i in range(n+1)]],k,n>6)
    def course410(m,rng,x1,x2,z,h,d,space=.389):
        if x2-x1<.035:return
        x=x1
        while x<x2-.02:
            w=min(x2-x,space if x>x1 or round(z/h)%2==0 else .53*space)
            if x2-x-w<.108:w=x2-x
            m.box(x+w/2,d+rng.uniform(-.003,.003),z+.005,w-.01,.048,h-.01,'och'+str(rng.randrange(5)))
            x+=w
    def arcHall410():
        rr=random.Random(410);r=6.86;half=pi*r/14
        M=Mesh()
        for l,h,z,t,k in [(6.45,r+.015,.003,.681,'pl410'),(6.63,r+.071,.668,.094,'fl410'),(6.32,r+.13,4.275,.11,'ed410'),(6.32,r+.265,4.371,.168,'lime47'),(6.72,r+.21,4.519,.113,'chalk47'),(6.4,r+.329,4.627,.25,'chalk47'),(6.75,r+.335,4.876,.144,'rim'),(6.69,r+.369,5.018,.774,'chalk47'),(6.82,r+.398,5.792,.096,'pil'),(.001,r+.282,5.778,.072,'deck')]:
            if z<1:
                for sign in [-1,1]:sector410(M,57,2,-pi/2+(-pi/2 if sign<0 else 1.16/r),-pi/2+(-1.16/r if sign<0 else pi/2),l,h,z,z+t,k,128)
            else:sector410(M,57,2,-pi,0,l,h,z,z+t,k,224)
        for i in range(63):
            a=-pi+pi*i/63
            sector410(M,57,2,a+.00055,a+pi/63-.00055,r+.282,r+.433,5.888,5.989,'chalk47',5)
        M.put('弧檐 ｜ 分节压顶、雨线与赤陶基座',hall410,bev=.004)
        for j in range(-3,4):
            a=-pi/2+j*pi/7
            def bend(x,y,z):return (57+(r-y)*sin(a+x/r),2-(r-y)*cos(a+x/r),z)
            door=j==0
            m=Mesh()
            # Open reveals made of annular masonry, split horizontally so adjacent faces meet exactly.
            hr=1.19 if door else 1.315
            for sign in [-1,1]:
                x1,x2=sorted((sign*hr,sign*half))
                m.box((x1+x2)/2,.144,.721,x2-x1,.287,3.56,'grt410')
            if door:
                m.box(0,.15,3.46,2*hr,.3,.87,'grt410')
            else:
                m.box(0,.15,.723,2*hr,.3,.279,'grt410')
                m.spandrel(0,.15,2.878,hr,1.038,4.316,.3,'grt410',48)
            for i in range(20):
                z=.728+i*.179
                if door:span=hr if z<3.455 else 0.
                else:span=hr*sqrt(max(0.,1-(max(0,z-2.883)/1.038)**2)) if z+.179>1.002 else 0.
                if not span:course410(m,rr,-half,half,z,.179,.002)
                else:
                    course410(m,rr,-half,-span,z,.179,.002)
                    course410(m,rr,span,half,z,.179,.002)
            m.v=[bend(*p) for p in m.v]
            m.put('蜂蜜砖 ｜ 第 %02d 跨'%(j+4),hall410,bev=.004)
            m=Mesh()
            if not door:
                for d,w,k,h in [(.133,.284,'sash410',.11),(.03,.183,'sash410',.058),(.064,.153,'trim47',.012)]:
                    rad=1.238 if h==.11 else (1.211 if h==.058 else 1.23)
                    m.arch(0,d,2.884,rad,rad-.274,h,w,k,58)
                    for s1 in [-1,1]:m.box((rad+h*.5)*s1,d,.991,h,w,1.897,k)
                    m.box(0,d,1.013,2*(rad+h),w,h,k)
                m.box(0,.079,2.799,2.47,.169,.117,'sash410')
                m.box(0,-.002,2.828,2.435,.024,.019,'trim47')
                for v in [pi*.25,pi*.5,pi*.75]:
                    m.rod((0,.058,2.89),(1.24*cos(v),.058,2.89+.975*sin(v)),.043,'sash410',12)
                m.rod((0,.041,2.913),(0,-.03,2.913),.09,'sash410',20)
                m.rod((0,-.026,2.913),(0,-.047,2.913),.042,'trim47',16)
                m.box(0,.125,1.076,2.515,.038,1.808,'sky410'+str(j%2))
                m.opening(0,.125,2.876,2.89,1.255,.967,.038,'sky4100',48)
                for s1 in [-1,1]:m.box(1.21*s1,.094,1.078,.036,.045,1.72,'caulk410')
                m.box(0,.049,.942,2.747,.341,.094,'fl410')
                m.box(0,-.099,.934,2.746,.032,.025,'ed410')
                m.put('扇窗 ｜ 内凹窗洞与铜包辐条',hall410,57+6.84*sin(a),2-6.84*cos(a),0,a,bev=.005)
            else:
                for side in [-1,1]:
                    m.box(1.17*side,.116,.108,.127,.328,3.358,'sash410')
                    for x in [.046,.662,1.067]:
                        m.box(side*x,.095,.102,.069,.158,3.291,'sash410')
                    m.box(.542*side,.132,.16,1.076,.041,3.19,'sky4100')
                    m.box(.341*side,.017,.095,.647,.055,.093,'br410')
                    for z in [.597,2.118]:
                        m.cyl(.663*side,.004,z,.028,.187,'br410',16)
                        for h in [.012,.056,.131,.174]:m.hoop(.663*side,.004,z+h,.029,.004,'trim47',16)
                    m.box(.148*side,.099,1.014,.073,.046,.529,'br410')
                    for h in [1.064,1.497]:
                        x=.148*side
                        m.rod((x,.095,h),(x,.042,h),.039,'br410',24)
                        m.rod((x,.038,h),(x,-.051,h),.019,'br410',20)
                        m.rod((x,-.044,h),(x,-.06,h),.025,'trim47',20)
                    m.cyl(x,-.055,1.038,.026,.491,'br410',28)
                for z,h in [(2.412,.111),(3.295,.166)]:m.box(0,.092,z,2.371,.204,h,'sash410')
                m.box(0,-.184,.042,2.56,1.245,.076,'fl410')
                for i in range(3):m.box(0,-.352-.059*i,.118,2.419,.031,.004,'br410')
                m.put('双开门 ｜ 玻璃边扇、拉手与合页',hall410,50.14,2,0,a,bev=.006)
                m=Mesh()
                def tent(theta,v,off=0.):
                    b=1+off+.0098*sin(theta*14)**2*cos(v)
                    return (1.452*cos(v)*cos(theta)*b,.205-1.573*cos(v)*sin(theta)*b,3.139+1.029*sin(v)*b)
                patch410(m,[[tent(q*pi/168,v*1.5705/38) for q in range(169)] for v in range(39)],'can410')
                for k in range(15):
                    m.tube([tent(pi*k/14,v*1.568/31,.001)for v in range(32)],.009,'ed410',8)
                    m.tube([tent(pi*k/14,v*1.568/31,-.025)for v in range(32)],.014,'br410',9)
                for rad,z,k in [(.038,.0,'ed410'),(.014,.02,'pil'),(.022,-.04,'br410')]:
                    m.tube([(x,y,h+z) for x,y,h in [tent(i*pi/140,0) for i in range(141)]],rad,k,10)
                for sign in [-1,1]:
                    m.box(1.357*sign,.114,2.999,.104,.242,.314,'br410')
                    m.rod((1.357*sign,.102,3.012),(1.247*sign,-.511,3.131),.019,'br410',10)
                m.put('扇骨雨篷 ｜ 十四片织面与内撑',hall410,50.14,2,0,a)
                courtlight410('门檐暖光',(49.71,2,3.024),95,(1,.67,.43),.66,(48.24,2,.0))
        S['G06 · 侧庭门窗']='六扇辐射拱窗、一组双扇门。门位置及各开间为推定。'
    start410()
    arcHall410()

    def willow410():
        # One continuous cross section from the flaring roots, over the broken sapwood, down the hollow.
        q=random.Random(605);U=q.uniform;X=45.11;Y=8.45
        for k,lo,mid,hi in [('bark410','493721','86633c','bf9d60'),('dry410','553d22','937544','d5b36e'),('wet410','2b1e18','624326','987248'),('fork410','735331','b18a4d','dbba7f'),('rim410','906739','c4985e','efd291'),('split410','211812','362519','63452c')]:
            grain=k=='rim410'
            mat(k,'年轮与刀痕' if grain else '侧庭树桩 · 纵向木纤维',mid,.782)
            N=Nodes44(mats[k].node_tree)
            sh=next(n for n in N.nt.nodes if n.type=='BSDF_PRINCIPLED')
            p=N.node('TexCoord','原木轴',-11,0).outputs['Object']
            b=N.vec('树皮纹向',-10,1,'MULTIPLY',p,(1.1,1.,.085 if not grain else .019))
            v=N.grain('粗纹起伏',-8,1,b,9.7,4.2)
            fiber=N.grain('细纤维',-8,-2,b,74,3.7)
            if grain:
                rad=N.vec('年轮中心',-8,4,'LENGTH',b)
                d=N.op('偏心年轮',-6,4,'MULTIPLY_ADD',v,5.1,N.op('轮宽',-7,3,'MULTIPLY',rad,194.))
                tone=N.op('明暗过渡',-4,4,'MULTIPLY_ADD',N.op('木材径切',-5,4,'SINE',d),.138,v)
            else:tone=v
            base=N.mix('早材与晚材',-4,1,N.range('纹理分布',-5,2,tone,.29,.602),srgb(lo),srgb(mid))
            col=N.mix('纤维高光',-2,2,N.range('峰值',-4,0,fiber,.47,.693,0.,.51),base,srgb(hi))
            N.set(sh.inputs['Base Color'],N.mix('淋湿后的深色',0,3,'.31*w',col,srgb(lo)))
            N.set(sh.inputs['Roughness'],'.72-.30*w')
            N.set(sh.inputs['Coat Weight'],'.039+.18*w')
            bump=N.node('Bump','纤维脊线',-4,-2,(.42,.0031,fiber)).outputs[0]
            N.set(sh.inputs['Normal'],N.node('Bump','木质纹沟',-2,-2,(.41,.006 if grain else .024,tone,bump)).outputs[0])
        nr=280;flutes=[(tau*(i+U(-.27,.27))/9,U(.25,.61),U(.123,.224)) for i in range(9)]
        def lobe(a):
            return sum(d*exp(-((atan2(sin(a-u),cos(a-u)))/w)**2) for u,d,w in flutes)
        def ttop(a):
            return .912+.032*cos(a*2+.3)+.024*sin(3*a)+.012*cos(9*a)+.006*sin(24*a)+.006*sin(51*a)
        def e(a):return .74+.038*cos(4*a)+.027*sin(3*a)+.014*cos(8*a+.6)
        def pt(a,b,z):return (b*cos(a)+.038*z,b*sin(a)+.014*z,z)
        def bark(a,t):
            w=a+.098*sin(2*a+3*t)*(.83-t*.46)+.034*sin(t*4.5+a*4.)
            return e(a)+.024*cos(14*w)+.017*cos(29*w+1.7)+.009*sin(67*w)+.007*cos(46*w+3*a)+(.23+lobe(a))*(1-t)**3+.065*lobe(a)+.009*cos(21*w+8*t)
        m=Mesh()
        last=None
        for h in range(35):
            t=h/34
            ring=m.verts([pt(a,bark(a,t),-.049*(1-t)+ttop(a)*t) for a in [tau*i/nr for i in range(nr)]])
            if last:
                for i in range(nr):
                    a=(i-.48)*tau/nr;score=cos(14*(a+.08*sin(2*a+3*t)))+.63*sin(5*a+t)
                    k='wet410' if score<-.94 else ('dry410' if score>.66 else 'bark410')
                    m.face([last[i-1],last[i],ring[i],ring[i-1]],k,True)
            else:m.face(ring[::-1],'wet410')
            last=ring
        def bore(a):return .535+.014*cos(6*a)+.034*sin(3*a)+.018*sin(5*a)+.009*sin(21*a)
        for d,k in [(0,'dry410'),(.067,'fork410'),(.165,'rim410'),(.49,'rim410'),(.865,'rim410'),(.974,'rim410'),(1,'fork410')]:
            ring=m.verts([pt(a,bark(a,1)*(1-d)+bore(a)*d-.0064,ttop(a)+.017+.012*sin(d*pi)+.005*sin(8*a+d)) for a in [tau*i/nr for i in range(nr)]])
            m.bridge(last,ring,k,True);last=ring
        for j in range(1,25):
            t=j/24
            ring=m.verts([pt(a,(bore(a)-.02-.124*t+.016*sin(13*a+2*t)+.008*cos(42*a))*(1-.23*t**8),ttop(a)*(1-t)+.163*t+.016*cos(6*a)*t) for a in [tau*i/nr for i in range(nr)]])
            m.bridge(last,ring,'wet410' if j<16 else 'split410',True);last=ring
        m.face(last,'wet410')
        ob=m.put('中空树桩 ｜ 根张、断面与内壁',tree410,X,Y,0)
        ob['待核']='G06 · 以 TA1B8708282C8 辨认空腔，深度和年轮另绘。'
        m=Mesh()
        for i in range(83):
            a=U(0,tau);off=U(-.14,.14);t0=U(.0,.56);n=q.randint(14,30);J=[]
            for j in range(n):
                t=t0+(.967-t0)*j/(n-1);u=a+off*sin(3*t+a)+.022*sin(11*t+a)
                z=ttop(u)*t-.049*(1-t);J.append(pt(u,bark(u,t)-.003,z))
            m.tube(J,U(.003,.008),'split410' if i%3 else 'fork410',5)
        for i in range(22):
            a=U(0,tau);h=U(.019,.159);s=U(.002,.011)
            for sign in [-1,1]:
                path=[]
                for j in range(7):
                    t=j/6;u=a+.012*sin(7*t)+sign*s*(1-t);d=h*t/(bark(u,1)-bore(u));b=bark(u,1)*(1-d)+bore(u)*d-.006
                    path.append(pt(u,b,ttop(u)+.02+.012*sin(d*pi)+.005*sin(8*u+d)))
                if sign<0:p1=m.verts(path)
                else:m.bridge(m.verts(path),p1,'split410',False,False)
        m.put('径裂 ｜ 断口细纹与老皮沟槽',tree410,X,Y,0)
        m=Mesh();m.ball(.0,.0,.168,.37,.36,.046,'wet410',24)
        for j in range(270):
            a=U(0,tau);r0=U(.85,1.16)+lobe(a);h=U(.008,.041)
            m.ball(cos(a)*r0,sin(a)*r0,.006,h,h*.58,h*.58,q.choice(['bark410','wet410','dry410']),6)
        m.put('风化树屑',tree410,X,Y,0)
        # Reuse existing seasonal grass and blossoms without changing the V4.4 plant library.
        patches=[bpy.data.meshes['草丛 %d · 四叶分蘖'%i]for i in range(5)]
        flowers=[bpy.data.meshes['白花与酢浆草 %02d'%i]for i in range(8)]
        for i in range(9):
            for j in range(10):
                x=36.6+1.618*i;y=3.42+1.618*j
                if hypot(57-x,2-y)<9.58:continue
                if x>48.52 and y<8.9:continue
                link(q.choice(patches),'侧庭 ｜ 草坪分块',herb410,x,y,0,(i+j)*pi/2,(1.65,1.65,U(.72,1.02)))
        for j in range(49):
            u=U(37,50.2);v=U(3.78,17.8)
            for h in range(q.randint(2,7)):
                x=u+U(-.42,.42);y=v+U(-.42,.42)
                if hypot(x-X,y-Y)<1.04 or hypot(x-57,y-2)<8.82:continue
                obj=link(q.choice(flowers),'白花 ｜ 草庭',herb410,x,y,.0,U(0,tau),U(.582,1.08))
                for attr in ['hide_render','hide_viewport']:
                    f=obj.driver_add(attr);d=f.driver;d.expression='s==2';var=d.variables.new();var.name='s';var.type='SINGLE_PROP';var.targets[0].id=ctrl;var.targets[0].data_path='["叶季"]'
    willow410()

    def link410():
        rq=random.Random(13947)
        # Eight bays, two cut all the way through. Their backs share the same spring line.
        start=26.45;L=57-start;cell=L/8;mid=start+.5*L
        roof=Mesh()
        roof.box(mid,-19,4.353,L+.082,3.234,.152,'lime47')
        roof.box(mid,-19,4.498,L+.19,3.516,.183,'chalk47')
        roof.box(mid,-19,4.672,L+.323,3.65,.056,'rim')
        roof.rectroof(mid,-19,4.718,L+.44,3.77,.724,.051,.974,'tile')
        roof.box(mid,-19,5.441,L+.31,1.874,.049,'zinc47')
        for j in range(53):
            x=start+j*L/52
            for d in [-1,1]:roof.rod((x,-19+d*1.864,4.73),(x,-19+d*.901,5.458),.019,'light',8)
        for j in range(9):
            x=start+j*cell
            for s in (-1,1):
                for z,h,w,d,k in [(0,.287,.396,.32,'fl410'),(.28,3.936,.292,.22,'chalk47'),(4.19,.154,.388,.32,'lime47'),(4.32,.098,.47,.373,'pil')]:
                    roof.box(x,-19+s*1.553,z,w,d,h,k)
        roof.put('青锌连廊 ｜ 折边、横缝、壁柱',walk410,bev=.006)
        for j in range(8):
            x=start+(j+.5)*cell;M=Mesh();w=cell/2
            through=j in (2,5)
            if through:
                z=2.53;r=1.466
                for sign in [-1,1]:
                    M.box(sign*(w+r)*.5,0,0,w-r,3.1,4.37,'brick')
                    M.box(sign*(w+r)*.5,0,.012,w-r+.034,3.13,.242,'fl410')
                M.spandrel(0,0,z,r,1.443,4.37,3.1,'brick',64)
                for sign in [-1,1]:
                    M.arch(0,1.56*sign,z,r-.016,1.421,.133,.15,'lime47',60)
                    for k in [-1,1]:
                        M.box(k*(r+.055),sign*1.56,0,.14,.162,z,'chalk47')
                        M.box(k*(r+.053),sign*1.587,z-.141,.204,.237,.141,'lime47')
                    for k in range(19):
                        startA=pi*k/19;stopA=pi*(k+1)/19
                        M.arch(0,sign*1.651,z,r-.022,1.431,.129 if k!=9 else .21,.081,'chalk47',5,(startA+.002,stopA-.002))
                M.arch(0,0,z,r-.046,1.394,.075,3.128,'plinth',48)
                for k in [-1,1]:
                    M.box(k*(r-.031),0,.001,.049,3.124,z,'plinth')
                    M.box(k*(r-.062),0,.021,.093,3.073,.242,'sill')
                for k in range(-4,5):
                    for v in range(4):
                        M.box((v-1.5)*.699,k*.632,.005,.691,.625,.066,'fl410')
                courtlight410('拱下漫射',(x,-19,3.618),102,(1,.759,.526),.6)
            else:
                M.box(0,0,0,cell-.003,3.1,4.388,'brick')
                M.box(0,0,.016,cell,3.22,.221,'fl410')
                for sign in [-1,1]:
                    a=sign*1.61
                    M.opening(0,sign*1.57,.842,2.952,.766,.643,.07,'sky4100',44)
                    M.arch(0,a,2.95,.727,.608,.124,.146,'chalk47',42)
                    M.arch(0,a+sign*.07,2.95,.779,.659,.038,.073,'pil',42)
                    for k in [-1,1]:M.box(.777*k,a,.777,.11,.163,2.179,'chalk47')
                    M.box(0,a,.743,1.755,.273,.133,'fl410')
                    M.box(0,a,2.907,1.55,.146,.092,'wh')
                    M.box(0,a,.86,.058,.087,2.131,'wh')
                    for i in range(3):M.box(0,a,1.359+i*.512,1.57,.103,.041,'wh')
                    for th in [pi*.25,pi*.5,pi*.75]:M.rod((0,a,2.95),(.736*cos(th),a,2.95+.656*sin(th)),.025,'wh',8)
                    M.arch(0,a,2.95,.194,.124,.043,.125,'wh',20)
            M.put(('穿行拱洞' if through else '拱廊窗格')+' · %02d'%(j+1),walk410,x,-19,0,bev=.004)
        M=Mesh()
        sector410(M,57,2,-pi,0,6.38,8.617,-.008,.062,'gr410',157)
        for k in range(4):
            count=29+2*k;rr=6.664+k*.485
            for j in range(count):
                low=-pi+pi*j/count;high=low+pi/count
                sector410(M,57,2,low+.00083,high-.00083,rr+.006,rr+.479,.06,.09+rq.uniform(-.001,.001),'fl410',5)
        for i in range(54):
            a=-pi+pi*i/54
            sector410(M,57,2,a+.001,a+pi/54-.001,8.608,8.731,.026,.093,'lime47',6)
        M.put('放射环铺 ｜ 弧边石与花岗岩',herb410,bev=.003)
        M=Mesh()
        for sign in [-1,1]:
            y=2+sign*1.187
            M.box(49.21,y,.089,.36,.235,.011,'shade410')
            for j in range(15):M.box(49.061+.0214*j,y,.099,.011,.236,.009,'br410')
        M.put('细格排水口',herb410,bev=.002)
        lampSrc=next(o for o in S.objects if o.name.startswith('横路 · 庭灯') and o.location.x>43)
        lampSrc.location.x=47.66;lampSrc.location.y=3.99
        for k,(x,y) in enumerate([(47.66,3.99),(39.38,-3.22),(36,3.34),(48.83,-9.18)]):
            if k:link(lampSrc.data,'侧庭铸铁灯',herb410,x,y,0)
            courtlight410('草庭照明',(x-.24,y,4.04),285,(1,.795,.528),.49)
        courtlight410('扇窗下方漫光',(51.87,7.37,2.55),131,(1,.692,.392),2.34,(49.6,9.61,.0))
        courtlight410('坡屋檐下漫光',(50.79,5.7,3.2),87,(1,.708,.47),1.94,(47.34,4.43,.12))
        return cell
    def weather410():
        gen=next(g for g in mats['field'].node_tree.nodes if g.type=='GROUP' and g.label.startswith('覆雪')).node_tree
        for key in ('fl410','pl410','sash410','bark410','dry410','fork410','wet410','rim410','can410','ed410','br410'):
            nt=mats[key].node_tree
            out=next(g for g in nt.nodes if g.type=='OUTPUT_MATERIAL')
            o=out.inputs[0].links[0].from_socket;group=nt.nodes.new('ShaderNodeGroup');group.node_tree=gen;group.label='院内覆雪'
            group.location=out.location.copy();out.location.x+=278
            group.inputs[1].default_value=float(key=='fl410');group.inputs[2].default_value=1.12
            nt.links.new(o,group.inputs[0]);nt.links.new(group.outputs[0],out.inputs[0])
        rng=random.Random(4748);U=rng.uniform
        for kind,count,prev in [('rain',10247,'雨 · 分层风迹'),('snow',4812,'雪 · 横风与涡流')]:
            ref=next(n.inputs['Object'].default_value for n in S.objects[prev].modifiers[0].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo')
            row=[]
            for i in range(count):
                x=U(29.,59.6);y=U(-21,23);pad=0.
                if hypot(x-57,y-2)<7.33 or x>56.68:pad=7.68
                elif x>48.45 and abs(y-2)<1.67:pad=4.25
                elif abs(y+19)<2.01:pad=5.64
                elif hypot(x-45.11,y-8.45)<.87:pad=.95
                elif hypot(x-57,y-2)<8.71:pad=.102
                elif abs(y)<2.3:pad=.069
                row.append([x,y,pad,U(0,1),rng.choice([4,5,6] if kind=='rain' else [1,1,2]),U(.46,1.17),U(0,1),16.-pad])
            obj=airfield44('侧庭 · '+('落雨' if kind=='rain' else '飞雪'),kind,row,ref)
            obj['待核']='G06 · 仅以屋面、廊顶与篷顶的近似外界确定落点'
    link410()
    weather410()

    cam44(975,'31 · 侧庭',(42.54,19.87,1.54),(46.34,5.1,1.895),31.5)
    cam44(981,'32 · 树桩',(43.86,12.22,2.51),(45.13,8.45,.392),42.)
    cam44(987,'33 · 弧厅',(42.41,-.71,1.56),(50.26,2.15,2.18),28.6)
    cam44(993,'34 · 穿廊',(40.78,-7.4,1.58),(46.95,-19.21,2.24),25.)

    def finish410():
        M=Mesh();q=random.Random(13113);cell=(57-26.45)/8
        # Two approaches from the cross path. First segment lies under the arch.
        for p in (2,5):
            x=26.45+(p+.5)*cell
            for k in range(24):
                y=-16.155+(k+.5)*.575
                for j in range(4):
                    M.box(x+(j-1.5)*.698,y,.008,.69,.564,.057+q.uniform(-.0007,.001),'fl410')
                for s in [-1,1]:M.box(x+s*1.438,y,.0,.089,.569,.076,'lime47')
            for k in range(7):
                for j in range(4):M.box(x+(j-1.5)*.698,-21.842-(k+.5)*.587,.003,.69,.576,.065,'fl410')
        M.put('两道引路 ｜ 与拱下石材相接',herb410,bev=.004)
        for k in range(45):
            x=q.uniform(37.95,43.74)
            y=q.uniform(-15.78,-5.15)
            small=link(bpy.data.meshes['白花与酢浆草 %02d'%q.randrange(8)],'小径边 ｜ 低花',herb410,x,y,0,q.random()*tau,q.uniform(.59,.91))
            show42(small,'s==2')
        for j in range(8):
            for k in range(4):
                x=38.46+k*1.79;y=-15.57+j*1.593
                link(bpy.data.meshes['草丛 %d · 四叶分蘖'%q.randrange(5)],'穿廊边草',herb410,x,y,0,0,(1.821,1.686,.973))
        marks={m.frame:m for m in S.timeline_markers}
        for idx,n,pos,tip in [(975,'侧庭归属',(45.1,7.1,2.56),'入口与邻楼同框'),(981,'中空树桩',(45.11,8.45,1.27),'俯视洞口与背面根部'),(987,'半圆门窗',(49.13,2,3.4),'正对入口以及雨篷内侧'),(993,'双穿廊',(47.45,-17.12,3.5),'背对主楼拍廊背与出口')]:
            o=bpy.data.objects.new('G06 · '+n,None);probe410.objects.link(o)
            o.location=pos;o.empty_display_type='CIRCLE';o.empty_display_size=.41;o.show_name=True;o.show_in_front=True;o.hide_render=True;o['请补']=tip;o['机位']=idx
            cam=marks[idx].camera;cam['待核']=tip;cam['图源']=ref410
        for col,code in [(hall410,'G06c'),(walk410,'G06d'),(tree410,'G06b'),(herb410,'G06e')]:
            for obj in col.objects:
                obj['补图编号']=code;obj['假设记录']=col['待核']
        S.frame_start=1001;S.frame_end=1576;S.use_preview_range=False
        marks[300].camera=marks[975].camera;S.camera=marks[975].camera
        ctrl['时刻']=15.18;ctrl['云量']=.195;ctrl['雨量']=0.;ctrl['雨后湿度']=.087
        ctrl.update_tag();S.frame_set(300);bpy.context.view_layer.update()
        S.name='特雷森学院 ｜ 4.10 · 侧庭与半圆厅'
        S['版本']='V4.10 侧庭。继承 V4.9 主轴。G06 为待核区。'
        S['补图记录']='02_补图与推定  ·  B1 至 B5 按素材拆分。A/B 为工作编号。'
    finish410()
    def clay_upgrade(S):
        import bpy, random, math
        from math import pi, sin, cos, hypot, sqrt, ceil
        from mathutils import Vector as V
        ctl=S.objects['43.1 ｜ 实际时刻与天空']
        if '4101' in S:raise RuntimeError('本场景已包含 4.10.1 侧厅砖墙')
        old=[q for q in S.objects if q.name.startswith('蜂蜜砖 ｜ 第')]
        if len(old)!=7 or any(q.matrix_world.translation.length>.0001 for q in old):
            raise RuntimeError('请打开原版 4.10 侧庭工程。升级只适用于未移位的半圆厅。')
        hall=old[0].users_collection[0]
        if any(t.frame in (995,997,999) for t in S.timeline_markers):raise RuntimeError('995、997、999 帧已用，请先检查版本。')
        c=bpy.data.collections.new('B1a ｜ 黄陶砖 · 连续砌筑')
        hall.children.link(c);c.color_tag='COLOR_02'
        c['图源']='TD516B9214B95 · 仅确认暖黄色弧面、扇窗和红色墙脚'
        c['待核']='G06c · 砖型、灰缝、放射券砖、陶板分块和雨痕均为设计推定。'
        def paint(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
        def fired(title,pair,joint=False,skirt=False):
            d=bpy.data.materials.new('B10 · '+title);d.diffuse_color=paint(pair[1]);d.use_nodes=True
            nt=d.node_tree;nt.nodes.clear()
            def setv(s,t):
                if isinstance(t,bpy.types.NodeSocket):nt.links.new(t,s)
                else:s.default_value=t
            def node(typ,x,y,t):
                a=nt.nodes.new('ShaderNode'+typ);a.location=(220*x,210*y);a.label=t
                return a
            def tex(t,x,y,v,scale,detail,rough=.583):
                a=node('TexNoise',x,y,t)
                for field,k in [('Vector',v),('Scale',scale),('Detail',detail),('Roughness',rough)]:setv(a.inputs[field],k)
                return a.outputs[0]
            def scalar(t,x,y,op,*arg):
                a=node('Math',x,y,t);a.operation=op
                for i,v in enumerate(arg):setv(a.inputs[i],v)
                return a.outputs[0]
            def vop(t,x,y,op,l,r):
                a=node('VectorMath',x,y,t);a.operation=op;setv(a.inputs[0],l);setv(a.inputs[1],r);return a.outputs[0]
            def fade(t,x,y,v,aa,bb,l=0.,r=1.):
                a=node('MapRange',x,y,t);a.clamp=True;a.interpolation_type='SMOOTHSTEP'
                for i,k in enumerate([v,aa,bb,l,r]):setv(a.inputs[i],k)
                return a.outputs[0]
            def tint(t,x,y,f,u,v,op='MIX'):
                a=node('MixRGB',x,y,t);a.blend_type=op
                for i,k in enumerate((f,u,v)):setv(a.inputs[i],k)
                return a.outputs[0]
            def bump(t,x,y,v,k,r,p=None):
                a=node('Bump',x,y,t)
                for i,j in [('Strength',k),('Distance',r),('Height',v)]:setv(a.inputs[i],j)
                if p:setv(a.inputs['Normal'],p)
                return a.outputs[0]
            p=node('TexCoord',-15,4,'材料空间').outputs['Object']
            z=node('SeparateXYZ',-14,-6,'基脚与雨影');setv(z.inputs[0],p);z=z.outputs[2]
            a=node('Attribute',-15,7,'单砖烧成差异');a.attribute_name='Kiln'
            attr=a.outputs['Vector']
            q=node('SeparateXYZ',-13,8,'窑色 · 边沿 · 纹理位移');setv(q.inputs[0],attr)
            offset=scalar('错开相邻砖纹',-13,5,'MULTIPLY',q.outputs[2],15.18)
            point=vop('陶坯独立取样',-12,4,'ADD',p,offset)
            press=vop('横向压痕',-11,6,'MULTIPLY',point,(.88,.88,3.9 if not joint else 1.35))
            streak=tex('压制泥层',-10,7,press,9.7,4.2)
            grain=tex('烧结砂粒',-10,4,point,62.5 if not joint else 110.,4.6,.65)
            fine=tex('近处矿物与微孔',-10,1,point,294.,2.7)
            wide=tex('手工抹平',-10,-2,point,6.2,4.)
            patina=tex('迎雨面细水痕',-10,-6,vop('下渗方向',-11,-5,'MULTIPLY',p,(8.,8.,.77)),1.85,3.5)
            base=tint('火候渐色',-10,9,q.outputs[0],paint(pair[0]),paint(pair[1]))
            s=fade('温润层理',-8,7,streak,.265,.732,.835 if not joint else .90,1.129)
            col=tint('窑内还原色',-7,9,1.,base,s,'MULTIPLY')
            s=fade('砂砾明度',-8,4,grain,.27,.73,.768,1.179)
            col=tint('细砂',-6,8,1.,col,s,'MULTIPLY')
            chalk=fade('浆边断续',-7,6,grain,.31,.605,.04,.39)
            lip=scalar('边缘粉化',-6,6,'MULTIPLY',chalk,q.outputs[1])
            col=tint('磨边露胎',-5,8,lip,col,paint('e8c9a7' if not skirt else 'cb9c81'))
            pores=fade('气孔',-8,2,fine,.31,.175,0.,.66)
            pale=fade('石英',-7,1,fine,.676,.817,0.,.76)
            small=tex('烧土细小夹砂',-10,-9,point,153.,2.1,.49)
            seeds=fade('零散烧斑',-8,-9,small,.315,.192,0.,.72)
            line=tex('陶坯挤出细痕',-9,-12,vop('拉坯纹理',-11,-11,'MULTIPLY',point,(.8,.8,10.1)),19.3,2.65)
            etch=fade('断续压痕',-7,-12,line,.421,.26,0.,.33 if not joint else .033)
            finegrit=scalar('细砂与细纹',-5,-10,'MAXIMUM',etch,seeds)
            col=tint('暗砂',-5,10,finegrit,col,paint('634336'))
            col=tint('陶孔暗面',-4,8,pores,col,paint('533e2e'))
            col=tint('云母与白砂',-3,8,pale,col,paint('f7e1c4'))
            fo=fade('基脚沉色',-8,-4,z,.08 if skirt else .76,.45 if skirt else 1.23,1.,0.)
            top=fade('挑檐遮雨',-7,-6,z,3.27,4.28,1.,.14)
            damp=fade('竖向湿差',-7,-3,patina,.24,.7,.38,1.)
            local=scalar('局部吸水',-5,-4,'MULTIPLY',damp,top)
            aging=scalar('基脚溅水',-4,-3,'MULTIPLY',fo,local)
            col=tint('近地矿物色',-2,8,scalar('表面沉积',-3,-3,'MULTIPLY',aging,.37),col,paint('725036' if not skirt else '594539'))
            wet=node('Value',-5,-6,'联动 · 实际湿度');wet.outputs[0].default_value=0.
            dr=wet.outputs[0].driver_add('default_value').driver;dr.type='SCRIPTED'
            v=dr.variables.new();v.name='wet';v.type='SINGLE_PROP';v.targets[0].id=ctl;v.targets[0].data_path='["湿度"]'
            dr.expression='wet'
            wet=scalar('墙面受雨',-3,-5,'MULTIPLY',local,wet.outputs[0])
            col=tint('吸湿加深',0,8,wet,col,(.49,.434,.394,1.) if not joint else (.53,.452,.393,1.),'MULTIPLY')
            rough=fade('烧面光泽',-4,3,grain,.28,.72,.66 if not joint else .77,.85 if not joint else .93)
            r=scalar('水膜压低粗糙度',-1,3,'MULTIPLY_ADD',wet,-.37 if not joint else -.151,rough)
            h=bump('缓慢挤压起伏',-5,1,wide,.56,.0046)
            h=bump('浅拉丝',-4,-.6,streak,.52,.00264 if not joint else .0012,h)
            h=bump('细砂与气泡',-3,1,grain,.57,.0025 if not joint else .0033,h)
            h=bump('釉下微孔',-2,-.6,fine,.49,.00106,h)
            h=bump('泥坯砂眼',0,-1,finegrit,.69,.00189,h);h.node.invert=True
            h=bump('小孔凹入',0,1,pores,.47,.00094,h);h.node.invert=True
            sh=node('BsdfPrincipled',2,7,'哑光石灰砂浆' if joint else '无釉烧结陶')
            for tag,val in [('Base Color',col),('Roughness',r),('Normal',h),('Specular IOR Level',.28),('Coat Weight',scalar('断续水膜',0,-3,'MULTIPLY',wet,.026 if joint else .126)),('Coat Roughness',.245),('Coat Normal',h)]:setv(sh.inputs[tag],val)
            out=node('OutputMaterial',4,7,'Cycles');setv(out.inputs[0],sh.outputs[0])
            return d
        clay=fired('麦芽黄陶 · 低光泽',('ac794d','d6ac7c'))
        lime=fired('石灰与浅砂',('b59875','ceb38f'),True)
        foot=fired('陶红墙裙',('875647','a16a54'),False,True)
        stone=fired('暗基座 · 岩灰',('76695c','9b8b77'),False,True)

        R=6.86;pitch=pi*R/7;end=3.5*pitch;sp=2.884
        rng=random.Random(18561);U=rng.uniform
        def xyz(x,z,d):return (57-(R+d)*cos(x/R),2-(R+d)*sin(x/R),z)
        class Pieces:
            def __init__(self):
                self.v=[];self.f=[];self.att=[];self.n=0
            def out(self,name,material):
                mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.materials.append(material);mesh.update()
                a=mesh.attributes.new('Kiln','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',self.att)
                obj=bpy.data.objects.new(name,mesh);c.objects.link(obj);obj['件数']=self.n;obj['补图编号']='G06c';obj['待核']=c['待核']
                return obj
            def stone(self,fn,dx,dy,d,base,mean=.49,sig=.194,bev=.00255,nx=None,ny=3,bed=False):
                self.n+=1
                cx=max(.07, min(.95,rng.gauss(mean,sig)))
                seed=rng.random();nx=nx or max(4,ceil(dx/.031))
                wy=U(-.00055,.00055);wx=U(-.00053,.00053)
                def pt(i,j,f,y,a):
                    u=i/nx;v=j/ny
                    if i in (0,nx):u+=(1 if not i else -1)*f/dx
                    if j in (0,ny):v+=(1 if not j else -1)*f/dy
                    x,z=fn(u,v)
                    p=len(self.v);self.v.append(xyz(x,z,y));self.att.extend((cx,a,seed))
                    return p
                ls=[(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)]
                faces={}
                def wall(a,b):
                    for j in range(len(a)):self.f.append([a[j-1],a[j],b[j],b[j-1]])
                nxt=[];ap=[];bp=[];last=[]
                for i,j in ls:
                    v=(i/nx-.5);w=(j/ny-.5)
                    depth=d+wx*v+wy*w+U(-.00013,.00013)
                    chip=0 if bed else (U(.0006,.00265) if rng.random()<.032 else 0.)
                    a=U(-.00069,.00071) if not bed else 0
                    if i in (0,nx) and j in (0,ny):a+=bev*U(.36,.81)*float(not bed)
                    b=min(.21*min(dx,dy),bev*U(.75,1.25)+chip)
                    nxt.append(pt(i,j,0,base,.08))
                    if not bed:
                        ap.append(pt(i,j,a,depth-b,.94))
                        bp.append(pt(i,j,a+.325*b,depth-.292*b,1.))
                    idx=pt(i,j,a+b,depth,.0 if bed else .31)
                    last.append(idx);faces[i,j]=idx
                if bed:wall(nxt,last)
                else:wall(nxt,ap);wall(ap,bp);wall(bp,last)
                # Back face follows the curvature of the wall, not the chord.
                rear={e:i for e,i in zip(ls,nxt)}
                for i in range(1,nx):
                    for j in range(1,ny):
                        y=d+wx*(i/nx-.5)+wy*(j/ny-.5)+(.00036 if not bed else 0.)*sin(pi*i/nx)*sin(pi*j/ny)+U(-.00012,.00012)
                        faces[i,j]=pt(i,j,0,y,0.);rear[i,j]=pt(i,j,0,base,0.)
                for i in range(nx):
                    for j in range(ny):
                        ids=((i,j),(i+1,j),(i+1,j+1),(i,j+1))
                        self.f.append([faces[v] for v in ids]);self.f.append([rear[v] for v in reversed(ids)])
            def rect(self,x,X,z,Z,*args,**kw):
                self.stone(lambda u,v:(x+(X-x)*u,z+(Z-z)*v),X-x,Z-z,*args,**kw)
        body=Pieces();tiles=Pieces();ring=Pieces();dado=Pieces();plinth=Pieces()
        # A cylindrical wall with inset mortar and exposed window returns.
        def support(l,r,z,Z):
            body.rect(l-.00042,r+.00042,z-.00018,Z+.00018,.0032,-.258,nx=max(5,ceil((r-l)/.071)),ny=1,bed=True)
        for j in range(-3,4):
            x=j*pitch;ap=1.301 if j else 1.193
            support(x-.5*pitch,x-ap,.754,4.288)
            support(x+ap,x+.5*pitch,.754,4.288)
            if j:
                support(x-ap,x+ap,.754,.997)
                body.stone(lambda u,v:(x-ap*cos(pi*u),sp+1.013*sin(pi*u)+(4.288-sp-1.013*sin(pi*u))*v),2*ap,.7,.0032,-.24,nx=92,ny=1,bed=True)
            else:support(-ap,ap,3.417,4.288)
        # A continuous half bond. Trim the end bricks of short piers in pairs.
        centres=[k*pitch for k in (-3,-2,-1,1,2,3)]
        H=1.183;W=1.468
        def am(x):
            near=min(abs(x-s) for s in centres)
            return sp+sqrt(max(0.,1-(near/W)**2))*H
        def divide(l,r,inc,par):
            if r-l<.026:return []
            sel=[l];q=(math.floor(l/inc-par)+1+par)*inc
            while q<r:
                if q-l>.091 and r-q>.091:sel.append(q)
                q+=inc
            sel.append(r)
            if .424<r-l<.48:
                mid=.5*(l+r)
                return [l,mid,r] if not par else [l,mid-.116,mid+.116,r]
            if len(sel)==2 and r-l>.395:
                sel.insert(1,(l+r)*.5)
            if len(sel)==3 and r-l<.516 and abs(.5*(r+l)-sel[1])<.035:sel[1]=(l+r)*.5
            return sel
        heights=[.755+i*(sp-.755)/18 for i in range(18)]+[sp+i*(4.283-sp)/12 for i in range(13)]
        for row,(a,b) in enumerate(zip(heights,heights[1:])):
            low=a+.0045;high=b-.0045
            cuts=[]
            if row>=2:
                factor=1-(max(0.,high-.012-sp)/H)**2
                if factor>0:
                    half=(W+.004)*sqrt(factor) if row>=18 else 1.315
                    cuts.extend((x-half,x+half) for x in centres)
            if low<3.433:cuts.append((-1.211,1.211))
            cuts.sort()
            for left,right in zip([-end]+[t[1] for t in cuts],[t[0] for t in cuts]+[end]):
                sel=divide(left,right,pitch/10,(row%2)*.5)
                for p,q in zip(sel,sel[1:]):
                    l=p+.0045+U(-.00062,.00062);r=q-.0045+U(-.00061,.00061)
                    z=low+U(-.00069,.00069);Z=high+U(-.00063,.00063)
                    def uv(u,v):
                        x=l+(r-l)*u
                        bottom=z if row<18 else min(Z-.008,max(z,am(x)+.006))
                        return (x,bottom+(Z-bottom)*v)
                    tiles.stone(uv,r-l,Z-z,.00735+U(-.00142,.00142),-.013,nx=max(7,ceil((r-l)/(.012 if row>=18 else .031))),ny=4)
        for x in centres:
            for i in range(31):
                a=i*pi/31+.00335;A=(i+1)*pi/31-.00335
                def band(u,v):
                    theta=a+u*(A-a)
                    return (x-(1.312+.152*v)*cos(theta),sp+.003+(1.023+.154*v)*sin(theta))
                ring.stone(band,.125,.155,.018+U(-.00076,.00076),-.022,.41,.13,.00264,nx=6,ny=6)
        for l,r in [(-end,-1.207),(1.207,end)]:
            for n,(z,Z) in enumerate([(.089,.202),(.207,.437),(.442,.673)]):
                k=divide(l,r,pitch/4,0 if n>0 else .5)
                for a,b in zip(k,k[1:]):
                    if n:(dado.rect(a+.003,b-.003,z,Z,.034+U(-.00072,.00072),.012,.44,.088,.00265,ny=4))
                    else:plinth.rect(a+.003,b-.003,z,Z,.049,.007,.48,.104,.003,ny=3)
        for parts,title,m in [(body,'石灰砂浆与窗洞内壁',lime),(tiles,'弧墙 · 三十皮错缝黄砖',clay),(ring,'拱窗 · 六组放射券砖',clay),(dado,'陶板 · 两层红褐墙裙',foot),(plinth,'勒脚 · 水刷石',stone)]:
            parts.out(title,m)
        print('COURSES',tiles.n,ring.n,dado.n,plinth.n,flush=True)
        edge=Pieces()
        for x in centres:
            def line(u,v):
                return (x-(1.278+.035*v)*cos(u*pi),sp+(.994+.035*v)*sin(u*pi))
            edge.stone(line,3.65,.035,.030,-.067,.4,.05,.003,nx=128,ny=2)
        edge.out('弧形压边 · 窗框与拱砖接缝',next(m for m in bpy.data.materials if m.name.startswith('sash410 ')))
        control=S.objects['环境 · 天气、时间与季节']
        control['侧厅旧墙']=False
        control.id_properties_ui('侧厅旧墙').update(description='启用 4.10 旧墙进行同光照对比')
        for items,expr in ((old,'1-mode'),(list(c.objects),'mode')):
            for item in items:
                for prop in ('hide_render','hide_viewport'):
                    drv=item.driver_add(prop).driver
                    drv.type='SCRIPTED'
                    var=drv.variables.new();var.name='mode';var.type='SINGLE_PROP'
                    var.targets[0].id=control;var.targets[0].data_path='["侧厅旧墙"]'
                    drv.expression=expr
                item.update_tag()
        control.update_tag()
        S['4101']='V4.10.1 · 暖黄陶砖与浅砂浆 / 试作'
        S['版本']='V4.10.1 · 新增机位 995、997、999。B 厅砖面暂拟。'
        S.name='特雷森学院 ｜ 4.10.1 · 半圆厅砌体'
        def cam44(fr,title,eye,target,lens):
            ob=bpy.data.objects.new(title,bpy.data.cameras.new(title));S.camera.users_collection[0].objects.link(ob)
            ob.location=eye;ob.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
            ob.data.lens=lens;ob.data.clip_start=.038;ob.data.clip_end=1800.
            S.timeline_markers.new(title,frame=fr).camera=ob

        import math
        def wallcam(frame,title,a,r,h,t,z,f):
            at=lambda v,d,e:(57-d*math.cos(v/6.86),2-d*math.sin(v/6.86),e)
            return cam44(frame,title,at(a,r,h),at(t,6.86,z),f)
        wallcam(995,'35 · 券砖',2.07,10.8,2.23,2.977,3.44,47.)
        wallcam(997,'36 · 陶土与灰缝',.59,8.08,1.74,1.58,1.916,52)
        wallcam(999,'37 · 雨下窗台',5.25,8.77,1.47,3.803,.93,40)

    clay_upgrade(S)

    ctrl_text=bpy.data.texts.new('01_Clay_Control.py')
    ctrl_text.write('# 特雷森学院 4.10.1  /  Blender 4.5 LTS 的会话内面板\n# 打开工程后，在脚本工作区运行一次，不安装插件。\nimport bpy\nCTRL44=\'环境 · 天气、时间与季节\'\nCAM44=[(975,\'侧庭\'),(981,\'树桩\'),(987,\'弧厅\'),(993,\'穿廊\'),(995,\'窗拱\'),(997,\'灰缝\'),(999,\'墙脚\'),(921,"执壶"),(931,"群像"),(941,"门楣"),(951,"铜钟"),(961,"连拱"),(971,"高窗"),(901,"雨巷"),(911,"雪灯"),(881,"池面"),(891,"环瀑"),(261,\'钟塔\'),(271,\'西望\'),(281,\'东望\'),(291,\'泉畔\'),(1,\'前庭\'),(11,\'林荫道\'),(21,\'正门\'),(31,\'拱廊\'),(41,\'喷泉\'),(51,\'门廊\'),(61,\'砖墙\'),(71,\'灰缝\'),(81,\'长凳\'),(91,\'石板\'),(201,\'树皮\'),(211,\'绿篱\'),(221,\'根颈\'),(231,\'花草\'),(241,\'仰望\'),(251,\'树影\')]\nHOURS44=[(375,\'晨光\'),(540,\'上午\'),(720,\'正午\'),(1050,\'金色\'),(1155,\'暮蓝\'),(1290,\'夜色\')]\nWEATHER44=[\n    (\'晴天\',.19,0.,0.,0.,0.),(\'阴天\',.97,0.,0.,0.,0.),(\'小雨\',.83,.63,.31,0.,0.),\n    (\'阵雨\',.93,.97,.97,0.,0.),(\'雨后\',.68,1.,0.,0.,0.),(\'初晴\',.31,.85,0.,0.,0.),\n    (\'初雪\',.76,.21,0.,.49,.22),(\'大雪\',.84,.06,0.,1.,.94),(\'雪霁\',.23,.11,0.,0.,.96)]\ndef marks44(s):return {m.frame:m for m in s.timeline_markers if m.camera}\ndef clock44(s):\n    t=s.objects[\'43.1 ｜ 实际时刻与天空\']\n    return t[\'小时\'],t[\'实际云量\'],t[\'湿度\']\n\nclass TOUR49_OT_change(bpy.types.Operator):\n    bl_idname=\'tour49.change\'\n    bl_label=\'切换取景及光照\'\n    bl_options={\'UNDO\'}\n    mode:bpy.props.StringProperty()\n    value:bpy.props.IntProperty()\n    def execute(self,context):\n        s=context.scene\n        o=s.objects.get(CTRL44)\n        mm=marks44(s)\n        if not o or 300 not in mm:return {\'CANCELLED\'}\n        f=s.frame_current\n        act=self.mode;v=self.value\n        h,c,w=clock44(s)\n        touring=1001<=f<=1576\n        if act==\'format\':\n            if not bpy.data.filepath:\n                self.report({\'WARNING\'},\'请先保存工程\')\n                return {\'CANCELLED\'}\n            import datetime,os\n            dest=bpy.path.abspath(\'//renders/\'+datetime.datetime.now().strftime(\'Tour49_%Y%m%d_%H%M%S_%f\'))\n            os.makedirs(dest,exist_ok=True)\n            if s.use_preview_range:a,b=s.frame_preview_start,s.frame_preview_end\n            else:a,b=1001,1576\n            s.frame_start=a;s.frame_end=b;s.frame_step=1\n            s.render.filepath=os.path.join(dest,\'Tracen_\')\n            s.render.resolution_x=1920;s.render.resolution_y=1080\n            s.render.resolution_percentage=50 if v==0 else 100\n            s.render.use_file_extension=True;s.render.fps=24;s.render.fps_base=1.\n            s.cycles.samples=12 if v==0 else 192;s.cycles.use_denoising=True\n            if v==0:\n                s.render.image_settings.file_format=\'FFMPEG\'\n                e=s.render.ffmpeg;e.format=\'MPEG4\';e.codec=\'H264\';e.constant_rate_factor=\'HIGH\';e.ffmpeg_preset=\'GOOD\'\n            else:\n                s.render.image_settings.file_format=\'PNG\'\n                s.render.image_settings.color_mode=\'RGB\';s.render.image_settings.color_depth=\'16\'\n            self.report({\'INFO\'},\'已设置帧 %d–%d。按 Ctrl + F12 渲染。\'%(a,b))\n            return {\'FINISHED\'}\n\n        if act==\'tour\':\n            if v==0:\n                a=1001;b=1576\n            else:\n                a=1001+(v-1)*96;b=a+95\n            s.use_preview_range=True;s.frame_preview_start=a;s.frame_preview_end=b\n            s.frame_set(a);context.view_layer.update()\n            if context.screen:\n                for area in context.screen.areas:\n                    if area.type==\'VIEW_3D\':\n                        a=area.spaces.active;a.camera=s.camera;a.region_3d.view_perspective=\'CAMERA\'\n            return {\'FINISHED\'}\n        if act==\'range\':\n            if s.use_preview_range:a,b=s.frame_preview_start,s.frame_preview_end\n            elif touring:a,b=1001,1576\n            else:a=b=s.frame_current\n            s.frame_start=a;s.frame_end=b\n            self.report({\'INFO\'},\'输出帧范围 %d – %d\'%(a,b))\n            return {\'FINISHED\'}\n        if act==\'roof\':\n            for g in bpy.data.collections:\n                if g.name.startswith((\'A ｜ 常规版\',\'B ｜ 雪景版\')):\n                    off=int(g.name.startswith(\'B\'))!=v\n                    g.hide_render=off;g.hide_viewport=off\n            context.view_layer.update()\n            return {\'FINISHED\'}\n        keep=touring and act in (\'season\',\'weather\',\'clock\')\n        if not keep and (act in (\'stop\',\'clock\',\'reset\') or f<300 or f>=881 or act in (\'start\',\'motion\')):\n            if f<300:\n                o[\'云量\']=c;o[\'雨后湿度\']=w\n                o[\'雨量\']=0.;o[\'飘雪\']=0.;o[\'积雪\']=0.\n            if f<300 or f>=881:\n                if not touring:mm[300].camera=s.camera\n                else:mm[300].camera=mm[[961,41,931,921,941,951][(f-1001)//96]].camera\n            o[\'时刻\']=min(24.,max(0.,h))\n            s.use_preview_range=False\n            f=300\n        if act==\'reset\':\n            o[\'时刻\']=19.68;o[\'云量\']=.79;o[\'雨后湿度\']=.97;o[\'灯光倍率\']=1.\n            o[\'雨量\']=.6;o[\'飘雪\']=0.;o[\'积雪\']=0.;o[\'水波\']=.68\n            o[\'植被湿度\']=0.;o[\'叶季\']=0;mm[300].camera=mm[291].camera\n        elif act==\'camera\' and v in mm:mm[300].camera=mm[v].camera\n        elif act==\'season\':o[\'叶季\']=v\n        elif act==\'clock\':o[\'时刻\']=v/60.\n        elif act==\'weather\':\n            _,o[\'云量\'],o[\'雨后湿度\'],o[\'雨量\'],o[\'飘雪\'],o[\'积雪\']=WEATHER44[v]\n            o[\'植被湿度\']=0.\n            if v>=6:o[\'叶季\']=2\n        elif act==\'start\':\n            s.use_preview_range=True;s.frame_preview_start=301;s.frame_preview_end=588\n            f=301+(round(h*12)%288)\n        elif act==\'motion\':\n            o[\'时刻\']=min(24.,max(0.,h))\n            s.use_preview_range=True;s.frame_preview_start=590;s.frame_preview_end=877\n            f=590+(f-590)%288\n        elif act!=\'stop\':return {\'CANCELLED\'}\n        o.update_tag()\n        if f>=300 and not keep:s.camera=mm[300].camera\n        s.frame_set(f);context.view_layer.update()\n        if context.screen:\n            for area in context.screen.areas:\n                if area.type==\'VIEW_3D\':\n                    if act in (\'camera\',\'reset\',\'stop\',\'start\',\'motion\'):\n                        a=area.spaces.active;a.camera=s.camera\n                        a.region_3d.view_perspective=\'CAMERA\'\n                    area.tag_redraw()\n        return {\'FINISHED\'}\n\nclass TOUR49_PT_panel(bpy.types.Panel):\n    bl_idname=\'TOUR49_PT_panel\'\n    bl_label=\'特雷森学院    /    4.10.1\'\n    bl_space_type=\'VIEW_3D\'\n    bl_region_type=\'UI\'\n    bl_category=\'学院\'\n    @classmethod\n    def poll(cls,context):return context.scene.objects.get(CTRL44) is not None\n    def draw(self,context):\n        layout=self.layout;s=context.scene;o=s.objects[CTRL44];f=s.frame_current\n        h,c,w=clock44(s)\n        mins=round(h*60);mm=marks44(s)\n        def buttons(box,choices,mode,active,columns):\n            flow=box.grid_flow(row_major=True,columns=columns,even_columns=True,even_rows=True,align=True)\n            for v,t in choices:\n                op=flow.operator(\'tour49.change\',text=t,depress=v==active)\n                op.mode=mode;op.value=v\n        if 975 in mm:\n            box=layout.box();box.label(text=\'侧庭 · G06 待核\',icon=\'BOOKMARKS\')\n            buttons(box,CAM44[:4],\'camera\',next((v for v,n in CAM44[:4] if mm[v].camera==s.camera),-1),4)\n            if 995 in mm and \'侧厅旧墙\' in o:\n                buttons(box,CAM44[4:7],\'camera\',next((v for v,n in CAM44[4:7] if mm[v].camera==s.camera),-1),3)\n                box.prop(o,\'["侧厅旧墙"]\',text=\'对照 · 显示 4.10 旧墙\',toggle=True)\n            box.label(text=\'脚本工作区 → 02_补图与推定\')\n        if 1001 in mm:\n            box=layout.box()\n            box.operator(\'tour49.change\',text=\'漫游全片 · 24 秒\',icon=\'CAMERA_DATA\').mode=\'tour\'\n            buttons(box,enumerate([\'入廊\',\'前庭\',\'绕泉\',\'执壶\',\'门楣\',\'钟室\'],1),\'tour\',(f-1001)//96+1 if 1001<=f<=1576 else -1,3)\n            for k in [\'景深\',\'调色\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n            box.label(text=\'拍摄时可直接切换时刻和天气\')\n            box.label(text=\'设置输出 · 再按 Ctrl + F12\')\n            buttons(box,[(0,\'540p MP4\'),(1,\'1080p PNG\')],\'format\',-1,2)\n        if 951 in mm:\n            box=layout.box();box.label(text=\'建筑版本 · 屋顶\')\n            roof=next(g for g in bpy.data.collections if g.name.startswith(\'A ｜ 常规版\'))\n            buttons(box,[(0,\'直坡\'),(1,\'弧坡\')],\'roof\',int(roof.hide_render),2)\n        box=layout.box()\n        tag=\'自由调光\' if f==300 else (\'昼夜循环\' if 301<=f<590 else (\'气象循环\' if 590<=f<881 else \'取景预设\'))\n        if 1001<=f<=1576:tag=\'漫游 · %d / 6\'%((f-1001)//96+1)\n        box.label(text=\'%02d:%02d   ·   %s\'%(mins//60,mins%60,tag),icon=\'TIME\')\n        if f!=300:box.operator(\'tour49.change\',text=\'保留光照，转到自由调光\').mode=\'stop\'\n        if f==300 or f>=590:box.prop(o,\'["时刻"]\',text=\'太阳时\',slider=True)\n        buttons(box,HOURS44,\'clock\',mins,3)\n        box.operator(\'tour49.change\',text=\'启用 24 小时循环\',icon=\'PREVIEW_RANGE\').mode=\'start\'\n        box.operator(\'tour49.change\',text=\'固定时刻，循环天气\',icon=\'TIME\').mode=\'motion\'\n        if s.use_preview_range:box.label(text=\'按空格播放或暂停，拖动时间轴选时\')\n        box=layout.box();box.label(text=\'天气与庭灯\')\n        buttons(box,enumerate(row[0] for row in WEATHER44),\'weather\',-1,3)\n        if f>=300:\n            for k in [\'云量\',\'雨量\',\'雨后湿度\',\'飘雪\',\'积雪\',\'水波\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n        else:box.label(text=\'云量 %.0f%%    湿度 %.0f%%\'%(c*100,w*100))\n        if o[\'雨量\']>o[\'雨后湿度\'] and f>=300:box.label(text=\'雨量提高地面湿度至 %.0f%%\'%(100*w))\n        box.prop(o,\'["灯光倍率"]\',text=\'夜灯倍率\',slider=True)\n        box=layout.box();box.label(text=\'植被\')\n        buttons(box,enumerate([\'夏叶\',\'秋色\',\'冬枝\',\'春花\']),\'season\',o[\'叶季\'],4)\n        box.prop(o,\'["植被湿度"]\',text=\'附加湿度\',slider=True)\n        box=layout.box();box.label(text=\'取景\')\n        pos=next((v for v,name in CAM44 if v in mm and mm[v].camera==s.camera),-1)\n        buttons(box,[(a,b) for a,b in CAM44[7:] if a in mm],\'camera\',pos,4)\n        layout.operator(\'tour49.change\',text=\'恢复泉畔夜雨\',icon=\'LOOP_BACK\').mode=\'reset\'\n        layout.label(text=\'F12 渲染当前画面\')\ndef register():\n    for cl in [TOUR49_OT_change,TOUR49_PT_panel]:\n        prev=getattr(bpy.types,cl.__name__,None)\n        if prev is not None:bpy.utils.unregister_class(prev)\n        bpy.utils.register_class(cl)\ndef unregister():\n    for cl in [TOUR49_PT_panel,TOUR49_OT_change]:\n        if getattr(bpy.types,cl.__name__,None):bpy.utils.unregister_class(cl)\nif __name__==\'__main__\':register()\n')
    claynotes=bpy.data.texts.new('03_侧厅砖墙与参考')
    claynotes.write('G06c\u3000半圆侧厅的砖墙与窗拱\u3000 /\u3000 V4.10.1\u3000 ·\u3000机位 35–37\n图源\u3000手游 TD516B9214B95 可见暖黄弧墙、放射扇窗和红褐墙脚。现有图无法确认真实材质及工法。\n暂定\u3000采用哑光黄陶砖，30 皮错缝，六个扇窗上部各有 31 块楔形砖。浅色砂浆、弧形金属压边、两排陶板、石质墙脚与吸水后的颜色均为美术推定。全程使用相对单位。\n请补\u3000遇到清晰的窗拱斜侧近景时，保留窗框、整段墙面和墙脚同框。最好有阴天或多云的原色，便于核对砖缝宽度、铺法与分色。找不到也可以继续制作。\n\n特雷森学院\u3000/\u3000V4.10.1\u3000\u3000半圆厅砖墙\nBlender 4.5 LTS\u3000·\u3000Cycles\n\n已有 4.10 工程\n打开 4.10 原工程副本。在脚本工作区的文本菜单打开 Update-410.py，鼠标停在编辑器，按 Alt + P。此脚本给 B 厅添加新墙和三个机位，保留旧墙，并在本次会话启用面板。它不会自动保存文件。请用「另存为」存为新版本。适用于 B 厅没有移位或改名、995 / 997 / 999 帧未另作他用的原版 4.10。\n\n没有 4.10 工程\n只运行 Build-4101.py 即可。打开脚本后按 Alt + P，选可写文件夹，等待独立后台进程在新子目录生成 Tracen-Campus-411.blend。无需联网、无需旧版工程。\n\n看同一面墙\n打开新生成的 .blend，按 F12 看入口全景。时间轴直接输入 987 对照入口，995 看拱顶，997 看砖面，999 看勒脚。原有侧庭总览是 975 帧。相机没有修改旧工程的时间线。\n在文本下拉菜单选 01_Clay_Control.py，按 Alt + P，回到三维视图按 N → 学院。选择窗拱、灰缝、墙脚，点「对照 · 显示 4.10 旧墙」切换。新墙是默认值。面板按会话运行，重新打开工程时可再次运行。也可以直接切换「环境 · 天气、时间与季节」下的「侧厅旧墙」自定义属性。\n工程仍可用时间轴 1001 至 1576 帧查看原有的六段漫游。原交互记事本的进度不会随着升级改变。新增的 G06c 记录在工程的 03_侧厅砖墙与参考 中。\n本次仅对照精修区 B 厅的弧墙。A 厅、穿廊、主楼和室内本次未改。灯光、摄影机 31 至 34、后期调色均沿用旧版。')
    bpy.context.view_layer.update()
    card=next(m.camera for m in S.timeline_markers if m.frame==987)
    next(m for m in S.timeline_markers if m.frame==300).camera=card
    ctrl['时刻']=15.95;ctrl['云量']=.164;ctrl['雨后湿度']=.126;ctrl.update_tag()
    S.frame_set(300);S.camera=card;hero=card
    guide=bpy.data.texts.new('00_GUIDE')
    guide.write('特雷森学院\u3000/\u3000V4.10.1\u3000\u3000半圆厅砖墙\nBlender 4.5 LTS\u3000·\u3000Cycles\n\n已有 4.10 工程\n打开 4.10 原工程副本。在脚本工作区的文本菜单打开 Update-410.py，鼠标停在编辑器，按 Alt + P。此脚本给 B 厅添加新墙和三个机位，保留旧墙，并在本次会话启用面板。它不会自动保存文件。请用「另存为」存为新版本。适用于 B 厅没有移位或改名、995 / 997 / 999 帧未另作他用的原版 4.10。\n\n没有 4.10 工程\n只运行 Build-4101.py 即可。打开脚本后按 Alt + P，选可写文件夹，等待独立后台进程在新子目录生成 Tracen-Campus-411.blend。无需联网、无需旧版工程。\n\n看同一面墙\n打开新生成的 .blend，按 F12 看入口全景。时间轴直接输入 987 对照入口，995 看拱顶，997 看砖面，999 看勒脚。原有侧庭总览是 975 帧。相机没有修改旧工程的时间线。\n在文本下拉菜单选 01_Clay_Control.py，按 Alt + P，回到三维视图按 N → 学院。选择窗拱、灰缝、墙脚，点「对照 · 显示 4.10 旧墙」切换。新墙是默认值。面板按会话运行，重新打开工程时可再次运行。也可以直接切换「环境 · 天气、时间与季节」下的「侧厅旧墙」自定义属性。\n工程仍可用时间轴 1001 至 1576 帧查看原有的六段漫游。原交互记事本的进度不会随着升级改变。新增的 G06c 记录在工程的 03_侧厅砖墙与参考 中。\n本次仅对照精修区 B 厅的弧墙。A 厅、穿廊、主楼和室内本次未改。灯光、摄影机 31 至 34、后期调色均沿用旧版。')
    sheet=bpy.data.texts.new('02_补图与推定')
    sheet.write('G06c\u3000半圆侧厅的砖墙与窗拱\u3000 /\u3000 V4.10.1\u3000 ·\u3000机位 35–37\n图源\u3000手游 TD516B9214B95 可见暖黄弧墙、放射扇窗和红褐墙脚。现有图无法确认真实材质及工法。\n暂定\u3000采用哑光黄陶砖，30 皮错缝，六个扇窗上部各有 31 块楔形砖。浅色砂浆、弧形金属压边、两排陶板、石质墙脚与吸水后的颜色均为美术推定。全程使用相对单位。\n请补\u3000遇到清晰的窗拱斜侧近景时，保留窗框、整段墙面和墙脚同框。最好有阴天或多云的原色，便于核对砖缝宽度、铺法与分色。找不到也可以继续制作。\n\n特雷森学院   /   补图记事本   V4.10\n收到原图后先登记出处，再核对模型。勾选仅代表已收图。侧庭和主楼数字为 Blender 机位编号，校门数字为时间轴帧号。\n\n\n──── 优先 ────\n\n[ ] G06a\u3000半圆厅归属    /    31 号机位\n    请补\u3000从主楼或拱廊高处拍半圆厅、树桩和主楼同框，能看见门牌最好。\n    已见\u3000半圆外墙、放射扇窗、白色雨篷和近处树桩可见。\n    暂定\u3000把精修区放在图示东侧 B 厅。用途、A/B 对应、门位置和左右关系待核，食堂只是候选。\n    图源\u3000手游 TD516B9214B95 ／ 动画 T52E8906C30E6\n    新图及出处\u3000__________________\n\n[ ] G06b\u3000空心树桩    /    32 号机位\n    请补\u3000从树桩背面斜俯拍，带到内壁、根脚和同一扇弧窗。\n    已见\u3000手游平视图可见根张，动画俯视图能看见空腔。\n    暂定\u3000空腔深度、年轮、裂纹、树种和背面根形为美术推定。两版先按同一处对照。\n    图源\u3000手游 TD516B9214B95 ／ 动画 TA1B8708282C8、T602229CB01BB、TAB475FB5D0E3\n    新图及出处\u3000__________________\n\n[ ] G01\u3000三女神喷泉    /    25 号机位\n    请补\u3000找一张雕像的侧后方，手指、水罐和背面裙摆尽量不被水流挡住。\n    已见\u3000前庭正面与冬季远景已有，能确认群像、三股水和双层池。\n    暂定\u3000背面姿势、握罐手势、铸纹与石种为推定。喷泉用参数曲面和形态键模拟。\n    图源\u3000美术展 TF852211982ED ／ 手游 T1CFDBDA87FBC ／ 动画 T18D95F38328F\n    新图及出处\u3000__________________\n\n[ ] G47\u3000主楼门楣与廊顶    /    27 号机位\n    请补\u3000拍门楣徽章正面、门扇拉手近照，再从廊下仰拍拱脚与天花。\n    已见\u3000三联拱、格窗和回廊轮廓已有。\n    暂定\u3000徽章细图、五金、券石分块和顶部背面为推定。索引 T92D3BEA9EFFE 的入口归属未确认。\n    图源\u3000美术展 TF852211982ED ／ 动画 T2C20AED317FF、T5A947395DBB6\n    新图及出处\u3000__________________\n\n[ ] G08\u3000塔顶与钟室    /    28 号机位\n    请补\u3000找钟室侧面或室内仰拍，能看见挂架、钟舌和屋徽，标注版本。\n    已见\u3000常规直坡和雪景弧坡都有参考，两个版本独立保留。\n    暂定\u3000悬挂结构、铜钟造型与铸纹暂拟。塔顶差异不自动绑定天气。\n    图源\u3000动画 T563EC52BA32D、T7A9E223B0126、T7B240432F255\n    新图及出处\u3000__________________\n\n──── 顺手 ────\n\n[ ] G06c\u3000双扇门与雨篷    /    33 号机位\n    请补\u3000一张正面包含整圈窗列，一张檐下仰看门把与雨篷背面。\n    已见\u3000有双扇玻璃门、弧顶雨篷和扇形窗格。\n    暂定\u3000暂做六跨窗和一组门，十四片布篷、骨架、锁具、合页、排水口和玻璃颜色均可替换。\n    图源\u3000手游 TD516B9214B95\n    新图及出处\u3000__________________\n\n[ ] G06d\u3000侧庭穿廊    /    34 号机位\n    请补\u3000从拱洞另一侧朝树桩回拍，画面两端尽量带上相邻窗格。\n    已见\u3000背景可辨两处深拱和拱窗，无法看清远侧出口。\n    暂定\u3000暂排八跨，第三、第六跨贯通。券厚、柱脚、廊深、背面铺装及檐口节点均为推定。\n    图源\u3000手游 TD516B9214B95 ／ 动画 T52E8906C30E6\n    新图及出处\u3000__________________\n\n[ ] G06e\u3000庭灯与夜景    /    31 号机位\n    请补\u3000找一张相同视角的傍晚、雨后或夜间侧庭。\n    已见\u3000手游图可辨庭灯和浅色步道，动画夜景仅作比对。\n    暂定\u3000灯位、亮度、夜间窗光、弧形分缝与局部排水按美术需要布置。降水只近似避让屋面与雨篷。\n    图源\u3000手游 TD516B9214B95 ／ 动画 T6FA9FBC79EBF、TAAC0C63606BF\n    新图及出处\u3000__________________\n\n[ ] G04\u3000学校入口   /   F21\n    请补\u3000正对门柱拍清完整竖牌，再从门内回望街对面，尽量带上门轮。\n    已见\u3000红砖折墙、柱帽、灯和滑轨有近景。\n    暂定\u3000铭牌正文、两侧数量、各入口归属及滑轮节点待核。主轴场景暂作校门。\n    图源\u3000手游 T9E64684733D3 ／ 动画 TBB1CA54252EB、T33DC07E3ADC0\n    新图及出处\u3000__________________\n\n[ ] G02\u3000主楼和后翼\n    请补\u3000从训练场向主楼后方拍，保留翼楼尽头和屋顶相接处。\n    已见\u3000正面、两翼和前上方鸟瞰已收。\n    暂定\u3000后翼长度、连通方式和楼层关系未锁定。主轴切片没有完整后区。\n    图源\u3000动画 T52E8906C30E6、T5C61C34DB2D3\n    新图及出处\u3000__________________\n\n[ ] G03\u3000宿舍名称\n    请补\u3000让宿舍门牌和屋顶颜色同框，或给同一段连续镜头。\n    已见\u3000红蓝屋顶和夜间回望钟塔的方向可查。\n    暂定\u3000宿舍楼名、栋间连通与院门方向待核，不按颜色定名。\n    图源\u3000动画 T5515E9860D3D、T944868291958、T1478E780A68A\n    新图及出处\u3000__________________\n\n[ ] G05\u3000跑道、看台与南路\n    请补\u3000从看台背侧拍通道出口与白路，另找弯道和主楼同框的远景。\n    已见\u3000跑道、阶梯、顶棚、练习圈有多方向图。\n    暂定\u3000全校版的约 8° 偏转是地图估计，绝对朝向、南路衔接和看台背面暂拟。\n    图源\u3000动画 T5C61C34DB2D3、T592815A98B2C ／ 手游 TDE83E0439DB9\n    新图及出处\u3000__________________\n\n[ ] G06f\u3000野外舞台\n    请补\u3000补舞台侧后方，保留屋面、后墙、观众席与相邻楼。\n    已见\u3000舞台正面、白天、黄昏和夜间已有。\n    暂定\u3000开口朝向、罩棚进深和后台结构暂拟，不能仅凭正面定方位。\n    图源\u3000手游 T0B8D97C6D853、TC397F699FC7C、TF1A719468B81\n    新图及出处\u3000__________________\n\n[ ] G06g\u3000配楼、路网与设施\n    请补\u3000找带图例的校区平面图或带馆名和相邻楼的连续镜头。\n    已见\u3000有局部鸟瞰、训练区和二创校园图。\n    暂定\u3000保健中心、综合教育栋、拱顶馆、大学部、医院、停车场和站点等全校版位置或功能按二创图暂排。\n    图源\u3000动画 T52E8906C30E6 ／ 二创 TC4AA71BCFA95\n    新图及出处\u3000__________________\n\n[ ] G07\u3000楼梯和房间归属\n    请补\u3000从平台回拍走廊，能同时读到楼层牌、教室牌和门的位置最好。\n    已见\u3000楼梯、拱窗走廊和部分教室内景已有。\n    暂定\u3000全校版把梯间暂放东翼，室内层高、开间与房间归属仍待核。\n    图源\u3000手游 T4CC79BD214EB、TF5C79FCEF7D0 ／ 动画 TA39B9BD94479\n    新图及出处\u3000__________________\n\n[ ] G09\u3000尺度与范围\n    请补\u3000若见明确尺寸，保留出处页、校内场地名称和测量起终点，交由你决定是否采用。\n    已见\u3000主轴用相对单位，主楼横向主体跨度为 100。\n    暂定\u3000地图方位、边界和绝对米数待核。《STARTING GATE!》第 1 话约 80 万平方米仅记漫画，不用于动画或手游。\n    图源\u3000漫画 https://cycomi.com/viewer/chapter/2251\n    新图及出处\u3000__________________\n\n──── 恢复登录后 ────\n\n[ ] G07h\u3000手游大厅 · V4.8\n    请补\u3000恢复登录后再补入口正视、左右两侧及回望大门。能带到顶棚和地砖接缝最好。\n    已见\u3000本轮没有可用于确定完整大厅结构的图。\n    暂定\u3000大厅继续暂停。走廊和楼梯素材不作为大厅几何依据。\n    图源\u3000手游待补\n    新图及出处\u3000__________________\n\n留图时请保留画幅和原始文件名，动画附季、集与时间，手游附场景名。清晰化或去字图可用，重绘区请另标。普通版与雪景版继续分开，手游、动画、漫画各自记录。')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':area.spaces.active.text=ctrl_text
            if area.type=='VIEW_3D':
                space=area.spaces.active;space.clip_end=2000;space.clip_start=.07;space.overlay.show_overlays=False
                space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.shading.light='STUDIO'
                space.shading.show_cavity=True;space.shading.cavity_type='WORLD';space.shading.curvature_ridge_factor=1.15
                reg=space.region_3d;reg.view_distance=8;reg.view_location=(50.26,2.15,2.18);reg.view_rotation=hero.rotation_euler.to_quaternion()
                if screen.name.startswith('Layout'):reg.view_perspective='CAMERA';reg.view_camera_zoom=9
    bundle=Path(os.environ.get('TRACEN_PACKAGE',str(Path(__file__).resolve().parent)))
    patch_path=bundle/'Upgrade-4103.py'
    exec(compile(patch_path.read_text(encoding='utf-8'),str(patch_path),'exec'),{'__name__':'__main__','__file__':str(patch_path)})
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':area.spaces.active.text=bpy.data.texts['01_Garden_Control.py']
    exec(compile('rng=random.Random(16701)\ndef tree(x,y,h=1.,kind=0):\n    if abs(x)<46 and -76<y<-42:return\n    before=len(stems42.objects)\n    campus_plant(x,y,h,(\'court\',\'far\',\'far\',\'hedge\')[kind])\n    if kind==2:\n        for obj in [stems42.objects[-1],stems42.objects[-2],crowns.objects[-1]]:\n            obj.scale.x*=.54;obj.scale.y*=.54;obj.scale.z*=1.16\nS[\'比例\']=\'相对校区单位。主楼跨度 100，沿用 03 的全区平面。方向和实际尺寸待核，未使用漫画面积。\'\nfor vx,vy,k in [(85.1,47.63,.767),(96.39,36.62,.842),(88.17,43.11,.678),(101.21,33.8,.808)]:tree(vx,vy,k)\nfor s in (-1,1):\n    for i in range(5):tree(s*83,-22+i*4.25,.7,2) if s==1 else None\n    for x in range(57,88,6):\n        tree(s*x,-79.2,1.03,3);tree(s*x,-77.5,rng.uniform(.77,1.08),1)\n    for i in range(11):tree(s*52,48.5+i*4.41,.75,2)\ndef oval(r,L,cx,cy,n=64):\n    return [(cx+s*L+r*cos(.5*pi*s*-1+i*pi/n+(0 if s==1 else 0)),cy+r*sin(-.5*pi*s+i*pi/n)) for s in [1,-1] for i in range(n+1)]\ndef ovalroad(m,r,R,L,x,y,z,k,n=64):\n    a=m.verts([(u,v,z) for u,v in oval(r,L,x,y,n)])\n    b=m.verts([(u,v,z) for u,v in oval(R,L,x,y,n)])\n    m.bridge(b,a,k)\n# Single rigid coordinate frame for the athletics precinct. +X east, +Y north, local centre (0,0).\nTRACK=-8*pi/180\nTX,TY=-20.,273.\ndef frameXY(x,y):return TX+x*cos(TRACK)-y*sin(TRACK),TY+x*sin(TRACK)+y*cos(TRACK)\ndef emitTrack(m,name,c,x=0,y=0,z=0):\n    o=m.put(name,c,*frameXY(x,y),z,TRACK)\n    o[\'方向\']=\'图上东端向南，顺时针 8° 暂定\';o[\'局部中心\']=(TX,TY);return o\nmat(\'cool\',\'浅蓝看台板\',\'86b9e5\',.41,.14)\nmat(\'stripe\',\'钴蓝防滑条\',\'3875be\',.41,.15)\nmat(\'stripe2\',\'场地草带\',\'73b74f\',.76)\nmat(\'asphalt\',\'深色隔水层\',\'4e5860\')\nmat(\'inter\',\'露骨料混凝土\',\'bebdb4\',.82,pattern=(\'noise\',\'deddd3\',7.45))\nmat(\'lane\',\'人行道 · 象牙色\',\'f0eeda\',.72,pattern=(\'pave\',\'e7e2d6\',\'c5c6b6\',1.65,.94,.011))\nmat(\'forest\',\'墨绿钢架\',\'285d59\',.44,.42)\nmat(\'medic\',\'急救红\',\'ea4443\',.38)\ndef sportsfield():\n    y=0;L=130\n    s=coll(\'07.1 ｜ 复合环线 · 东偏南 8°\',sports)\n    for i,(r,R,k,title) in enumerate([(33,40,\'turf\',\'内草\'),(40,49,\'sandy\',\'浅砂\'),(49,59,\'dirt\',\'内泥\'),(59,61,\'turf\',\'缓冲\'),(61,73,\'mead\',\'草地\'),(73,81,\'field\',\'草肩\'),(81,88,\'dirt\',\'外泥\'),(88,95,\'field\',\'绿带\'),(95,98,\'lane\',\'外圈白边\')]):\n        m=Mesh();ovalroad(m,r,R,L,0,0,.031,k,144)\n        if k in [\'sandy\',\'dirt\',\'mead\']:\n            for rad in [r+.07,R-.23]:ovalroad(m,rad,rad+.13,L,0,0,.041,\'pil\',144)\n        emitTrack(m,\'环带 %02d · \'%(i+1)+title,s)\n    inn=coll(\'07.11 ｜ 内场 · 西二 中三 东一\',s)\n    # T1BF9124BECFE. The eastern concentric pair occupies a single practice zone.\n    for j,(rad,half,x,dy,K) in enumerate([(10.2,33,-82,12,\'dirt\'),(10.1,13,-100,-12,\'dirt\'),(9.53,11,-47,-12,\'sandy\'),(11.25,14,-6,12,\'sandy\'),(9.42,10,5,-12,\'con\'),(24.3,25,82,0,\'dirt\')]):\n        m=Mesh();ovalroad(m,rad-(4.49 if rad<13 else 5.4),rad,half,0,0,.037,K,60)\n        if j==5:ovalroad(m,13.68,18.9,half,0,0,.038,\'sandy\',60)\n        o=emitTrack(m,\'内圈 %02d · \'%(j+1)+(\'西\' if j<2 else \'中\' if j<5 else \'东 · 双层\'),inn,x,dy)\n        o[\'局部位置\']=(float(x),float(dy))\n    for j,rad in enumerate([33,49,60,73,81]):\n        m=Mesh();color=\'teal\' if j==1 else \'wh\'\n        for z,r in [(1.13,.08),(.891,.027)]:\n            m.tube([(x1,y1,z) for x1,y1 in oval(rad,L,0,y,144)],r,color,7,True)\n        n=round(pi*rad/3.25)\n        for xx,yy in oval(rad,L,0,y,n):m.cyl(xx,yy,.04,.067,1.095,color,6)\n        for side in [-1,1]:\n            for i in range(-39,40):m.cyl(i*3.25,y+side*rad,.038,.067,1.09,color,6)\n        emitTrack(m,\'安全栏杆 · %02d\'%(j+1),s)\n    c=coll(\'07.2 ｜ ② 观众席 · 18 级\',sports,ref=\'T592815A98B2C · T299060E70A17 · T17F852582CB6\')\n    steps=coll(\'07.21 ｜ 露天看台 · 分层蓝条\',c)\n    t=coll(\'07.22 ｜ 阶梯通道与地道口\',c)\n    cover=coll(\'07.23 ｜ 有盖席 · 悬挑雨篷\',c)\n    # seat front faces north; two vomitories at -50,50. 18 equal terraces, 36 stair treads\n    yf=-98.8;run=.79;rise=.321;yb=yf-18*run\n    for lev in range(18):\n        m=Mesh();h=(lev+1)*rise;yy=yf-run*(lev+.5)\n        for j in range(6):\n            x=(j-2.5)*25\n            m.box(x,yy,0,21.85,run,h,\'inter\')\n            m.box(x,yy+.16,h,21.72,.411,.079,\'cool\')\n            m.box(x,yy+.369,h-.071,21.72,.061,.133,\'stripe\')\n            m.box(x,yy+.39,h+.021,21.72,.045,.027,\'pil\')\n            for i in range(1,9):m.box(x+(i-4.5)*2.68,yy+.168,h+.078,.021,.399,.004,\'sill\')\n        o=emitTrack(m,\'蓝边座阶 · %02d\'%(lev+1),steps);o[\'级次\']=lev+1\n    for x in [-75,-50,-25,0,25,50,75]:\n        m=Mesh()\n        if abs(x)==50:\n            for sign in [-1,1]:\n                for j in range(18):m.box(x+sign*1.52,yf-(j+.5)*run,0,.132,run,(j+1)*rise+.702,\'sill\')\n                m.rod((x+sign*1.52,yf,1.19),(x+sign*1.52,yb,6.999),.062,\'wh\')\n                m.box(x+sign*1.55,yf-7,0,.175,.859,3.72,\'pil\')\n            m.box(x,yf-7.,.022,2.93,.367,3.35,\'dark\');m.box(x,yf-7.,3.35,3.32,1.66,.288,\'pil\')\n            m.box(x,yf-10.9,0,2.9,6.7,3.5,\'ash\')\n            m.box(x,yf-10.9,3.5,2.9,6.7,.12,\'con\')\n            m.box(x,yf-3.5,0,2.94,7,.071,\'con\')\n            name=\'通道口\'\n        else:\n            for i in range(36):\n                z=(i+1)*rise/2;yy=yf-(i+.5)*run/2\n                m.box(x,yy,0,3.136,run/2,z,\'sill\');m.box(x,yy+.155,z,3.06,.045,.014,\'pil\')\n            for side in [-1,1]:\n                u=x+side*1.439\n                m.rod((u,yf,1.024),(u,yb,6.81),.048,\'metal\')\n                for i in range(10):m.cyl(u,yf-.138-i*1.548,i*.628+.098,.029,.988,\'metal\',8)\n            name=\'双跑斜梯\'\n        emitTrack(m,name+\' %d\'%x,t)\n    m=Mesh();m.box(0,yb-.675,.01,157,1.39,5.824,\'ash\')\n    for i in range(14):\n        m.box((i-6.5)*11.18,yb-.686,5.821,11.173,1.46,.073,\'con\')\n    emitTrack(m,\'② 观众席 · 上部横廊\',c)\n    m=Mesh();m.box(-22,-118.4,0,44,8.56,5.96,\'br2\');m.box(-22,-118.1,5.96,44.4,8.56,.211,\'wh\')\n    m.box(-22,-122.1,6.17,44,.433,5.61,\'asphalt\')\n    for j in range(6):\n        z=6.205+.34*j;Y=-114.68-1.171*j\n        for col0 in range(3):\n            xx=-22+(col0-1)*14.36;m.box(xx,Y,6.145,14.35,1.171,z-6.14,\'inter\')\n            for i in range(16):\n                X=xx+(i-7.5)*.833\n                m.box(X,Y,z+.24,.68,.49,.11,\'stripe\');m.box(X,Y-.26,z+.25,.68,.091,.564,\'cool\')\n                for d in [-.219,.219]:m.box(X+d,Y,z,.031,.35,.26,\'metal\')\n        for x in [-43,-29,-15,-1]:m.box(x,Y,z-.19,1.23,1.19,.259,\'sill\')\n    for s1 in [-1,1]:\n        m.box(-22+s1*21.81,-118.26,6.19,.377,7.76,5.56,\'br2\')\n    emitTrack(m,\'有盖席 · 288 席与砖翼墙\',cover)\n    m=Mesh()\n    for x in [-43,-36,-29,-22,-15,-8,-1]:\n        m.box(x,-121.37,7.024,.366,.427,5.061,\'metal\')\n        m.rod((x,-121.35,9.74),(x,-115,11.871),.137,\'metal\')\n        m.rod((x,-122.78,11.71),(x,-109.67,12.29),.152,\'wh\')\n    for i in range(15):m.box(-22,-122.92+i*.939,11.811+.041*i,46.28,.145,.179,\'sill\')\n    for j in range(38):\n        x=-44.2+j*1.2\n        m.loft([[(x-.6,Y,z),(x+.6,Y,z),(x+.6,Y,z+.153),(x-.6,Y,z+.153)] for Y,z in [(-123.33,11.942),(-109.02,12.57)]],\'teal\')\n        m.rod((x-.59,-123.33,12.118),(x-.59,-109.02,12.738),.033,\'pil\')\n    m.box(-22,-109.06,12.34,46.24,.25,.416,\'wh\')\n    emitTrack(m,\'悬挑顶棚 · 七榀斜撑与立缝板\',cover)\n    m=Mesh()\n    for i in range(62):m.cyl(-43.35+i*.7,-113.92,5.94,.035,1.238,\'metal\',8)\n    for h in [6.39,7.139]:m.box(-22,-113.92,h,43.44,.082,.098,\'pil\')\n    emitTrack(m,\'观众席 · 通长防护栏\',cover)\n    m=Mesh();m.box(0,0,.003,428,6.42,.057,\'lane\')\n    for s1 in [-1,1]:m.box(0,s1*3.197,.054,428,.152,.067,\'wh\')\n    emitTrack(m,\'白色长路 · 西门支路至东北斜路\',sports,0,-128.6)\n    for i in range(-9,10):\n        for d in [-1,1]:\n            if abs(i)<4 and d==1:continue\n            xx,yy=frameXY(i*21,-128.6+d*3.72);link(lamp,\'场南线 · 步道灯\',sports,xx,yy,0,TRACK)\nsportsfield()\n\ndef poolhouse():\n    pc=coll(\'09.1 ｜ ⑦ 室内泳池 · 拱顶绯色长馆 G06\',ext,ref=\'T592815A98B2C · T5C61C34DB2D3\')\n    x=-33;y=114.4;z=15;w=56;d=26.98\n    m=Mesh();shell(m,0,0,.002,w,d,z,\'br2\')\n    for h in [.2,7.57,14.9]:belt(m,0,0,h,w+.56,d+.41,.279,\'pil\')\n    belt(m,0,0,6.45,w+1.12,d+1.75,.34,\'teal\',1.038)\n    for side in [-1,1]:\n        for j in range(9):\n            xx=j*w/8-w/2;m.box(xx,13.49*side,0,.46,.622,z,\'pil\')\n            for v in range(5):\n                if j==8:break\n                m.cyl(xx+v*1.4,side*14.26,6.74,.041,1.04,\'wh\',6)\n        m.box(0,11.26*side,7.75,w,.083,.111,\'pil\')\n    for i in range(25):\n        xx=-28+i*56/24;m.rod((xx,-13.47,15.14),(xx,-5.98,15.14),.07,\'sill\')\n    m.put(\'绯色长馆 · 双层看台外廊\',pc,x,y)\n    m=Mesh()\n    for j in range(8):\n        xx=-24.5+j*7\n        for h in [2.586,8.82]:\n            window(m,xx,0,h,5.237,3.35,.924,k=\'glass\',cols=5,rows=2)\n            m.arch(xx,-.162,h+2.53,2.76,1.28,.24,.28,\'pil\',24)\n    mw=m.mesh(\'连拱窗\')\n    for i in (0,1):link(mw,\'连拱窗\',pc,x,y+(-1 if i==0 else 1)*13.49,0,i*pi)\n    m=Mesh()\n    for i in range(3):\n        window(m,7*(i-1),0,1.2,5.14,5.04,1.,k=\'gl2\',cols=5)\n        window(m,7*(i-1),0,8.32,5.14,4.54,1.,k=\'gl2\',cols=5)\n    mg=m.mesh(\'端面拱窗\')\n    for s in [-1,1]:link(mg,\'端面拱窗\',pc,x+28*s,y,0,s*pi*.5)\n    m=Mesh()\n    for j in range(27):\n        xx=x-27+j*54/26\n        curve=[(xx,y+5.2*cos(i*pi/20),15.13+2.85*sin(i*pi/20)) for i in range(21)]\n        m.tube(curve,.102,\'pil\',7)\n        if j:\n            a=m.verts(prev);b=m.verts(curve);m.bridge(b,a,\'at\',True,False)\n        prev=curve\n    for i in range(9):\n        yy=y+5.21*cos(i*pi/8);hh=15.13+2.87*sin(i*pi/8)\n        m.rod((x-27,yy,hh),(x+27,yy,hh),.056,\'wh\')\n    m.put(\'纵向采光顶 · 钢拱肋\',pc)\n    m=Mesh();m.box(26,113,.011,37,20,.071,\'cork\')\n    for k in [-1,1]:\n        m.box(26,113+10*k,.087,37.07,.082,.017,\'wh\');m.box(26+k*18.5,113,.087,.079,20,.017,\'wh\')\n    m.put(\'⑦ 训练场 · 后场红色场地\',pc)\npoolhouse()\ndef dorms():\n    for side in [-1,1]:\n        k=\'tile\' if side==1 else \'rose\'\n        c=coll((\'蓝顶排\' if side==1 else \'红顶排\')+\' · 寮名待核 G03\',res)\n        m=Mesh();shell(m,0,6.41,0,22,12.82,15.97,\'dorm\');m.box(0,-1.03,0,5.23,2.14,16.52,\'dorm\')\n        for i in [0,4,8,12,15.87]:\n            m.box(0,6.41,i,22.48,13.27,.271,\'line\');m.box(0,6.41,i+.27,22.21,13.08,.169,\'cream\')\n            m.box(0,-1.03,i,5.48,2.53,.296,\'line\')\n        for i in range(4):\n            for sign in [-1,1]:\n                for j in [4.69,8.72]:\n                    x=j*sign\n                    window(m,x,0,i*4+.82,1.55,2.345,k=\'gl2\',rows=2)\n                    m.box(x,-.491,i*4+.64,2.34,.977,.17,\'line\')\n                    m.box(x,-.955,i*4+1.639,2.32,.085,.078,\'metal\')\n                    for jj in range(-5,6):\n                        m.cyl(x+jj*.211,-.955,i*4+.806,.022,.856,\'metal\',5)\n                    for jj in [-1,1]:m.box(x+jj*1.12,-.47,i*4+1.64,.08,.95,.073,\'metal\')\n                    \n            for j in [-1,0,1]:\n                window(m,j*1.35,-2.128,4*i+.57,1.092,3.21,rect=i!=3,k=\'gl2\' if i>0 else \'dark\',cols=1,rows=2)\n            for s in [-1,1]:\n                m.box(s*2.31,-2.125,i*4+.29,.34,.32,3.77,\'line\')\n        m.rectroof(0,6.41,16.263,22.51,13.31,.977,.641,.68,k)\n        m.box(0,6.41,17.24,21.27,12.04,.054,k)\n        m.opening(0,4.94,15.999,16.21,2.667,2.262,14.65,k,32)\n        m.opening(0,-2.4,16.167,16.208,2.52,2.11,.136,\'pil\',24)\n        m.arch(0,-2.496,16.175,2.469,2.102,.239,.288,\'line\',30)\n        m.rod((0,-2.475,17.14),(0,-2.581,17.14),.594,\'line\',28)\n        m.rod((0,-2.572,17.14),(0,-2.607,17.14),.467,\'sill\',28)\n        for x in [-2.31,2.31]:\n            m.box(x,-3.893,0,.246,.246,3.26,\'line\')\n            m.box(x,-3.893,0,.418,.418,.58,\'sill\')\n        m.box(0,-3.118,3.26,5.162,2.69,.238,\'line\');m.box(0,-3.13,3.49,5.35,2.752,.14,\'pil\')\n        m.box(0,-3,.01,5.26,2.26,.354,\'sill\')\n        for i in range(3):m.box(0,-4.95+i*.342,.013,4.54,.348,.11*(i+1),\'sill\')\n        obj=m.mesh(\'宿舍单元 · \'+k)\n        sidewall=Mesh()\n        for i in range(4):\n            for j in range(4):window(sidewall,(j-1.5)*2.612,0,.972+4*i,1.163,2.169,rect=True,k=\'gl2\',rows=2)\n        wall=sidewall.mesh(\'宿舍端墙\')\n        rear=Mesh()\n        for i in range(4):\n            for j in range(-2,3):window(rear,j*4,0,i*4+.82,1.55,2.31,rows=2)\n        rear=rear.mesh(\'背面窗列\')\n        for j in range(4):\n            yy=-114-j*29.5;xx=side*24\n            link(rear,\'外侧窗列\',c,side*57,yy,0,side*pi/2,(1,1,.91))\n            link(rear,\'内侧窗列\',c,side*36.83,yy,0,side*pi/2)\n            link(obj,\'宿舍排 · %02d G03\'%(j+1),c,xx,yy,0,-side*pi/2)\n            for t in [-1,1]:\n                link(wall,\'端部窗列\',c,xx+6.41*side,yy+11.021*t,0,pi if t>0 else 0)\n            g=Mesh();g.box(17.19*side,yy,.014,13.61,5.1,.054,\'pave\')\n            g.box(side*47,yy,0,19.9,22,14.89,\'dorm\');cap(g,side*47,yy,20,22,15.27,1.12,k,False)\n            g.put(\'宿舍后栋 · 体量待核 G03\',c)\n            for t in [-1,1]:\n                tree(side*18.7,yy+7.31*t,.77,3)\n                tree(side*21.49,yy+9.41*t,1.03,3)\n            for t in [-1,1]:\n                m=Mesh()\n                for kk in range(5):\n                    for level in range(4):window(m,(kk-2)*3.8,0,.93+level*3.54,1.57,2.16,rect=True,rows=2)\n                m.put(\'宿舍后栋端墙\',c,47*side,yy+11.005*t,0,pi if t>0 else 0)\ndorms()\nlog(\'residences\')\n\n\ndef bandstand(parent):\n    c=coll(\'09.4 ｜ ③ 野外舞台 · 扇形席朝西南 G06\',parent,ref=\'T0B8D97C6D853 · TF1A719468B81\',gap=\'G06 绝对朝向、进深与座席数待核\')\n    def put(m,name,b=0):return m.put(name,c,95.5,46.8,0,pi*.75,.815,bev=b)\n    mat(\'wing\',\'乐亭 · 赤褐色钢梁\',\'914c46\',.46,.29)\n    mat(\'portico\',\'乐亭 · 铅蓝立缝\',\'425470\',.34,.53)\n    mat(\'soffit\',\'乐亭 · 银灰吸声板\',\'cad2d4\',.61,.06,.08)\n    mat(\'redstone\',\'舞台红砖\',\'ad6357\',.7,0,0,(\'noise\',\'a86052\',6.2))\n    mat(\'patio\',\'暖陶方砖\',\'b86f57\',.73,0,0,(\'pave\',\'d7a284\',\'814b41\',.28,.28,.009))\n    # Parabolic canopy with seven staggered fasciae and true vent openings\n    def h(x):return 6.06-.044*x*x\n    def arch(m,x1,x2,y1,y2,b,t,k):\n        count=max(2,int((x2-x1)*8))\n        m.loft([[(x,y,z+h(x)) for y,z in [(y1,b),(y2,b),(y2,t),(y1,t)]] for x in [x1+(x2-x1)*i/count for i in range(count+1)]],k,False)\n    for j,(left,right,lip,raiseby) in enumerate([(-4.36,4.36,-3.71,.31),(4.33,7.29,-3.09,0),(-7.29,-4.33,-3.09,0),(7.24,9.18,-2.58,-.18),(-9.18,-7.24,-2.58,-.18)]):\n        m=Mesh();w=right-left;b=raiseby\n        arch(m,left,right,lip,4.04,b,b+.145,\'soffit\')\n        arch(m,left,right,lip-.07,4.09,b+.159,b+.42,\'dark\')\n        arch(m,left-.04,right+.04,lip-.17,4.12,b+.41,b+.516,\'portico\')\n        arch(m,left-.02,right+.02,lip-.135,lip+.05,b+.092,b+.208,\'rim\')\n        arch(m,left,right,4.02,4.12,b,b+.42,\'portico\')\n        for u in [left,right]:arch(m,u-.035,u+.035,lip,4.01,b-.115,b+.464,\'portico\')\n        for i in range(round(w/.374)+1):\n            x=left+i*w/round(w/.374)\n            arch(m,x-.019,x+.019,lip-.121,lip+.05,b+.147,b+.444,\'portico\')\n            arch(m,x-.01,x+.01,lip-.12,4.08,b+.509,b+.54,\'rim\')\n        for i in range(6):\n            y=lip+(4.04-lip)*(i+.5)/6\n            if j:arch(m,left,right,y-.185,y+.185,b-.128,b+.003,\'wing\')\n            else:arch(m,left,right,y-.015,y+.015,b-.021,b,\'rim\')\n            if i<5:\n                for n in range(4 if j==0 else 2):\n                    x=left+w*(n+.5)/(4 if j==0 else 2)\n                    z=h(x)+b-.035;v=V((x,y+.293,z));d=V((.088*x,0,1)).normalized()\n                    m.rod(v-d*.017,v+d*.045,.114,\'metal\',20)\n                    m.rod(v-d*.024,v-d*.012,.087,\'lamp\',20)\n        put(m,\'扇贝顶 · \'+[\'中央升拱\',\'东翼折拱\',\'西翼折拱\',\'东翼檐尾\',\'西翼檐尾\'][j])\n    m=Mesh()\n    m.box(0,.72,0,16.85,6.56,.563,\'redstone\')\n    m.box(0,.72,.552,17,6.67,.074,\'pil\')\n    for j in range(3):\n        m.box(0,-3.146+j*.227,0,17.61-.3*j,.3,.134+j*.134,\'sill\')\n        m.box(0,-3.146+j*.227,.134+j*.134,17.66-.3*j,.311,.039,\'pil\')\n    for i in range(-19,20):m.box(i*.431,-2.584,.08,.024,.067,.477,\'lightstone\')\n    m.box(0,-2.605,.486,16.8,.044,.043,\'lamp\')\n    m.xz([(-8,.59),(8,.59)]+[(x,h(x)+(.314 if abs(x)<4.38 else .0)) for x in [8-.16*j for j in range(101)]],3.745,.47,\'redstone\')\n    for s in [-1,1]:\n        for i in range(4):m.box(s*5.41,3.476,.974+i*.655,5.18,.138,.123,\'pil\')\n        for x,y in [(3.02,-.813),(6.11,2.64),(8.16,.24)]:\n            top=h(x)+(.31 if x<4 else -.194 if x>7.3 else 0)\n            m.cyl(s*x,y,.591,.428,top-.516,\'wing\',40,.399)\n            for dh,k,rad,t in [(.0,\'rim\',.46,.207),(.29,\'pil\',.442,.11),(top-1.335,\'soffit\',.426,.098),(top-1.061,\'soffit\',.428,.16),(top-.743,\'portico\',.468,.162)]:\n                m.cyl(s*x,y,.616+dh,rad,t,k,40)\n    m.opening(0,3.404,.626,2.212,3.19,1.457,.22,\'soffit\',52)\n    for i,(r,k) in enumerate([(3.14,\'rim\'),(3.01,\'pil\'),(2.68,\'rim\'),(2.46,\'wh\'),(2.335,\'rim\')]):\n        m.arch(0,3.279-.025*i,2.144,r,r*.463,.129,.124,k,48)\n        for s in [-1,1]:m.box(s*(r+.0645),3.279-.025*i,.616,.129,.124,1.55,k)\n    horseshoe(m,0,3.162,1.84,.714,\'portico\')\n    put(m,\'台口 · 六柱、退台、拱形音墙与蹄铁纹\',.009)\n    m=Mesh()\n    m.box(0,-6.8,.003,32.8,23.6,.055,\'patio\')\n    for j in range(26):\n        y=-3.78-j*.56\n        for s in [-1,1]:\n            for x in ([.14,.42,.7,.98,1.26] if j%4==0 else [1.26] if j%4>1 else [.98]):\n                m.box(x*s,y,.055,.268,.268,.009,\'pil\')\n    for j in range(4):\n        for i in range(-56,56):\n            if j!=1 or i%3==0:m.box((i+.5)*.28,-16.94-.28*j,.055,.268,.268,.009,\'pil\')\n    put(m,\'陶砖广场 · 象牙白镶线\')\n    m=Mesh()\n    for row0 in range(10):\n        y=-4.67-row0*1.272\n        for s in [-1,1]:\n            for j in range(2):\n                if j and row0>6:continue\n                x=(4.312+6.3*j)*s\n                for a in [-1,1]:\n                    m.box(x,y+.092*a,.486,5.76,.178,.084,\'honey\')\n                    m.box(x,y+.132*a,.426,5.65,.052,.063,\'line\')\n                for k in [-1,0,1]:\n                    for a in [-1,1]:\n                        m.box(x+k*2.37,y+.128*a,.055,.066,.06,.431,\'rim\')\n                        m.cyl(x+k*2.37,y+.128*a,.569,.013,.004,\'bronze\',8)\n                    m.box(x+k*2.37,y,.056,.075,.361,.03,\'rim\')\n    put(m,\'十排长条木座 · 分列与中道\',.008)\n    # A curved auditorium, with stepped planted seating on the two stage flanks.\n    m=Mesh()\n    def sector(r,R,z,H,a,b,k):\n        m.loft([[(d*cos(t),d*sin(t),v) for d,v in [(r,z),(r,H),(R,H),(R,z)]] for t in [a+(b-a)*i/32 for i in range(33)]],k)\n    for j in range(12):\n        r=17.12+j*.585;z=.263+.259*j\n        for a,b in [(-.964,-.373),(-.33,.348),(.394,.962)]:\n            sector(r,r+.59,0,z,a-pi/2,b-pi/2,\'redstone\')\n            sector(r-.001,r+.567,z-.085,z+.056,a-pi/2,b-pi/2,\'turf\')\n        for ang in [-.3515,.371]:\n            for p in range(2):sector(r+p*.294,r+p*.294+.295,.0,z-.08+.131*p,ang-.0215-pi/2,ang+.0215-pi/2,\'sill\')\n        for s in [-1,1]:\n            for x,w in [(10.237,3.61),(17.39,6.14)]:\n                m.box(s*x,-2.04+.574*j,0,w,.578,z,\'redstone\')\n                m.box(s*x,-2.04+.574*j,z-.103,w,.579,.143,\'turf\')\n            for p in range(2):m.box(s*13.18,-2.176+.574*j+.287*p,0,2.278,.289,z+.042-.129*(1-p),\'sill\')\n    for s in [-1,1]:\n        m.rod((s*13.18,-2.21,1.09),(s*13.18,4.49,4.096),.037,\'wh\')\n        for j in range(8):\n            v=-2.15+.92*j;m.cyl(s*13.18,v,.185+.414*j,.027,.94,\'wh\',12)\n        m.rod((s*8.5,4.53,3.66),(s*20.38,4.53,3.66),.034,\'wh\')\n        for j in range(13):m.cyl(s*(8.56+.98*j),4.53,3.06,.024,.61,\'wh\',10)\n    put(m,\'扇区 · 绿阶、踏步与扶手\')\n\ndef grounds():\n    ec=coll(\'09.2 ｜ ⑫ 西门共用设施及社团 G06\',ext,ref=\'TBAAF9076FDE5 · T4324A2E8E72D · T080C8C88C198\',gap=\'排屋与独屋之间的关系待核\')\n\n    m=Mesh()\n    m.box(0,0,.006,6.67,4.74,.235,\'ash\');m.box(0,0,.24,6.54,4.56,3.42,\'cream\')\n    m.rectroof(0,0,3.66,6.95,4.95,1.13,1.92,2.35,\'teal\')\n    m.box(0,0,3.61,7.01,5.01,.11,\'rim\')\n    for i in [-1,1]:\n        m.box(3.232*i,0,.23,.143,4.61,3.41,\'sill\')\n        m.box(.54*i,-2.353,.24,.111,.14,2.61,\'wh\')\n        m.box(0,2.34*i,3.49,6.85,.137,.126,\'wh\')\n        for j in range(4):m.box((1.16+.56*j)*i,-2.298,.24,.021,.027,3.32,\'ash\')\n    m.box(0,-2.36,.24,1.02,.131,2.48,\'ash\')\n    m.box(0,-2.44,.28,.926,.05,2.35,\'rim\')\n    m.box(0,-2.486,.76,.283,.018,1.61,\'gl2\')\n    m.ball(.37,-2.55,1.16,.052,.083,.052,\'metal\')\n    m.box(0,-2.39,2.749,1.175,.19,.111,\'wh\')\n    m.box(0,-2.39,3.097,1.031,.2,.121,\'lamp\')\n    m.box(0,-2.558,0,1.34,.561,.144,\'ash\')\n    m.box(0,-2.403,.145,1.31,.286,.091,\'sill\')\n    ob=m.mesh(\'社团活动室 · 折板墙面与单扇门\')\n    # Four multi-purpose blocks are built separately at the west entrance.\n    link(ob,\'独立活动室 · 暂置\',ec,137,-61,0,pi,1.32)\n    link(bench,\'长椅\',ec,138,-53,0,pi)\n\n    for i in range(6):\n        m=Mesh();m.box(0,0,0,3.2,4.42,2.38,\'br2\');m.box(0,0,2.38,3.7,4.94,.21,\'sill\')\n        window(m,0,-2.21,.03,1.06,2.07,rect=True,cols=1,rows=1,k=\'gl2\')\n        m.put(\'器材室\',ec,-34,-34-i*5.41,0,-pi/2)\n    c=coll(\'09.3 ｜ 东西附属设施 G06\',ext,gap=\'球馆与露天席位轮廓按二创分区暂放，建筑名称未定\')\n    m=Mesh();shell(m,0,0,0,30,45,10.31,\'brick\')\n    [m.xz([(-15,10.25),(15,10.25),(0,15.4)],i,.2,\'brick\') for i in (-22.4,22.4)]\n    for side in [-1,1]:\n        m.xz([(0,15.4),(15.74*side,10.0),(15.74*side,10.46),(0,15.86)],0,46.5,\'teal\')\n        for j in range(16):\n            yy=-22.99+3.064*j\n            m.rod((0,yy,15.87),(side*15.78,yy,10.47),.061,\'tile\')\n    belt(m,0,0,9.51,30.38,45.39,.433,\'pil\')\n    belt(m,0,0,.012,30.38,45.39,.653,\'sill\')\n    m.put(\'⑥ 体育馆 · 东侧山墙与折板顶\',c,101,-4.5)\n    m=Mesh()\n    for i in range(-2,3):\n        window(m,5*i,0,6.28,4.18,6.05-abs(i)*1.51,cols=5)\n        window(m,5*i,0,.62 if i else .1,3.9,3.34 if i else 4.15,rect=True,k=\'gl2\')\n    e=m.mesh(\'山墙 · 五联拱窗\')\n    for s in [-1,1]:link(e,\'山墙\',c,101,-4.5+22.51*s,0,0 if s<0 else pi)\n    m=Mesh()\n    for i in range(-4,5):\n        for z in [1,5]:window(m,i*4.93,0,z,3.341,3.25,k=\'gl2\',cols=4)\n        m.box(i*4.93-2.37,-.05,.651,.462,.447,8.92,\'pil\')\n    e=m.mesh(\'长边肋柱\')\n    for s in [-1,1]:link(e,\'长边肋柱\',c,101+s*15.01,-4.5,0,s*pi/2)\n    for i,(x,y,w,d,h) in enumerate([(-111,39,11,49,14),(-95,58,21,11,14),(-95,20,21,11,14),(-104,81,26,12,16),(-103,-10,33,16,9.5)]):\n        m=Mesh();shell(m,x,y,0,w,d,h,\'brick\');cap(m,x,y,w,d,h+.26,1,units=True);m.put((\'④ 综合教育栋 · 西侧楼体 \' if i<4 else \'⑤ 保健管理中心 · 西侧楼体 \')+str(i+1)+\' G06\',c)\n        for j in range(4):\n            m=Mesh();width=(w,d)[j%2];n=int(width/3)\n            for b in range(n):\n                for z in range(2 if h<10 else 3):window(m,(b-(n-1)*.5)*(width-.92)/n,0,1+z*4,1.43,2.39,detail=0)\n            m.put(\'附楼窗列\',c,x+sin(j*pi/2)*w/2,y-cos(j*pi/2)*d/2,0,j*pi/2)\n    bandstand(c)\n\ngrounds()\nlog(\'grounds\')\ncampus=coll(\'15 ｜ 路网与周界 · 参照 TC4AA71BCFA95\',ref=\'TC4AA71BCFA95\',gap=\'G09 非官方分区，暂定方位\')\naux=coll(\'16 ｜ 学院附属设施 · 依图暂排\',ref=\'TC4AA71BCFA95\',gap=\'G06\')\ntrans=coll(\'17 ｜ 巴士站与停车设施\',ref=\'TC4AA71BCFA95\',gap=\'G09\')\ngrounds2=coll(\'18 ｜ 球场 / 训练用地 G06\',ref=\'TC4AA71BCFA95\')\ndef span(m,a,b,z,width,h,k,offset=0):\n    x,y=a;dx,dy=b[0]-x,b[1]-y;l=hypot(dx,dy)\n    if l<.01:return\n    m.box(x+dx/2-dy*offset/l,y+dy/2+dx*offset/l,z,l,width,h,k,atan2(dy,dx))\ndef route(n,p,w=3.8,street=False,c=campus):\n    m=Mesh()\n    z=.023+.00038*len(c.objects) if street else .038+(.00048*len(c.objects))% .016\n    for a,b in zip(p,p[1:]):\n        span(m,a,b,.002,w,z,\'road\' if street else \'lane\')\n        for s1 in [-1,1]:\n            span(m,a,b,z+.003,.144,.006,\'wh\',s1*(w/2-.113))\n        if street:\n            u=V(a);v=V(b);count=max(1,int((u-v).length/7.12))\n            for i in range(count):span(m,u.lerp(v,(i+.18)/count),u.lerp(v,(i+.68)/count),z+.004,.126,.008,\'pil\')\n    for x,y in p[1:-1]:m.cyl(x,y,0,w/2,z+.0027,\'road\' if street else \'lane\')\n    return m.put(n,c)\ndef wall(n,p,c=campus,scale=1):\n    m=Mesh()\n    for a,b in zip(p,p[1:]):\n        u=V(a);v=V(b);count=max(1,round((v-u).length/6.54))\n        for z,d,h,k in [(0,.622,.37,\'sill\'),(.37,.465,1.687,\'br2\'),(2.048,.59,.119,\'pil\'),(2.716,.069,.079,\'metal\')]:\n            span(m,a,b,z*scale,d,h*scale,k)\n        for i in range(count+1):\n            x,y=u.lerp(v,i/count)\n            m.box(x,y,0,.731,.731,2.79*scale,\'br2\');m.box(x,y,2.79*scale,.869,.869,.141,\'pil\')\n            if i==count:continue\n            for j in range(1,17):\n                xx,yy=u.lerp(v,(i+j/17)/count);m.box(xx,yy,2.16*scale,.038,.038,.58*scale,\'metal\')\n    m.put(n,c)\ndef complexB(n,x,y,w,d,levels,c=aux,a=0,roof=\'tile\',face=\'brick\',H=4.19):\n    cc=coll(n,c,ref=\'TC4AA71BCFA95\',gap=\'G06 外观拟建\')\n    m=Mesh();ht=levels*H+.71;shell(m,0,0,0,w,d,ht,face)\n    belt(m,0,0,.01,w+.344,d+.344,.55,\'ash\')\n    for level in range(1,levels):\n        m.box(0,0,level*H+.075,w+.259,d+.259,.178,\'pil\')\n        m.box(0,0,level*H+.255,w+.293,d+.293,.057,\'sill\')\n    cap(m,0,0,w,d,ht+.26,.95,roof)\n    for t0 in [-1,1]:\n        for t1 in [-1,1]:m.box((w-.436)*t0*.5,(d-.436)*t1*.5,0,.796,.796,ht-.72,\'pil\')\n    m.put(n+\' · 主体\',cc,x,y,0,a)\n    for side in range(4):\n        length,thick=((w,d) if side%2==0 else (d,w))\n        th=a+side*pi/2;count=max(1,2*int(length/7.5)+1);bw=(length-1.032)/count\n        pane=Mesh()\n        for r in range(levels):\n            window(pane,0,0,r*H+1.029,min(2.15,bw*.661),2.467,.465,detail=0,k=\'glass\' if r%2 else \'gl2\')\n        pm=pane.mesh(n+\' · 标准窗\')\n        for j in range(count):\n            u=bw*(j-(count-1)/2);xx=x+cos(th)*u+sin(th)*thick/2;yy=y+sin(th)*u-cos(th)*thick/2\n            if side==0 and j==count//2:\n                m=Mesh()\n                for r in range(1,levels):window(m,0,0,r*H+1.04,bw*.712,2.45,.32,k=\'gl2\')\n                for sign in [-1,1]:\n                    m.box(.632*sign,-.137,.205,1.225,.223,2.845,\'gl2\');m.box(.061*sign,-.247,.222,.083,.063,2.779,\'gold\')\n                    m.cyl(1.47*sign,-1.58,.023,.109,3.23,\'pil\',10)\n                m.box(0,-.945,3.21,3.71,2.343,.21,roof);m.box(0,-.984,3.437,3.84,2.451,.086,\'pil\')\n                m.box(0,-.874,.011,3.3,2.11,.184,\'pil\');m.box(0,-2.018,.012,3.471,.337,.093,\'sill\')\n                m.put(\'入口 · 雨棚与门扇\',cc,xx,yy,0,th)\n            else:link(pm,\'窗列\',cc,xx,yy,0,th)\n    return cc\ndef masterplan():\n    west,east=frameXY(-214,-128.6),frameXY(214,-128.6)\n    route(\'外环 · 市街道路\',[(-282,-89.5),(-282,433),(384,433),(384,275),(184,115),(184,-89.5)],10.7,True)\n    route(\'校外 · 西门横街\',[(-355,7),(-276,7)],9.7,True);route(\'校外 · 东门横街\',[(178,24),(273,24)],9.7,True)\n    route(\'大学部 · 北支路\',[(319,409),(319,452)],9.7,True)\n    for label,points in [(\'西南\',[(-116,-81.86),(-273,-81.86),(-273,-.6)]),(\'西北\',[(-273,14.6),(-273,424),(311,424)]),(\'北东\',[(326,424),(375,424),(375,280),(175,120),(175,31.6)]),(\'东南\',[(175,16.4),(175,-81.86),(116,-81.86)])]:\n        wall(\'学院围墙 · \'+label,points)\n    for side in [-1,1]:\n        wall(\'宿舍街区围墙 · \'+str(side),[(21.5*side,-96.68),(66*side,-96.68),(66*side,-224),(0,-224)],res,.77)\n        route(\'宿舍外街\',[(73*side,-89.5),(73*side,-231),(0,-231)],8,True,res)\n        for j in range(5):\n            yy=-99.32-29.5*j\n            route(\'宿舍街 · 横路 %02d\'%(j+1),[(10.5*side,yy),(61*side,yy)],3.3,False,res)\n        route(\'宿舍街 · 后侧通路\',[(61*side,-99.32),(61*side,-217.32)],3,False,res)\n    route(\'西门路 · 纪念碑至训练场\',[(-273,7),(-249,7),(-249,west[1]),west],6)\n    route(\'白路东端 · 接东北斜路\',[east,(175,120),(184,115)],6)\n    route(\'西门路 · 教育栋\',[(-273,7),(-80,7),(-80,0),(-74,0)],5.65)\n    route(\'东门路 · 至食堂 B\',[(175,24),(78.9,24),(78.9,0),(75,0)],5.6)\n    route(\'东门路 · 更衣室支路\',[(120,115),(120,-73),(28,-73),(28,-19)],4.2)\n    route(\'西部社团路\',[(-191,7),(-191,west[1]-8)],4)\n    route(\'西部北街\',[(-249,111),(-122,111),(-122,7)],4)\n    route(\'教学区南路 · 西\',[(-210,7),(-210,-74),(-28,-74),(-28,-19)],4.3)\n    route(\'教学区南路 · 东\',[(154,24),(154,-73),(120,-73)],3.68)\n    for t0 in [-1,1]:\n        route(\'教学翼 · 纵路\',[(t0*79,-29.81),(t0*79,98),(t0*68,98)],3.479)\n        route(\'教学翼 · 横路\',[(t0*21,32),(t0*79,32)],3.217)\n        route(\'食堂后路\',[(t0*28,-29.5),(120 if t0>0 else -93,-29.5)],3.123)\n    route(\'训练馆通路\',[(-122,97.3),(-11.2,97.3),(-11.2,100.3),(47,100.3),(120,100.3)],2.456)\n    route(\'泳馆前 · 南北路\',[(-2.18,101),(-2.18,141.5)],3.55)\n    route(\'场地西侧纵路\',[(-114,97),(-114,157.4)],4.35)\n    route(\'场地东侧纵路\',[(54,99),(54,133.1)],4.37)\n    route(\'西区研究所支路\',[west,(-258,181),(-258,316),(-266,316),(-266,406),(319,406),(319,424)],5.11)\n    route(\'研究中心前路\',[(-266,351),(-241,351)])\n    route(\'大学部东翼入口\',[(319,348),(344,348),(344,351)],3.53)\n    route(\'大学部校舍前路\',[(282,345),(282,355)],3.34)\n    route(\'附属医院入口\',[(287,280),(287,287)],3.16)\n    route(\'更衣室入口\',[(107,-68),(107,-73)],2.7)\n    route(\'西区 · 横路与停车场接驳\',[(-191,68),(-122,68),(-80,68)],3.21)\n    route(\'连接 · 训练场与游泳馆\',[(-33,97),(-33,101)],3.13)\n    route(\'北馆后街\',[(-114,130.1),(54,130.1)],3.139)\n    route(\'东侧会场路\',[(121,88),(82,88),(82,69)],2.91)\n    route(\'西侧运动支路\',[(-65,-29),(-65,-74)],3.12)\n    route(\'足球场东侧通路\',[(-93,-29),(-93,-74)],3.16)\n    route(\'南门支路\',[(-28,-72.35),(-5.97,-72.35)],2.62)\n    route(\'南门东路\',[(28,-72.35),(5.97,-72.35)],2.62)\n    route(\'北区环线\',[(319,406),(319,280),(256,280),(256,345),(319,345)],5.39)\n    route(\'北院次路\',[(221,352),(221,280),(257,280)],4.023)\n    route(\'东侧斜行便道\',[(169,116),(169,127),(357,279),(319,280)],4.623)\n    for x,y,a,n in [(-273,7,-pi/2,\'西门\'),(175,24,pi/2,\'东门\'),(319,424,pi,\'大学部北口\')]:\n        m=Mesh()\n        for s0 in [-1,1]:\n            xx=7.6*s0\n            m.box(xx,0,0,1.54,1.44,4.27,\'br2\')\n            for z,w,h,k in [(0,1.83,.46,\'sill\'),(4.11,1.77,.344,\'pil\'),(4.44,1.36,.222,\'sill\'),(4.661,1.78,.168,\'pil\'),(4.84,.43,.798,\'lamp\'),(5.64,.66,.099,\'metal\')]:m.box(xx,0,z,w,w,h,k)\n            m.box(xx,-.78,.84,.71,.149,2.97,\'gold\');m.box(xx,-.889,.9,.581,.076,2.844,\'metal\')\n            for i in range(13):m.cyl((4.51+.235*i)*s0,.802,.109,.042,2.36,\'metal\',6)\n            for z in [.21,2.264]:m.box(5.884*s0,.802,z,3.08,.085,.112,\'metal\')\n            for i in range(6):m.box(0,-2-i*.836,.066,4.64,.404,.013,\'wh\')\n            m.box(s0*5.,-3.13,.013,.105,.105,2.68,\'metal\')\n            m.box(s0*5.,-3.13,2.2,1.45,.086,.61,\'forest\')\n            m.box(s0*5.,-3.18,2.49,.865,.03,.059,\'wh\')\n            for d in [-1,1]:m.box(s0*5+.29,-3.179,2.51+d*.083,.365,.034,.056,\'wh\',0)\n        m.put(n+\' · 铁门及指示牌 G04\',gate,x,y,0,a)\n    complexB(\'⑬ 尖端研究中心 · 先端因子研究センター\',-244,376,31,41,4,roof=\'teal\')\n    complexB(\'⑭ 大学部校舍\',282,374,61,38,4)\n    complexB(\'⑭ 大学部东翼\',344,364,36,26,3)\n    complexB(\'⑮ 附属医院\',287,311,47,47,5,roof=\'teal\',face=\'pil\')\n    m=Mesh();m.box(287,286.92,18.86,4.98,.362,1.265,\'medic\');m.box(287,286.93,17.05,1.265,.417,4.88,\'medic\')\n    m.put(\'医院十字标志\',aux)\n    for j in range(4):\n        complexB(\'⑪ 教职员宿舍 %02d\'%(j+1),-239,-8-19.42*j,37,10.63,3,a=radians(12),roof=\'blue\',face=\'dorm\')\n        complexB(\'⑫ 课外活动共用设施 %02d\'%(j+1),-217,25+j*23.04,38,14,1,roof=\'teal\',H=5.15)\n        route(\'⑫ 短接路\',[(-217,14.45+23.04*j),(-191,14.45+23.04*j)],2.86)\n        route(\'⑪ 职员宿舍便道\',[(-237,-14-19.42*j),(-210,-14-19.42*j)],2.23)\n    complexB(\'⑧ 室内健身馆与舞蹈室\',-87,115,37,26,2,roof=\'teal\',H=5.52)\n    complexB(\'⑨ 更衣室 · 网球场东侧\',107,-52.5,13,32,1,roof=\'teal\',H=4.33)\n    m=Mesh()\n    for z,r,h,k in [(0,4,.28,\'pave\'),(.28,2.68,.39,\'ash\'),(.67,2.34,.37,\'sill\'),(1.04,1.61,.49,\'slate\')]:m.cyl(-239,197,z,r,h,k,32)\n    m.rectroof(-239,197,1.53,2.08,2.08,6.14,.58,.58,\'slate\');m.rectroof(-239,197,7.67,1.,1.,1.246,.49,.49,\'bronze\')\n    m.box(-239,195.985,2.12,1.162,.11,1.472,\'gold\');m.put(\'⑨ 纪念碑 · 西北步道\',aux)\n    route(\'纪念碑支路\',[(-258,197),(-239,197)],2.82)\nmasterplan()\ndef pitches():\n    m=Mesh()\n    m.box(-47,-50,.001,21,35,.04,\'dirt\')\n    for s0 in [-1,1]:\n        m.box(-47+s0*10.34,-50,.041,.191,35,.025,\'pil\');m.box(-47,-50+s0*17.38,.041,21,.19,.023,\'pil\')\n    m.put(\'⑥ 开放空间 · 红土场\',grounds2)\n    # Tennis, continuous double row with separate net posts, service boxes and fencing\n    tn=coll(\'④ 网球 · 2 × 2\',grounds2)\n    for i in range(4):\n        m=Mesh();m.box(0,0,.007,31.9,17.9,.046,\'sport\');m.box(0,0,.054,24.,10.944,.017,\'teal\')\n        for t0 in [-1,1]:\n            for q in [4.114,5.479]:m.box(0,q*t0,.072,23.92,.065,.013,\'wh\')\n            m.box(t0*11.898,0,.073,.092,11,.013,\'wh\');m.box(t0*6.41,0,.073,.081,8.263,.013,\'wh\')\n            m.cyl(0,6.369*t0,.062,.064,1.064,\'metal\',12)\n        m.box(0,0,.072,12.8,.058,.014,\'wh\')\n        for u in range(11):m.box(0,0,.142+u*.091,.017,12.691,.015,\'board\')\n        for j in range(-63,64):m.box(0,j*.1,.146,.014,.012,.928,\'metal\')\n        m.box(0,0,1.066,.065,12.727,.075,\'wh\')\n        m.put(\'④ 网球场 %02d\'%(i+1),tn,47+32*(i%2),-41.7-18.4*(i//2))\n    m=Mesh()\n    for a,b in [((30.6,-69.7),(95.4,-69.7)),((30.6,-32.3),(95.4,-32.3)),((30.6,-69.7),(30.6,-32.3)),((95.4,-69.7),(95.4,-55)),((95.4,-47),(95.4,-32.3))]:\n        u,v=V(a),V(b);n=round((v-u).length/3.)\n        for j in range(n+1):m.cyl(*u.lerp(v,j/n),0,.061,3.81,\'teal\',8)\n        for j in range(21):span(m,a,b,.15+j*.178,.019,.019,\'teal\')\n        for j in range(n*16):m.box(*u.lerp(v,j/(n*16)),.122,.016,.016,3.591,\'teal\')\n    m.put(\'围栏 · 东侧入场\',tn)\n    # Full field linework. Relative, not an absolute scale anchor.\n    soc=coll(\'⑤ 足球场 · 西区草地\',grounds2)\n    x,y=-143,-43;m=Mesh()\n    for i in range(16):m.box(-42.75+i*5.7,0,0,5.701,55.75,.042,\'turf\' if i%2 else \'stripe2\')\n    for a in [-1,1]:\n        m.box(0,25*a,.043,82.12,.145,.011,\'wh\')\n        m.box(41*a,0,.043,.128,50.1,.011,\'wh\')\n        m.cyl(32*a,0,.046,.128,.011,\'wh\')\n        for d0,wd in [(13.,31.6),(4.446,14.7)]:\n            m.box((41-d0)*a,0,.044,.131,wd,.012,\'wh\')\n            for b in [-1,1]:m.box((41-d0/2)*a,wd*.5*b,.043,d0,.13,.011,\'wh\')\n        m.tube([(a*(32-7.15*cos(j*.0607)),7.15*sin(j*.0607),.058) for j in range(-16,17)],.067,\'wh\',7)\n        for b in [-1,1]:\n            m.cyl(41*a,25*b,.055,.046,1.49,\'wh\',8);m.box(41*a+.225,25*b,1.22,.443,.04,.32,\'cork\')\n            m.tube([(a*(41-.947*cos(j*pi/32)),b*(25-.947*sin(j*pi/32)),.058) for j in range(17)],.06,\'wh\',7)\n    m.box(0,0,.043,.133,50,.01,\'wh\');m.hoop(0,0,.051,7.15,.065,\'wh\',96);m.cyl(0,0,.046,.164,.013,\'wh\')\n    m.put(\'⑤ 足球场 · 双禁区 / 弧顶 / 角旗 / 草纹\',soc,x,y)\n    for s0 in [-1,1]:\n        m=Mesh()\n        for side in [-1,1]:\n            m.cyl(0,2.98*side,.026,.068,2.1,\'wh\',10)\n            m.rod((0,2.98*side,2.126),(1.19,2.98*side,2.126),.056,\'wh\')\n            m.rod((1.19,2.98*side,2.126),(1.82,2.98*side,.037),.048,\'wh\')\n            for v in range(12):m.rod((v*.103,side*2.98,2.094),(v*.153,side*2.98,.061),.009,\'pil\',5)\n        m.box(0,0,2.094,.135,6.07,.122,\'wh\')\n        for k in range(51):\n            m.rod((1.19,k*.119-2.979,2.123),(1.82,k*.119-2.979,.065),.01,\'pil\',5)\n            m.rod((0,k*.119-2.979,2.123),(1.19,k*.119-2.979,2.123),.01,\'pil\',5)\n        for k in range(19):m.box(1.82-.63*k/18,0,.062+2.051*k/18,.019,5.961,.019,\'pil\')\n        m.put(\'球门与挂网\',soc,x+41*s0,y,0,pi if s0<0 else 0)\npitches()\ndef traffic():\n    def lot(n,x,y,w,d,a=0,levels=1):\n        cp=coll(n,trans,gap=\'据 TC4AA71BCFA95 试排\')\n        for lev in range(levels):\n            m=Mesh();z=3.27*lev\n            m.box(0,0,z,w,d,.175,\'asphalt\')\n            lines=int((w-3.1)/2.631)\n            for s1 in [-1,1]:\n                for i in range(lines+1):\n                    xx=(i-lines*.5)*2.631;m.box(xx,(d/2-3.36)*s1,z+.177,.092,5.18,.017,\'wh\')\n                    if i<lines:m.box(xx+1.315,(d/2-1.43)*s1,z+.18,1.71,.166,.121,\'sill\')\n                m.box(s1*w/2,0,z+.16,.222,d,.231,\'sill\')\n                if levels>1:\n                    m.box(0,(d/2-.09)*s1,z+.162,w,.195,.834,\'sill\')\n                    for i in range(7):\n                        m.box((w-1)*(i/6-.5),s1*(d/2-.37),z,.461,.561,3.33 if lev<levels-1 else 1.2,\'pil\')\n            if lev<levels-1:\n                m.loft([[(X,-1.94,Z),(X,1.94,Z),(X,1.94,Z+.119),(X,-1.94,Z+.119)] for X,Z in [(-w*.422,z+.16),(w*.42,z+3.46)]],\'con\')\n            m.put(n+\' · %02d 层\'%(lev+1),cp,x,y,0,a)\n    lot(\'① 来访者停车场\',165,149,51,19,.62)\n    lot(\'② 教职员停车场\',-158,-5.8,54,19.29)\n    lot(\'③ 大学部停车场\',215,375,52,31)\n    lot(\'④ 来院者立体停车场\',238,311,28,42,3.14159/2,3)\n    route(\'停车接驳 · 来院者\',[(237,327),(237,345)],4.45)\n    route(\'校车支路 · 大学停车场\',[(215,406),(215,390)],4.37)\n    route(\'访客停车接驳\',[(178,143),(184,135)],4.3)\n    # Shelters, signs, timetables and curb markings\n    m=Mesh()\n    for x in [-2.64,2.64]:\n        m.cyl(x,.87,.04,.066,2.948,\'forest\');m.rod((x,.87,2.24),(x,-.645,2.87),.056,\'forest\')\n    m.box(0,0,2.915,6.11,2.32,.153,\'teal\')\n    m.box(0,.86,.778,5.39,.074,1.713,\'at\')\n    m.box(-.55,.537,.477,3.755,.494,.105,\'honey\')\n    for x in [-2.19,.94]:m.box(x,.528,0,.122,.31,.485,\'metal\')\n    m.box(1.916,.764,.972,1.041,.082,1.344,\'wh\')\n    for i in range(9):m.box(1.916,.702,1.211+i*.111,.839,.047,.033,\'asphalt\')\n    m.cyl(3.31,0,0,.061,2.344,\'metal\')\n    m.rod((3.31,-.05,2.54),(3.31,.057,2.54),.424,\'forest\',28)\n    m.box(3.31,-.094,2.384,.431,.104,.314,\'wh\')\n    m.box(3.31,-.154,2.524,.346,.034,.111,\'gl2\')\n    for j in [-1,1]:m.rod((3.31+j*.14,-.169,2.362),(3.31+j*.14,-.078,2.362),.065,\'wh\')\n    shelter=m.mesh(\'候车亭与站牌\')\n    for j,(x,y,a) in enumerate([(-274.77,91,-pi/2),(-274.77,270,-pi/2),(-176,425.88,pi),(-61,425.88,pi),(164,425.88,pi),(291,425.88,pi),(376.9,323,pi/2),(176.93,69,pi/2),(176.93,-49,pi/2),(-100,-83.22,0),(94,-83.22,0)]):\n        link(shelter,\'巴士站 %02d\'%(j+1),trans,x,y,0,a)\n    m=Mesh();m.box(0,0,.017,.163,.162,1.505,\'sill\');m.box(0,0,1.069,.72,.303,.93,\'wh\')\n    m.box(0,-.16,1.13,.618,.054,.742,\'medic\')\n    for w,h in [(.418,.121),(.114,.421)]:m.box(0,-.204,1.5-h/2,w,.057,h,\'wh\')\n    m.box(0,-.192,1.161,.43,.052,.059,\'lamp\');kit=m.mesh(\'急救柜\')\n    for j,(x,y) in enumerate([(-220,17),(-241,351),(-153,167),(-89,100),(-35,98.9),(12,100),(19,30),(56,-16),(-56,-16),(85,11),(103,-32),(-109,13),(-96,-26),(267,282),(284,352),(26,-99),(-26,-99)]):\n        link(kit,\'AED %02d\'%(j+1),trans,x,y,0)\ntraffic()\nfor side in [-1,1]:\n    for i in range(37):\n        ang=pi*(i/36-.5);u=side*(130+104*cos(ang));v=104*sin(ang)\n        if (v< -49 and abs(u)<157) or (side<0 and v>34 and u< -205):continue\n        tree(*frameXY(u,v),rng.uniform(.85,1.24),1)\n    for i in range(22):tree(*frameXY(side*5.8*i,105),rng.uniform(.92,1.48),1)\n    for i in range(13):tree(side*(15+i*.43),-43-2.02*i,rng.uniform(.73,1.24),3)\n    for i in range(7):tree(side*(42+rng.random()*7),62+4.01*i,rng.uniform(.74,1.02),1)\n    for i in range(11):tree(side*20,56+i*3.6,.86,2)\nfor j in range(28):\n    tree(-187,15+5.25*j,1.25,1) if j not in (0,4,5,9,10,13,18,19) else None\n    tree(-135,13+j*4.73,1.2,1) if j not in [11,12,20,21] else None\n    tree(160,-70+j*6.5,1.12,1) if j not in [14,15] else None\nfor j in range(21):\n    tree(-131+j*5.6,398,1.12,1);tree(73+5.12*j,398,1.,1)\nlog(\'sites\')\n\n\nmat(\'sunpane\',\'向阳磨砂窗\',\'ceeaff\',.19,.04,1.48)\nmat(\'cel\',\'青灰吊顶\',\'c2c7c7\');mat(\'sage\',\'青瓷墙裙\',\'82a99d\');mat(\'bed\',\'棉布\',\'faf7ed\')\nmat(\'denim\',\'靛蓝布\',\'50699e\');mat(\'book\',\'墨绿书脊\',\'1b5950\');mat(\'oak\',\'檀木\',\'935632\')\nmat(\'brass\',\'黄铜把手\',\'c39247\',.23,.61)\nI=bpy.data.scenes.new(\'室内 ｜ 独立样间归档 G07\')\nI.collection.children.link(inside);S.collection.children.unlink(inside)\nI.unit_settings.system=\'NONE\';I[\'状态\']=\'按索引缩图制作的独立空间研究。尺寸、开间数、楼层、栋号未锁定。\'\ndef area(c,name,p,aim,pow,w,d,col=(1,.89,.76)):\n    L=bpy.data.lights.new(name,\'AREA\');L.energy=pow;L.shape=\'RECTANGLE\';L.size=w;L.size_y=d;L.color=col\n    o=bpy.data.objects.new(name,L);c.objects.link(o);o.location=p;o.rotation_euler=(V(aim)-V(p)).to_track_quat(\'-Z\',\'Y\').to_euler()\ndef study(title,x,width,length,h,refs,floor=\'floor\',tint=\'cream\'):\n    c=coll(title,inside,ref=refs,gap=\'G07 独立室内研究，未知楼层\')\n    m=Mesh();m.box(0,0,-.18,width,length,.18,floor);m.box(0,0,h,width+.42,length+.42,.18,\'cel\')\n    for t in [-1,1]:\n        m.box(0,t*(length+.18)*.5,0,width+.4,.18,h,tint)\n        m.box(t*(width+.18)*.5,0,0,.18,length,h,tint)\n        for z,k,v in [(0,\'wal\',.164),(h-.22,\'wal\',.108),(h-.112,\'wood\',.1)]:\n            m.box(0,t*(length-.095)*.5,z,width,.094,v,k)\n            m.box(t*(width-.095)*.5,0,z,.094,length,v,k)\n    m.put(\'地板 · 墙与顶\',c,x)\n    return c\ndef corridor():\n    c=study(\'11.1 ｜ 教室走廊\',0,4.6,30,4.8,\'TA39B9BD94479 · T0E00C7A6DCD6 · TE1B1BEE961EE\')\n    m=Mesh()\n    for t in [-1,1]:\n        m.box(t*2.245,0,.154,.132,30,.828,\'sage\')\n        for z in [.106,.914,1.012]:m.box(t*2.232,0,z,.161,30,.08,\'wood\')\n        for j in range(-15,16):m.box(t*2.214,j,.169,.169,.081,.753,\'wood\')\n        m.box(t*1.83,0,4.736,.104,30,.079,\'wal\')\n    for j in range(11):\n        y=-14.92+2.985*j\n        for t in [-1,1]:\n            m.box(t*2.213,y,0,.244,.241,3.44,\'wood\')\n            m.box(t*2.162,y,3.256,.282,.369,.157,\'wal\')\n            m.box(t*2.134,y,3.416,.351,.402,.089,\'honey\')\n        m.arch(0,y,3.461,2.099,1.034,.203,.324,\'wood\',32)\n        m.arch(0,y,3.461,2.066,1.014,.057,.293,\'wal\',32)\n        if j%2:\n            m.cyl(0,y+1.47,3.934,.033,.842,\'metal\')\n            m.lathe(0,y+1.47,[(.122,3.687),(.236,3.717),(.33,3.805),(.347,3.88)],\'lamp\')\n            m.lathe(0,y+1.47,[(.376,3.854),(.389,3.915),(.157,4.016),(.068,4.061)],\'metal\')\n            area(c,\'吊灯面光\',(0,y+1.47,3.63),(0,y+1.47,0),68,.68,.68)\n    m.put(\'连续栗木拱梁 · 乳白吊灯\',c)\n    r=Mesh()\n    for j in range(10):\n        y=-13.43+j*2.985\n        window(r,-y,0,1.149,2.371,2.947,.8,k=\'sunpane\',cols=4,rows=3)\n        area(c,\'侧向天光\',(2.012,y,2.37),(-1.4,y-.83,.27),158,2.02,2.21,(.772,.89,1))\n    r.put(\'右侧拱窗\',c,2.3,0,0,-pi/2)\n    m=Mesh()\n    for j in range(10):\n        u=-13.43+j*2.985\n        if j%2:\n            m.box(u,-.16,.022,1.69,.191,3.18,\'wal\')\n            for t in [-1,1]:\n                x=u+t*.392;m.box(x,-.282,.038,.758,.081,3.014,\'wood\')\n                for z in [.297,1.15]:m.box(x,-.334,z,.532,.034,.657,\'oak\')\n                m.box(x,-.34,1.956,.47,.049,.829,\'gl2\')\n                m.ball(u+t*.125,-.364,1.17,.051,.1,.057,\'brass\')\n            m.box(u,-.186,3.196,1.801,.176,.104,\'wood\')\n            window(m,u,0,3.394,1.569,.627,rect=True,k=\'at\',cols=4,rows=1)\n            m.box(u+.98,-.391,3.209,.072,.641,.28,\'pil\')\n        else:window(m,u,0,3.431,2.117,.584,rect=True,k=\'gl2\',cols=4,rows=1)\n    m.put(\'门扇 · 高侧窗与班牌\',c,-2.3,0,0,pi/2)\n    m=Mesh()\n    window(m,0,15,.375,3.511,3.656,.282,k=\'sunpane\',cols=5,rows=5)\n    m.put(\'尽端采光窗\',c)\ncorridor()\n\n\ndef classroom():\n    X=13;c=study(\'11.2 ｜ 普通教室\',X,9.2,11.6,4.13,\'TC2705187E492 · T70148F9503BA\')\n    m=Mesh()\n    for t in [-1,1]:\n        m.box(t*4.554,0,0,.119,11.6,1.01,\'wood\');m.box(t*4.51,0,.91,.154,11.6,.116,\'oak\')\n    m.box(0,5.67,.74,7.2,.22,2.619,\'wood\')\n    m.box(0,5.542,.88,6.93,.086,2.337,\'board\')\n    m.box(0,5.364,.864,6.92,.33,.062,\'honey\')\n    for j in range(4):m.box(1+j*.26,5.34,.935,.168,.043,.038,\'pil\')\n    m.box(-2.27,5.349,.934,.23,.1,.073,\'slate\')\n    m.box(0,4.23,0,8.17,2.752,.19,\'oak\')\n    m.box(0,4.23,.19,8.2,2.787,.065,\'floor\')\n    m.box(0,3.71,.256,1.861,.681,.989,\'wood\');m.box(0,3.71,1.245,2.004,.776,.074,\'honey\')\n    for i in range(-2,3):m.box(i*.36,3.361,.329,.327,.028,.847,\'oak\')\n    m.box(0,3.66,1.32,.41,.266,.022,\'bed\')\n    for j in range(3):\n        y=3.73-j*3.67\n        for x in (-2.24,2.24):\n            m.box(x,y,3.91,2.07,.398,.22,\'ash\')\n            m.box(x,y,3.889,1.97,.36,.043,\'lamp\')\n            area(c,\'白光灯\',(X+x,y,3.78),(X+x,y,.8),95,2,.36,(1,.968,.921))\n        area(c,\'窗光\',(X+4.3,y,2.45),(X-.7,y-.45,.6),345,2.91,2.36,(.821,.91,1.0))\n    m.put(\'讲台 · 黑板 · 护墙\',c,X,bev=.017)\n    m=Mesh()\n    for j in range(3):\n        y=3.73-j*3.67\n        window(m,-y,0,1.151,3.12,2.49,rect=True,cols=4,rows=2,k=\'sunpane\')\n        for s in (-1,1):\n            for i in range(6):m.cyl(-y+s*(1.307+i*.091),-.273+.04*(-1)**i,1.06,.072,2.689,\'bed\',8)\n        m.box(-y,-.39,3.781,3.64,.263,.11,\'wood\')\n    m.put(\'教室采光窗与窗帘\',c,X+4.6,0,0,-pi/2)\n    m=Mesh()\n    for t in [-1,1]:\n        for u in [-1,1]:\n            m.cyl(.381*t,.253*u,.01,.033,.754,\'metal\')\n            m.cyl(.198*t,-.533+.186*u,.01,.027,.523,\'metal\')\n        m.rod((.193*t,-.74,.42),(.196*t,-.806,1.051),.022,\'metal\')\n    m.box(0,0,.59,.811,.53,.112,\'wood\')\n    m.box(0,0,.743,.962,.679,.066,\'honey\')\n    m.box(0,-.535,.477,.478,.46,.062,\'denim\')\n    m.box(0,-.79,.81,.499,.078,.248,\'denim\')\n    d=m.mesh(\'单人课桌椅\')\n    for j in range(5):\n        for i in range(5):\n            x=X+(i-2)*1.49;y=1.965-j*1.445\n            link(d,\'课桌与椅 %02d\'%(j*5+i+1),c,x,y,bev=.012)\n            if (i+j*3)%4==0:\n                m=Mesh();m.box(0,0,0,.331,.225,.037,\'book\');m.box(0,0,.037,.31,.203,.009,\'bed\')\n                m.put(\'练习本\',c,x,y,.809,rng.uniform(-.32,.3))\nclassroom()\ndef twin():\n    X=24;c=study(\'11.3 ｜ 双人寝室\',X,5.22,5.84,3.1,\'TFB99138F91BE · TB1F03AA0A003\')\n    m=Mesh();window(m,0,2.92,.986,2.893,1.791,rect=True,cols=3,rows=2,k=\'sunpane\')\n    for j in range(-15,16):m.cyl(j*.102,2.53+.057*cos(2.53*j),.947,.066,1.91,\'bed\',10)\n    m.box(0,2.524,2.84,3.421,.167,.086,\'wood\')\n    m.box(0,2.225,.019,2.199,.798,.88,\'wood\')\n    m.box(0,2.225,.89,2.306,.865,.073,\'wal\')\n    m.box(0,1.81,.059,.673,.091,.817,\'cel\');m.box(0,1.731,.516,.611,.062,.046,\'rim\')\n    for s in [-1,1]:\n        for i in range(3):\n            m.box(s*.741,1.805,i*.265+.069,.677,.142,.243,\'oak\')\n            m.ball(s*.74,1.706,i*.265+.181,.04,.058,.04,\'brass\')\n        for j in range(6):m.box(s*(.508+j*.077),2.22,.96,.068,.263,.373+.125*rng.random(),[\'book\',\'denim\',\'wood\',\'cream\'][j%4])\n        m.box(s*.601,.334,0,.59,.59,.497,\'chair\')\n        m.box(s*.601,.334,.495,.608,.608,.064,\'turf\')\n        m.box(s*1.777,.092,0,1.465,3.48,.022,\'denim\')\n        m.box(s*1.777,.092,.024,1.308,3.244,.012,\'cel\')\n        m.box(s*1.889,1.444,.247,1.276,2.42,.206,\'wood\')\n        m.box(s*1.889,1.444,.458,1.264,2.405,.171,\'bed\')\n        m.box(s*1.889,1.125,.63,1.242,1.708,.14,\'bed\' if s>0 else \'stands\')\n        m.box(s*1.889,1.71,.751,1.25,.192,.048,\'cream\')\n        m.box(s*1.889,2.269,.636,.886,.408,.192,\'bed\')\n        for a in [-1,1]:\n            for b in [-1,1]:m.cyl(s*1.889+.606*a,1.444+1.149*b,.03,.034,1.272 if b==1 else .602,\'metal\')\n        m.arch(s*1.889,2.598,1.29,.612,.174,.047,.068,\'metal\')\n        for i in range(-2,3):m.cyl(s*1.889+i*.186,2.587,.469,.021,.974-.022*i*i,\'metal\')\n        m.box(2.15*s,-1.892,.806,.806,1.712,.085,\'wood\')\n        for a in [-1,1]:m.box(2.159*s,-1.896+.778*a,0,.748,.082,.82,\'wood\')\n        m.box(1.451*s,-1.87,.441,.496,.48,.073,\'denim\')\n        m.box(1.23*s,-1.87,.522,.098,.484,.441,\'denim\')\n        m.cyl(1.451*s,-1.87,.024,.052,.448,\'metal\');m.cyl(1.451*s,-1.87,.024,.232,.061,\'metal\')\n    m.cyl(0,2.143,.962,.151,.264,\'pil\',20,.194)\n    for j in range(8):\n        a=j*.79;m.rod((0,2.143,1.176),(.21*cos(a),2.143+.21*sin(a),1.445+.051*j),.051,\'chair\',6,.012)\n    m.put(\'寝具与家具 · 窗帘与盆栽\',c,X,bev=.032)\n    area(c,\'窗光\',(X,2.22,2.21),(X,-.5,.21),190,2.512,1.2,(.829,.913,1))\n    area(c,\'室内补光\',(X,-1,2.89),(X,1,.1),184,2.41,1.283)\ntwin()\n\n\nmat(\'aquablue\',\'泳池面\',\'0284cd\',.28,.08,.08,(\'noise\',\'24c2ef\',3.7))\ndef aquatics():\n    X=49\n    c=study(\'11.4 ｜ 室内泳馆\',X,26,42,14.68,\'T5AFCBFA2716A · TCA47E33A4507 · T8C5E2707F64E\',\'con\',\'cel\')\n    m=Mesh()\n    m.box(0,0,0,18,32.32,.09,\'pool\')\n    m.box(0,0,.09,18,32.32,.018,\'aquablue\')\n    for t in [-1,1]:\n        for i in range(8):\n            x=(9.17+i*.064)*t;m.box(x,0,.262,.031,33.26,.026,\'pil\')\n            y=(16.35+i*.064)*t;m.box(0,y,.262,18.29,.031,.026,\'pil\')\n        m.box(t*11,0,.003,4,42,.25,\'con\')\n        m.box(0,t*18.58,.003,18,4.84,.25,\'con\')\n        m.box(t*9.04,0,.21,.178,32.43,.08,\'wh\')\n        m.box(0,t*16.2,.21,18,.169,.08,\'wh\')\n        for z,w,h,k in [(.259,.299,.72,\'rim\'),(6.43,.504,.351,\'rim\'),(6.777,.368,.783,\'gl2\'),(7.56,.582,.31,\'sill\'),(12.7,.638,.388,\'rim\')]:\n            m.box(t*(13-w/2),0,z,w,42,h,k);m.box(0,t*(21-w/2),z,26,w,h,k)\n    m.put(\'釉砖水池 · 排水篦与檐带\',c,X)\n    m=Mesh()\n    for j in range(6):\n        x=(j-2.5)*2.904\n        m.box(x,0,.109,.164,29.77,.012,\'gl2\')\n        for s in [-1,1]:\n            m.box(x,s*14.851,.11,1.55,.161,.011,\'gl2\')\n            m.box(x,s*16.969,.26,.456,.51,.537,\'rim\')\n            m.box(x,s*16.969,.76,.779,.723,.158,\'wh\')\n            m.box(x,s*16.969,.911,.791,.727,.041,\'stands\')\n    m.put(\'出发台与道线 · 数量暂定\',c,X,bev=.012)\n    m=Mesh()\n    for j in range(-4,5):\n        for z in [1.19,8.14]:\n            window(m,j*4.51,0,z,3.76,4.601,.968,k=\'sunpane\',cols=3,rows=2)\n        for z in [4.47,11.33]:\n            m.rod((j*4.51+2.241,0,z),(j*4.51+2.241,-.417,z+.245),.056,\'metal\')\n            m.cyl(j*4.51+2.241,-.397,z+.241,.107,.394,\'lamp\',10,.248)\n        m.box(j*4.51,-.35,6.891,1.041,.25,.368,\'lamp\')\n    d=m.mesh(\'两层拱窗与壁灯\')\n    for t in [-1,1]:\n        link(d,\'泳池内侧窗\',c,X+13*t,0,0,-t*pi/2)\n        for j in [-1,0,1]:area(c,\'窗光\',(X+t*12.388,j*12,6.12),(X,j*12,.93),880,8,9,(.778,.861,1))\n    m=Mesh()\n    window(m,0,21,1.314,12.1,4.63,rect=True,cols=5,rows=1,k=\'sunpane\')\n    window(m,0,21,8.317,12.1,3.783,.653,cols=3,rows=1,k=\'gl2\')\n    for t in [-1,1]:window(m,9.4*t,21,.263,1.722,3.11,rect=True,k=\'sage\',rows=1)\n    for j in range(23):\n        y=-20.5+41*j/22\n        curve=[(7.48*cos(i*pi/24),y,13.05+1.44*sin(i*pi/24)) for i in range(25)]\n        if j:\n            m.bridge(m.verts(prev),m.verts(curve),\'sunpane\',True,False)\n        m.tube([(x,yy,z-.053) for x,yy,z in curve],.111,\'rim\',8)\n        for t in [-1,1]:\n            m.box(t*10.25,y,13.008,5.6,.288,.257,\'sill\')\n            m.box(t*10.68,y,12.947,1.12,.333,.078,\'lamp\')\n        prev=curve\n    for i in range(0,25,2):\n        x=7.48*cos(i*pi/24);z=12.978+1.44*sin(i*pi/24)\n        m.rod((x,-20.5,z),(x,20.5,z),.088,\'rim\')\n    for j in range(4):area(c,\'天窗\',(X,-14.75+j*9.85,12.73),(X,-14.75+j*9.85,.4),1210,12,8,(.822,.908,1))\n    m.put(\'拱顶采光窗与短边墙\',c,X)\n    m=Mesh();m.box(10.5,4,.249,2.22,3.171,.399,\'wh\');m.box(10.5,4,.633,1.283,1.767,10.11,\'stands\')\n    for j,z in enumerate([4.68,10.551]):\n        m.box(8.53,4,z,6.81,2.649,.451,\'stands\')\n        m.box(8.53,4,z+.442,6.816,2.666,.059,\'wh\')\n        for t in [-1,1]:\n            for i in range(6):m.cyl(6.474+.988*i,4+t*1.24,z+.49,.034,1.059,\'wh\')\n            for h in (1.,1.537):m.box(8.926,4+t*1.24,z+h,5.04,.071,.06,\'pil\')\n        for t in [-1,1]:m.cyl(12.091,4+.462*t,.262,.053,z+1.169,\'metal\')\n    for j in range(34):m.box(12.086,4,.55+.302*j,.089,1.02,.056,\'pil\')\n    for t in [-1,1]:\n        for u in [-1,1]:\n            for h in [-.42,.42]:\n                y=11.7*u+h\n                m.tube([(t*8.56,y,.049),(t*8.56,y,.915),(t*8.71,y,1.109),(t*9.07,y,1.109),(t*9.296,y,.974),(t*9.296,y,.245)],.054,\'wh\')\n    m.put(\'双层跳台 · 扶手与直梯\',c,X,bev=.028)\naquatics()\nlog(\'interiors\')\n\n\ndef reading():\n    X=77;c=study(\'11.5 ｜ 图书馆阅览区\',X,16,17.4,5,\'T473CFB83A7F1 · TB2E84CEB80B5\')\n    for i in range(4):\n        m=Mesh()\n        m.box(0,0,.008,3.49,.43,2.766,\'wal\')\n        for a in range(-1,3):m.box(-1.683+(a+1)*1.114,-.186,0,.066,.404,2.824,\'wood\')\n        for j in range(7):\n            z=.143+.433*j\n            m.box(0,-.211,z,3.49,.422,.059,\'honey\')\n            if j==6:break\n            for b in range(3):\n                x=-1.628+b*1.114\n                while x<-1.628+b*1.114+.99:\n                    w=rng.uniform(.038,.093);h=rng.uniform(.247,.365);d=rng.uniform(.17,.219)\n                    tone=rng.choice([\'book\',\'gl2\',\'line\',\'br2\',\'wal\',\'oak\',\'board\',\'pil\',\'dorm\',\'cream\',\'denim\'])\n                    m.box(x+w/2,-.21-d/2,z+.062,w-.003,d,h,tone)\n                    if rng.random()<.58:m.box(x+w/2,-.212-d,z+.071+h*.7,w-.004,.008,.017,\'gold\')\n                    x+=w\n        book=m.mesh(\'三联书柜 · \'+str(i))\n        for j in [-1,1]:\n            for q in [0,1]:\n                link(book,\'沿墙书柜\',c,X+j*(7.726-q*2.216),(i-1.5)*3.632,0,-j*pi*.5)\n            if i<2:link(book,\'后排书架\',c,X+j*4.57,(-1.771+i*3.632)+.664,0,-j*pi*.5)\n        if i!=2:link(book,\'阅读角\',c,X+(i-1.5)*3.906,8.401)\n    m=Mesh()\n    for j in range(4):window(m,3.78*(j-1.5),8.7,3.35,3.488,1.212,rect=True,cols=3,rows=1,k=\'sunpane\')\n    window(m,1.959,8.7,.01,3.096,2.899,rect=True,cols=2,rows=1,k=\'sage\')\n    m.put(\'入口与高窗\',c,X)\n    m=Mesh();m.box(0,0,.742,2.697,1.207,.084,\'honey\');m.box(0,0,.612,2.59,1.092,.14,\'oak\')\n    for s in [-1,1]:\n        for j in [-1,1]:m.box(s*1.206,.456*j,.021,.113,.11,.62,\'wood\')\n        for j in range(-1,2):\n            x=j*.821\n            m.box(x,.848*s,.442,.523,.481,.067,\'chair\');m.box(x,1.051*s,.715,.521,.087,.401,\'chair\')\n            for r in [-1,1]:\n                for t in [-1,1]:m.box(x+.214*r,(.84+t*.177)*s,.01,.047,.047,1.122 if t>0 else .439,\'wood\')\n    m.box(-.424,.15,.836,.309,.413,.038,\'book\');m.box(-.392,.17,.88,.263,.356,.015,\'pil\')\n    d=m.mesh(\'长桌与绿椅\')\n    for s in [-1,1]:\n        for j in [-1,0,1]:link(d,\'阅览桌\',c,X+s*1.778,3.672*j+.146,bev=.009)\n        for j in range(3):\n            m=Mesh();m.box(0,0,4.773,2.394,.424,.219,\'rim\');m.box(0,0,4.746,2.351,.368,.043,\'lamp\');m.put(\'长灯\',c,X+s*3.88,5.71*(j-1))\n            area(c,\'顶光\',(X+s*3.88,5.71*(j-1),4.62),(X+s*3.36,5.75*(j-1),.037),350,4.15,1.35)\n    area(c,\'门楣光\',(X,8.034,4.014),(X,-3.8,1),612,11,1.1,(.757,.91,1))\nreading()\n\ndef club():\n    X=93;c=study(\'11.6 ｜ 社团活动室\',X,6.3,5.4,3.26,\'T35255C74F1BA · T666923506296 · T869E361FF88C\',\'con\')\n    m=Mesh();window(m,0,0,1.062,3.5,1.77,rect=True,k=\'sunpane\',cols=6,rows=1)\n    for s in [-1,1]:\n        for i in range(6):m.cyl(s*(1.52+i*.078),-.251+.054*sin(i*1.36),.862,.063,2.176,\'honey\',10)\n    m.box(0,-.32,3,4.254,.21,.08,\'wal\')\n    m.put(\'活动室侧窗\',c,X-3.15,.3,0,pi/2)\n    m=Mesh()\n    for i in range(4):\n        y=-1.822+.575*i\n        m.box(2.846,y,0,.596,.561,2.418,\'ash\')\n        m.box(2.527,y,.07,.039,.507,2.263,\'cel\')\n        m.box(2.495,y-.128,1.12,.053,.047,.241,\'rim\')\n        for j in range(4):m.box(2.503,y,2.023+.06*j,.032,.31,.019,\'rim\')\n    m.box(-1.622,2.192,.794,2.47,.872,.083,\'wal\')\n    for s in [-1,1]:\n        m.box(-1.623+1.085*s,2.192,0,.219,.82,.799,\'wood\')\n        m.box(-1.654+s*.64,2.197,.891,.258,.328,.475,\'dark\')\n    # Desk fan on a wall bracket.\n    fx=-2.213;fy=2.366;fz=2.412\n    m.rod((fx,2.68,fz-.295),(fx,fy,fz-.25),.053,\'metal\')\n    m.rod((fx,fy,fz-.295),(fx,fy,fz),.044,\'metal\')\n    m.rod((fx,fy+.141,fz),(fx,fy-.152,fz),.095,\'metal\',18)\n    for j in range(4):\n        a=j*tau/4\n        m.rod((fx,fy,fz),(fx+.296*cos(a),fy,fz+.296*sin(a)),.026,\'gl2\',12,.092)\n    for r in [.113,.211,.292,.367]:\n        m.tube([(fx+r*cos(i*tau/40),fy-.147,fz+r*sin(i*tau/40)) for i in range(40)],.008,\'metal\',6,True)\n    for j in range(16):\n        a=j*tau/16;m.rod((fx,fy-.158,fz),(fx+.367*cos(a),fy-.146,fz+.367*sin(a)),.007,\'metal\',6)\n    m.box(-1.619,2.062,.848,.679,.519,.084,\'ash\')\n    m.box(-1.621,2.188,.942,.807,.529,.655,\'cel\');m.box(-1.621,1.913,1,.672,.039,.527,\'dark\')\n    m.box(-1.528,1.942,.883,.736,.273,.038,\'cream\')\n    m.box(.863,2.432,.885,2.189,.067,1.443,\'ash\');m.box(.863,2.395,.956,2.102,.022,1.316,\'wh\')\n    for i in range(7):\n        x=rng.uniform(.031,1.758);z=rng.uniform(1.172,2.15)\n        m.ball(x,2.35,z,.036,.024,.036,rng.choice([\'teal\',\'rose\',\'gold\']))\n        m.box(x,2.369-.001*i,z-.196,.17,.012,.205,\'cream\')\n    for s in [-1,1]:\n        m.box(.866+s*.947,2.428,.072,.047,.052,.895,\'metal\');m.box(.866+s*.947,2.428,.037,.126,.476,.074,\'metal\')\n    m.box(2.604,1.738,.019,.823,.636,.742,\'slate\');m.box(2.604,1.746,.813,1.022,.291,1.075,\'metal\');m.box(2.604,1.586,.871,.946,.04,.921,\'dark\')\n    m.box(.18,.11,.819,1.172,2.533,.071,\'bed\')\n    m.box(.132,.65,.891,.25,.318,.041,\'book\',.21)\n    m.box(.235,.579,.935,.274,.281,.014,\'cream\',-.04)\n    for s in [-1,1]:\n        for t in [-1,1]:\n            m.box(.18+s*.477,.11+t*1.145,.026,.062,.062,.795,\'metal\')\n        for j in range(-1,2):\n            x=.18+.91*s;y=.11+j*.86\n            m.cyl(x,y,.464,.272,.075,\'chair\',24)\n            for i in range(4):\n                a=tau*i/4;m.rod((x+.211*cos(a),y+.211*sin(a),.042),(x+.16*cos(a),y+.16*sin(a),.477),.017,\'metal\')\n    m.put(\'储物柜 · 显示器 · 白板与圆凳\',c,X,bev=.009)\n    area(c,\'窗光\',(X-2.76,.25,1.963),(X+1.9,.55,.31),193,2.409,1.313,(.793,.91,1))\n    area(c,\'顶灯\',(X,-.314,3.078),(X,.162,.169),119,2.82,1.17)\nclub()\n\n\ndef parlor():\n    X=105;c=study(\'11.7 ｜ 会客室\',X,8.5,10.6,4.211,\'T33072AF4DBF3 · TC17DF5268421 · TC2BAF99DDD62 · T64EAEF14465A\')\n    m=Mesh();window(m,-.9,5.3,.548,3.287,3.422,rect=True,k=\'sunpane\',cols=4,rows=4)\n    m.box(-.9,4.92,3.961,4.138,.194,.21,\'wal\')\n    for s in [-1,1]:\n        for j in range(12):\n            x=-.9+s*(1.29+.085*j)\n            m.tube([(x,4.879+.064*cos(j*2),4.051),(x+.13*s,4.806+.068*cos(j*2),3.343),(x+.31*s,4.83+.048*cos(j*2),2.272),(x+.33*s,4.847+.03*cos(j*2),1.895),(x+.155*s,4.816+.052*cos(j*2),.171)],.113,\'drape\',9)\n        m.box(-.9+2.021*s,4.831,1.933,1.024,.32,.117,\'gold\')\n        m.box(4.182*s,0,0,.146,10.6,1.041,\'wal\')\n        for z in [.041,.741,1.026]:m.box(4.111*s,0,z,.177,10.56,.073,\'wood\')\n        for j in range(8):m.box(4.081*s,(j-3.5)*1.34,.11,.078,.067,.683,\'oak\')\n        for j in range(4):\n            xx=3.741*s;yy=.76+(j-1.5)*1.741\n            m.box(xx,yy,0,.759,1.727,1.199,\'wood\')\n            for a in [-1,1]:\n                m.box(xx-.383*s,yy+a*.424,.066,.07,.822,1.016,\'wal\')\n                m.box(xx-.417*s,yy+a*.424,.137,.053,.684,.85,\'wood\')\n                m.ball(xx-.466*s,yy+a*.145,.682,.046,.043,.049,\'brass\')\n            m.box(xx,yy,1.172,.836,1.739,.102,\'wal\')\n        m.box(4.128*s,.379,2.269,.189,3.51,1.533,\'wal\')\n        m.box(4.009*s,.379,2.317,.061,3.41,1.421,\'brass\')\n        m.box(3.967*s,.379,2.389,.026,3.26,1.284,\'bed\')\n    \n    m.box(-.9,3.201,.089,3.02,1.219,.894,\'wal\');m.box(-.9,3.196,.994,3.202,1.32,.116,\'wood\')\n    m.box(-.9,4.116,.677,.871,.316,.855,\'drape\')\n    m.box(0,-.412,0,4.368,4.792,.022,\'drape\');m.box(0,-.412,.023,4.154,4.601,.016,\'honey\');m.box(0,-.412,.04,4.01,4.455,.012,\'drape\')\n    m.box(0,-.511,.481,1.741,.867,.095,\'wood\');m.box(0,-.511,.56,1.699,.825,.037,\'oak\')\n    for t in [-1,1]:\n        for a in [-1,1]:m.box(.758*a,-.511+.327*t,.047,.073,.073,.46,\'wal\')\n    for xx,yy,h in [(0,-.531,.59),(3.71,.678,1.282),(-3.71,-1.897,1.282)]:\n        m.lathe(xx,yy,[(.113,h),(.163,h+.216),(.104,h+.279),(.119,h+.34)],\'pil\')\n        for j in range(18):\n            a=j*2.4;r=rng.uniform(.092,.249);q=h+rng.uniform(.424,.665)\n            p=(xx+r*cos(a),yy+r*sin(a),q)\n            m.rod((xx,yy,h+.21),p,.014,\'chair\',6);m.ball(*p,.089,.081,.096,rng.choice([\'rose\',\'chair\',\'bed\',\'drape\']),8)\n    typ=bpy.data.curves.new(\'铭言排版\',\'FONT\')\n    typ.body=\'Eclipse first,\\nthe rest nowhere.\'\n    typ.align_x=\'CENTER\';typ.align_y=\'CENTER\';typ.size=.347;typ.extrude=.002;typ.space_line=1.24\n    typ.materials.append(mats[\'wal\'])\n    plaque=bpy.data.objects.new(\'铭言 · TC2BAF99DDD62\',typ);c.objects.link(plaque)\n    plaque.location=(X+3.948,.379,3.031)\n    plaque.rotation_euler=Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_euler()\n    m.put(\'双侧雕花矮柜 · 帘幔 · 书桌 · 茶几\',c,X,bev=.019)\n    m=Mesh()\n    m.box(0,0,.162,2.833,1.04,.347,\'wal\')\n    for i in range(-1,2):\n        m.box(i*.812,-.06,.472,.79,.831,.245,\'drape\')\n        m.box(i*.816,.349,.596,.846,.317,.703,\'drape\')\n        for u in (-1,1):m.ball(i*.812+.206*u,.176,.953,.029,.029,.029,\'rose\')\n    for a in [-1,1]:\n        m.box(1.312*a,0,.413,.262,1.08,.423,\'drape\')\n        m.rod((1.316*a,-.536,.874),(1.316*a,.475,.874),.162,\'drape\',24)\n    d=m.mesh(\'绒面长沙发\')\n    for t in (-1,1):link(d,\'对座沙发\',c,X,-.512+1.473*t,.053,0 if t>0 else pi,bev=.087)\n    area(c,\'窗光\',(X-.95,4.419,2.539),(X,-.752,.719),395,2.711,3.01,(1,.909,.959))\n    area(c,\'顶光\',(X-.927,-1.832,3.821),(X+.928,.042,1.06),253,2.963,2.174)\nparlor()\n\n\ndef gym():\n    X=130;c=study(\'11.8 ｜ 体育馆与舞台\',X,27.6,40.5,15.7,\'T709FE0524083 · T54E37AB5C402\')\n    m=Mesh()\n    for s in [-1,1]:\n        m.xz([(0,14.922),(s*13.8,10.787),(s*13.8,11.222),(0,15.362)],0,40.562,\'slate\')\n        m.box(12.686*s,0,4.817,2.316,40.45,.315,\'wood\')\n        m.box(11.58*s,0,6.295,.077,40.44,.078,\'metal\')\n        m.box(13.62*s,0,.055,.478,40.3,2.033,\'wood\')\n        for j in range(71):m.cyl(s*11.58,-19.981+j*.568,5.143,.034,1.159,\'metal\',6)\n        for j in range(9):\n            y=(j-4)*4.982\n            m.box(13.51*s,y,0,.559,.365,10.779,\'wal\')\n            m.rod((13.58*s,y,10.598),(0,y,14.797),.202,\'wal\',8)\n            for i in [1,2]:\n                x=4.657*i*s;z=14.426-abs(x)*.309\n                m.cyl(x,y,z-.537,.051,.667,\'metal\',10);m.box(x,y,z-.65,1.239,1.227,.14,\'metal\')\n                for t in [-1,1]:\n                    for u in [-1,1]:m.cyl(x+.321*t,y+.331*u,z-.827,.244,.222,\'lamp\',16)\n        for j in range(4):\n            area(c,\'体育馆投光灯\',(X+6*s,10*j-15,10.327),(X+4*s,10*j-15,0),1922,4.32,3.62,(1,.928,.842))\n        m.box(s*8.27,-1.34,.008,.082,26.8,.012,\'wh\')\n        m.box(0,-1.341+13.36*s,.007,16.54,.083,.012,\'wh\')\n        m.hoop(0,-1.341+8.06*s,.02,1.923,.04,\'wh\')\n        for t in [-1,1]:m.box(t*2.217,-1.34+10.71*s,.008,.084,5.302,.012,\'wh\')\n    m.hoop(0,-1.34,.02,2.116,.043,\'wh\')\n    m.box(0,-1.34,.007,16.555,.073,.013,\'wh\')\n    m.box(0,17.315,.02,23.522,5.831,1.072,\'wood\')\n    m.box(0,17.34,1.092,23.69,5.991,.119,\'honey\')\n    m.box(0,19.911,1.209,21.661,.192,5.195,\'wal\')\n    m.box(0,15.109,6.32,22.461,.792,.899,\'drape\')\n    for t in [-1,1]:\n        for j in range(17):m.cyl(t*(7.627+j*.22),15.051+.134*sin(j*1.151),1.217,.238,5.211,\'drape\',10)\n        for j in range(7):m.box(11.561*t,12.758+j*.247,0,1.81,.254,.173*(j+1),\'wood\')\n    for i in range(5):\n        window(m,4.256*(i-2),20.25,7.999,3.887,4.826-abs(i)*.658,1.19,k=\'sunpane\',cols=3,rows=3)\n    m.put(\'梁架与灯阵 · 挑台 · 舞台帷幕\',c,X)\n    m=Mesh()\n    for j in range(8):window(m,(j-3.5)*4.987,0,6.139,3.76,3.977,k=\'sunpane\',cols=4,rows=2)\n    d=m.mesh(\'体育馆高窗\')\n    for s in [-1,1]:link(d,\'采光带\',c,X+s*13.8,0,0,-s*pi/2)\ngym()\n\nsideGlyphs=[[[(153,590),(153,222),(396,222),(320,154),(232,92),(137,39),(41,-1),(55,-14),(69,-31),(82,-48),(93,-64),(191,-18),(288,42),(379,113),(459,191),(459,-80),(536,-80),(536,194),(617,115),(710,43),(809,-19),(909,-66),(920,-50),(934,-32),(948,-15),(962,-1),(865,38),(768,91),(678,153),(600,222),(859,222),(859,590),(536,590),(536,674),(940,674),(940,745),(536,745),(536,839),(459,839),(459,745),(66,745),(66,674),(459,674),(459,590)],[(226,379),(459,379),(459,282),(226,282)],[(536,379),(782,379),(782,282),(536,282)],[(226,530),(459,530),(459,435),(226,435)],[(536,530),(782,530),(782,435),(536,435)]],[[(379,585),(379,489),(166,489),(166,585)],[(379,642),(166,642),(166,730),(379,730)],[(838,585),(838,488),(615,488),(615,585)],[(838,642),(615,642),(615,730),(838,730)],[(878,793),(544,793),(544,425),(838,425),(838,23),(837,11),(832,3),(824,-1),(812,-2),(789,-3),(752,-3),(706,-3),(655,-1),(663,-19),(672,-40),(678,-61),(683,-79),(745,-78),(796,-76),(837,-72),(868,-65),(890,-53),(904,-35),(912,-10),(914,23),(914,793)],[(92,793),(92,-80),(166,-80),(166,426),(450,426),(450,793)]],[[(59,775),(59,702),(342,702),(342,557),(103,557),(103,-76),(175,-76),(175,-14),(827,-14),(827,-73),(902,-73),(902,557),(638,557),(638,702),(939,702),(939,775)],[(175,56),(175,488),(345,488),(345,442),(339,383),(316,323),(267,265),(184,212),(197,202),(212,189),(226,175),(236,162),(326,223),(381,293),(409,367),(416,440),(416,488),(563,488),(563,313),(567,268),(581,240),(609,225),(655,221),(675,221),(704,221),(734,221),(754,221),(781,224),(801,232),(816,249),(827,275),(827,56)],[(635,488),(827,488),(827,341),(813,346),(798,352),(785,358),(774,365),(771,325),(767,301),(758,291),(745,288),(728,288),(703,288),(679,288),(664,288),(649,289),(640,293),(636,301),(635,314)],[(416,557),(416,702),(563,702),(563,557)]],[[(379,585),(379,489),(166,489),(166,585)],[(379,642),(166,642),(166,730),(379,730)],[(838,585),(838,488),(615,488),(615,585)],[(838,642),(615,642),(615,730),(838,730)],[(878,793),(544,793),(544,425),(838,425),(838,23),(837,11),(832,3),(824,-1),(812,-2),(789,-3),(752,-3),(706,-3),(655,-1),(663,-19),(672,-40),(678,-61),(683,-79),(745,-78),(796,-76),(837,-72),(868,-65),(890,-53),(904,-35),(912,-10),(914,23),(914,793)],[(92,793),(92,-80),(166,-80),(166,426),(450,426),(450,793)]]]\ndef directions():\n    for i,(x,y,a,n) in enumerate([(175,24,pi/2,\'東門\'),(-273,7,-pi/2,\'西門\')]):\n        text=bpy.data.curves.new(n,\'CURVE\');text.dimensions=\'2D\';text.fill_mode=\'BOTH\';text.extrude=.008\n        for ig,cs in enumerate(sideGlyphs[i*2:i*2+2]):\n            for path in cs:\n                l=text.splines.new(\'POLY\');l.points.add(len(path)-1);l.use_cyclic_u=True\n                for pt,(u,v) in zip(l.points,path):pt.co=((u-500)*.000462,(.5-ig)*.681+(v-380)*.000462,0,1)\n        ob=bpy.data.objects.new(n,text);gate.objects.link(ob)\n        me=bpy.data.meshes.new_from_object(ob);me.materials.append(mats[\'letter\'])\n        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(text)\n        for t0 in [-1,1]:\n            o=link(me,n+\' · 铜牌 · 暂排 G04\',gate,x+sin(a)*.943,y+t0*7.6*sin(a),2.301)\n            o.rotation_euler=(pi/2,0,a)\ndirections()\nI.world=S.world\ndef icam(name,p,target,lens,shift=0):\n    o=cam(name,p,target,lens,shift);inside.objects.link(o);cams.objects.unlink(o)\n    return o\nI.camera=icam(\'21 · 连拱走廊\',(-.238,-13.78,1.51),(0,6.55,1.96),25,.027)\nicam(\'22 · 教室后排\',(10.91,-5.22,1.78),(13.194,3.13,1.308),24,.013)\nicam(\'23 · 寝室双床\',(24,-2.62,1.66),(24,1.329,1.17),21)\nicam(\'24 · 泳池出发台\',(49,-20.364,1.844),(49,4,4.81),19,.013)\nicam(\'25 · 跳台侧视\',(37.23,-14.716,2.99),(53.4,5.634,5.491),23)\nicam("26 · 图书馆阅览区",(77.42,-8.087,1.888),(77,3.31,1.439),23)\nicam("27 · 活动室门侧",(94.391,-2.437,1.824),(92.51,1.148,1.357),20)\nicam("28 · 会客区侧视",(101.671,-4.342,1.826),(105.45,1.284,1.347),25)\nicam("29 · 体育馆中线",(130,-13.831,1.88),(130,11.944,6.21),21,.022)\ndef extras():\n    global filled\n    def room(id,name,x,w,d,h,ref):\n        c=study(\'11.\'+str(id)+\' ｜ \'+name,x,w,d,h,ref)\n        m=Mesh()\n        for j in range(max(2,round(w/3.5))):\n            z=max(2,round(w/3.5))\n            window(m,(j-(z-1)*.5)*w/z,d/2,.96,w/z*.752,h-1.5,.397,k=\'sunpane\',cols=3)\n        m.box(0,-d/2+.09,.06,1.97,.2,2.875,\'wal\')\n        for s0 in [-1,1]:\n            m.box(.48*s0,-d/2+.23,.129,.891,.097,2.73,\'wood\')\n            m.box(.48*s0,-d/2+.29,1.33,.682,.07,1.248,\'gl2\')\n            m.ball(.18*s0,-d/2+.37,1.054,.048,.073,.048,\'brass\')\n        for i in [-1,1]:\n            for t0 in [-1,1]:\n                x0=w*.251*i;y0=d*.216*t0\n                m.box(x0,y0,h-.239,2.042,.491,.108,\'sill\')\n                m.box(x0,y0,h-.268,1.867,.399,.04,\'lamp\')\n                area(c,\'灯盘\',(x+x0,y0,h-.311),(x+x0,y0,0),w*d*1.53,3,1.8)\n        m.put(\'墙板与窗列 · \'+name,c,x)\n        return c,Mesh()\n    def desk(m,x,y,w,d,k=\'wood\',z=.746):\n        m.box(x,y,z,w,d,.079,k)\n        for i in [-1,1]:\n            for j in [-1,1]:m.box(x+i*(w/2-.091),y+j*(d/2-.094),0,.066,.067,z,\'wal\')\n    def seats(m,x,y,a):\n        u,v=cos(a),sin(a);m.box(x,y,.45,.483,.482,.085,\'honey\',a)\n        for i in [-1,1]:\n            for j in [-1,1]:m.box(x+u*i*.19-v*j*.19,y+u*j*.19+v*i*.19,0,.043,.044,.46 if i<0 else .935,\'wal\',a)\n        m.box(x+u*.19,y+v*.19,.678,.048,.474,.256,\'wood\',a)\n    def laptops(m,x,y):\n        m.box(x,y,.828,.49,.35,.024,\'metal\');m.box(x,y+.178,.839,.475,.048,.361,\'ash\');m.box(x,y+.152,.861,.422,.008,.296,\'gl2\')\n    x=165;c,m=room(9,\'食堂 · 圆桌与靠墙长桌\',x,15.85,26.4,5.29,\'T487192109B46 · TDBAC1B7E53A5\')\n    for i in [-1,1]:\n        for j in range(6):\n            y=-9.6+3.82*j;xx=i*2.037\n            m.cyl(xx,y,0,.14,.77,\'metal\');m.cyl(xx,y,.77,1.089,.089,\'honey\',48)\n            m.cyl(xx,y,.06,.505,.064,\'wal\')\n            for b in range(5):\n                a=b*tau/5;dx,dy=cos(a),sin(a)\n                seats(m,xx+dx*1.43,y+dy*1.43,a)\n                if (i+j+b)%3!=1:continue\n                X=xx+dx*.73;Y=y+dy*.73\n                m.box(X,Y,.86,.507,.366,.027,\'sill\',a)\n                m.cyl(X,Y,.897,.106,.081,\'wh\',16,.143)\n                m.cyl(X-.15,Y-.099,.886,.048,.143,\'at\',12)\n            desk(m,i*6.37,y,1.147,2.41,\'honey\')\n            for j1 in [-1,1]:\n                for j2 in [-1,1]:seats(m,i*6.37+j1*.84,y+j2*.611,0 if j1>0 else pi)\n            m.box(i*7.845,y,1.47,.082,1.42,.987,\'wood\')\n            m.box(i*7.795,y,1.563,.048,1.259,.808,\'sage\' if j%2 else \'chair\')\n    m.put(\'用餐区 · 12 组圆桌与靠窗座\',c,x)\n    x=187;c,m=room(10,\'学生会室\',x,10.5,11.3,4.52,\'T33072AF4DBF3 · 具体用途待核\')\n    m.box(0,0,.008,6.33,5.77,.038,\'drape\');m.box(0,0,.05,6.177,5.579,.017,\'honey\');m.box(0,0,.069,6.05,5.47,.018,\'drape\')\n    desk(m,0,3.64,3.59,1.395,\'wal\');m.box(0,3,.035,3.5,.12,.747,\'wood\');seats(m,0,4.672,pi/2)\n    desk(m,0,-.46,1.18,2.39,\'wood\',.493)\n    for s0 in [-1,1]:\n        m.box(1.88*s0,-.46,.124,1.152,3.82,.46,\'drape\');m.box(2.41*s0,-.46,.419,.25,3.86,.744,\'drape\')\n        for j in [-1,1]:m.box(1.918*s0,-.46+j*1.76,.47,1.087,.227,.388,\'drape\')\n        for j in range(3):m.box(1.8*s0,-.46+(j-1)*1.09,.558,.966,1.066,.156,\'drape\')\n        for j in range(18):m.cyl(4.19*s0+j*.05*s0,5.339,.04,.106,4.126,\'drape\',12)\n        for j in range(5):\n            u=(j-2)*1.999\n            m.box(4.75*s0,u,0,.813,1.945,1.36,\'wal\');m.box(4.293*s0,u,.25,.112,1.822,.92,\'wood\')\n            m.ball(4.227*s0,u,.919,.07,.074,.084,\'gold\')\n    m.put(\'会务桌 · 对坐软椅与木柜\',c,x,bev=.024)\n    x=204;c,m=room(11,\'训练员室\',x,10.48,11.74,4.31,\'T9AA0E0DCCF55 · 平面待核\')\n    for j in range(3):\n        for i in [-1,1]:\n            y=-3.54+j*3.29;u=2.331*i\n            desk(m,u,y,3.13,1.459,\'oak\');seats(m,u,y-1.02,-pi/2);laptops(m,u,y)\n            m.cyl(u+.83,y,.837,.097,.215,\'pil\',18);m.box(u-.98,y,.844,.631,.341,.062,\'book\')\n            m.box(u+.931,y,0,.798,1.14,.749,\'ash\')\n            for q in range(3):m.box(u+.931,y-.59,.087+.209*q,.721,.054,.168,\'sill\')\n    m.box(-5.12,.93,1.11,.182,4.83,2.06,\'board\');m.box(-4.98,.93,1.19,.081,4.699,1.9,\'wh\')\n    for j in range(19):m.box(-4.935,.93+2.24*sin(j*.69),1.338+(j%4)*.416,.026,.223,.304,\'panel\' if j%3 else \'sage\')\n    m.put(\'训练员工作台 · 电脑和排班板\',c,x)\n    x=228;c,m=room(12,\'舞蹈室\',x,20,12,5.02,\'T2B6DF9F0F9F2 · T8DB625386F7B\')\n    mat(\'mirror\',\'练习室镜面\',\'d7e6eb\',.048,.989)\n    for i in range(10):\n        m.box(-9+i*2,-5.946,.193,1.992,.123,4.483,\'mirror\')\n    for side in [-1,1]:\n        for h in [1.16,.827]:m.rod((9.55*side,-5.668,h),(9.55*side,5.659,h),.047,\'honey\',12)\n        for j in range(6):\n            yy=-5+2*j;m.cyl(9.55*side,yy,.011,.038,1.141,\'metal\');m.cyl(9.55*side,yy,.008,.111,.069,\'metal\')\n    for j in range(11):m.cyl(-9.5+j*1.9,-5.571,.011,.038,1.169,\'metal\')\n    m.rod((-9.77,-5.571,1.186),(9.77,-5.571,1.186),.062,\'honey\',14)\n    m.put(\'舞蹈室 · 拼镜与双层把杆\',c,x)\nextras()\nicam(\'30 · 食堂圆桌\',(165,-11.71,1.92),(165,4,1.784),22)\nicam(\'31 · 学生会室\',(185,-5.17,1.836),(188,2.2,1.59),22)\nicam(\'32 · 训练员室\',(200.44,-5.32,1.77),(204,2.52,1.416),23)\nicam(\'33 · 舞蹈室\',(219.45,5.44,1.586),(230,-2.19,1.963),23)\n# Transforms place linked copies of all room studies inside the correct envelopes.\n# Source scenes are kept intact for isolated studies.\ndef landing(parent):\n    c=coll(\'19.14 ｜ 教学翼 · 折返楼梯间\',parent,ref=\'T4CC79BD214EB · TF5C79FCEF7D0\',gap=\'G07 位置及层高待核\')\n    X,Y,Z=66,85.68,6.89\n    def put(m,n,b=0):return m.put(n,c,X,Y,Z,bev=b)\n    mat(\'tram\',\'楼梯 · 漆木\',\'67483e\',.29,.06,0,(\'noise\',\'483536\',15))\n    mat(\'tread\',\'踏面蜡层\',\'9f7661\',.23,.12,0,(\'noise\',\'715346\',5))\n    mat(\'flute\',\'线脚 · 铜褐\',\'936956\',.36,.28)\n    mat(\'mint\',\'水绿护墙\',\'94b8ac\',.47)\n    mat(\'milkglass\',\'楼梯窗光\',\'e8f9ff\',.37,0,3.65)\n    for j,g in enumerate([\'b87e4b\',\'e6b875\',\'d49d62\',\'f8d99a\',\'c88c5b\',\'d2ab72\',\'d69e63\']):\n        mat(\'oakP\'+str(j),\'星形拼花 · 柞木板\',g,.26,.084,0,(\'noise\',\'efc987\' if j!=3 else \'ffe8b2\',19))\n    m=Mesh();m.box(0,-2.8,-.182,5.744,5.6,.177,\'tram\')\n    m.box(0,-2.77,4.14,5.74,5.86,.227,\'cream\')\n    for h0 in [-2.52,2.52]:m.box(0,5.53,h0-.236,5.61,2.381,.236,\'tread\')\n    for s in [-1,1]:\n        m.box(s*2.903,.415,-3.07,.22,12.68,10.53,\'cream\')\n        m.box(s*2.77,-2.798,0,.078,5.59,1.034,\'mint\')\n        for i in range(6):m.box(s*2.721,-i*1.111,.076,.057,.073,.968,\'tram\')\n        for z,w,d,k in [(0,.156,.16,\'tram\'),(.152,.132,.032,\'flute\'),(.934,.128,.044,\'tram\'),(1.01,.196,.076,\'tram\'),(1.09,.157,.019,\'flute\'),(3.897,.166,.137,\'tram\'),(4.026,.247,.129,\'tram\')]:\n            m.box(s*2.791,-2.84,z,w*2,5.66,d,k)\n        for yy in [-4.154,-.23]:\n            m.box(s*2.686,yy,.035,.264,.291,3.959,\'tram\')\n            m.box(s*2.557,yy,.372,.038,.158,3.26,\'flute\')\n            m.box(s*2.54,yy,.41,.03,.099,3.18,\'cream\')\n    for z,d,w in [(3.899,.084,.4),(3.979,.125,.484),(4.095,.07,.561)]:\n        m.box(0,-.033,z,5.58,w,d,\'tram\')\n    m.box(0,6.72,-3.09,5.81,.212,10.55,\'cream\')\n    for bz in [-2.52,2.52]:\n        m.box(0,6.581,bz,5.66,.129,1.006,\'mint\')\n        for zz in [.061,.86,1.02]:m.box(0,6.493,bz+zz,5.634,.147,.073,\'tram\')\n        for x in [-1.851,-.654,.654,1.851]:\n            m.box(x,6.562,bz+1.107,1.03,.144,2.746,\'tram\')\n            m.box(x,6.477,bz+1.183,.91,.077,2.586,\'milkglass\')\n            m.box(x,6.437,bz+1.164,.051,.075,2.607,\'rim\')\n            for j in range(7):m.box(x,6.428,bz+1.169+.433*j,.972,.066,.043,\'rim\')\n            m.box(x,6.41,bz+1.05,1.164,.27,.092,\'sill\')\n            m.box(x-.586,6.481,bz+.043,.064,.067,.926,\'tram\')\n        area(c,\'梯间 · 高窗漫射\',(X,Y+6.191,Z+bz+2.41),(X,Y-.93,Z+.11),524,3.98,2.5,(1.,.926,.788))\n    put(m,\'半层平台 · 双层分格高窗与木框墙裙\',.009)\n    # Square parquet units with eight-pointed rosettes, thin oak ribbons and contrasting grains.\n    m=Mesh();rq=random.Random(37)\n    for a in range(6):\n        for b in range(6):\n            w=.933333;x=(a-2.5)*w;y=-(b+.5)*w\n            def tile(pts,k):\n                m.loft([[(x+u*w,y+v*w,z) for u,v in pts] for z in [-.007,.004]],\'oakP\'+str(k))\n            for j in range(8):\n                u=j*pi/4\n                def p(r,g=0):return (r*cos(u+g),r*sin(u+g))\n                def corner(t):\n                    ca=cos(u+t);sa=sin(u+t);k=.499/max(abs(ca),abs(sa));return ca*k,sa*k\n                for s in (-1,1):\n                    v=s*pi/8\n                    def panel(P,k):tile(P[::s],k)\n                    panel([(0,0),p(.345),p(.185,v)],rq.choice((0,2,4)) if s==1 else rq.choice((1,5,6)))\n                    panel([p(.185,v),p(.345),p(.397),p(.218,v)],3)\n                    panel([p(.218,v),p(.397),corner(0),corner(v)],rq.choice([1,6,0,2,4]))\n    put(m,\'柞木星纹拼花 · 36 组\')\n    m=Mesh();D=4.34;rise=2.52/D\n    def slant(x,w,y0,y1,z0,z1,d,k):\n        m.loft([[(x+a*w*.5,y,z+h) for a,h in [(-1,0),(-1,d),(1,d),(1,0)]] for y,z in [(y0,z0),(y1,z1)]],k)\n    for s,baseZ in [(-1,0),(1,0),(1,5.04)]:\n        top=baseZ-2.52*s\n        slant(s*1.414,2.73,0,D,baseZ-.255,top-.255,.255,\'cream\')\n        for j in range(14):\n            y=.31*j;z=baseZ-s*j*.18+(.18 if s<0 else 0)\n            m.box(s*1.416,y+.155,z-.225,2.697,.31,.198,\'tram\')\n            m.box(s*1.416,y+.155,z-.042,2.714,.349,.042,\'tread\')\n            m.box(s*1.416,y+(.009 if s<0 else .298),z-.015,2.676,.012,.016,\'brass\')\n        for edge in [.122,2.686]:\n            slant(s*edge,.177,0,D,baseZ-.263,top-.263,.348,\'tram\')\n            slant(s*edge,.196,0,D,baseZ+.063,top+.063,.045,\'flute\')\n        if baseZ>0:continue\n        slant(s*2.751,.088,0,D,baseZ,top,1.06,\'mint\')\n        for yy in [1.082,2.169,3.255,4.337]:m.box(s*2.698,yy,-s*rise*yy,.084,.079,1.04,\'tram\')\n        m.box(s*2.74,5.454,top,.073,2.24,1.042,\'mint\')\n        for edge in [.145,2.693]:\n            for z,t,w,k in [(.904,.123,.124,\'tram\'),(1.025,.057,.16,\'tread\'),(1.062,.052,.174,\'tram\')]:\n                slant(s*edge,w,0,D,z,z+top,t,k)\n            for j in range(22):\n                y=.181+j*.188;z=-s*rise*y\n                if edge<1:\n                    m.lathe(s*edge,y,[(.045,z+.042),(.045,z+.16),(.033,z+.19),(.036,z+.231),(.03,z+.311),(.046,z+.415),(.044,z+.481),(.025,z+.555),(.029,z+.793),(.041,z+.846),(.039,z+.935)],\'tram\',10)\n            if edge>1:m.box(s*edge,5.469,top+.931,.146,2.262,.151,\'tram\')\n        for yy,z in [(-.086,0),(4.334,top)]:\n            x=.165*s\n            for t,w,d,k in [(-.02,.288,.138,\'tram\'),(.115,.261,.062,\'tread\'),(.17,.223,.865,\'tram\'),(1.01,.256,.076,\'flute\'),(1.082,.279,.063,\'tram\'),(1.145,.248,.031,\'tread\')]:\n                m.box(x,yy,z+t,w,w,d,k)\n            for u in [-1,0,1]:m.box(x+.047*u,yy-.113,z+.371,.019,.012,.584,\'flute\')\n    def tray(x,y,z,w,d,sl):\n        for j,matkey in enumerate([\'tram\',\'tread\',\'cream\',\'plinth\',\'cream\']):\n            a=w*.5-.054*j;b=d*.5-.054*j;k=.385-.034*j\n            pts=[(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]\n            m.loft([[(x+u,y+v,z+dz+sl*v) for u,v in pts] for dz in [-.028-.021*j,-.021*j+.006]],matkey)\n    tray(0,-2.613,4.142,4.87,4.257,0)\n    tray(1.425,2.173,3.523,2.321,3.737,-rise)\n    put(m,\'实踏步 · 刨光木扶手、槽纹双柱和斜底藻井\',.006)\n    m=Mesh()\n    x=.42;y=4.81\n    m.cyl(x,y,1.735,.024,.562,\'metal\',12)\n    m.cyl(x,y,1.726,.115,.053,\'brass\')\n    for u in range(3):\n        t=u*tau/3;m.rod((x,y,1.74),(x+.348*cos(t),y+.348*sin(t),1.19),.012,\'metal\')\n    m.hoop(x,y,1.18,.351,.032,\'metal\')\n    m.lathe(x,y,[(.044,1.024),(.158,1.045),(.262,1.082),(.343,1.162),(.345,1.197)],\'lamp\',40)\n    put(m,\'吊杆搪瓷碗灯\')\n    area(c,\'楼梯 · 顶光\',(X,Y-1.5,Z+3.72),(X,Y+.03,Z+.09),225,3.54,2.97,(1,.883,.757))\n    area(c,\'梯侧 · 反照\',(X-2.57,Y+1.683,Z+4.385),(X+.61,Y-2.88,Z+.018),315,2.21,2.72,(1,.912,.744))\n    area(c,\'碗灯 · 下层\',(X+.42,Y+4.81,Z+1.0),(X+.41,Y+3.51,Z-1.406),97,.487,.49)\n\ndef install():\n    receiving=coll(\'19 ｜ 楼内空间 · 原位视角 21–33、40 G07\',gap=\'G07 用途、楼层及位置暂排\')\n    placements=[(0,66,65,6.738,0,1),(13,31,52.25,6.84,0,1),(24,30.28,-114,4.49,-pi/2,1),(49,-33,114.4,.137,pi/2,.964),(77,0,78,.17,0,1),(93,-217,25,.185,0,1),(105,-28,52.25,6.73,0,1),(130,101,-4.5,.147,0,.937),(165,-66,-5,.158,0,.965),(187,0,39.2,13.45,0,1),(204,-66,54,6.78,0,1),(228,-87,115,.183,0,1)]\n    for i,(offset,x,y,z,a,scale) in enumerate(placements):\n        sc=next(cc for cc in inside.children if cc.name.startswith(\'11.\'+str(i+1)+\' \'))\n        dest=coll(\'19.%02d ｜ \'%(i+1)+sc.name.split(\'｜\')[-1],receiving,gap=\'G07 位置暂定\')\n        matx=Matrix.Translation((x,y,z)) @ Matrix.Rotation(a,4,\'Z\') @ Matrix.Diagonal((scale,scale,scale,1)) @ Matrix.Translation((-offset,0,0))\n        dest[\'锚点\']=(float(x),float(y),float(z))\n        def put(o):\n            out=o.copy();dest.objects.link(out)\n            out.matrix_world=matx @ o.matrix_basis\n            out.name=\'原位 · \'+o.name if o.type!=\'CAMERA\' else o.name+\' · 原位\'\n            if o.type==\'CAMERA\':out[\'房间\']=dest.name\n        for ob in sc.objects:put(ob)\n        ids=([24,25] if i==3 else [i+21 if i<3 else i+22])\n        for cid in ids:put(next(o for o in I.objects if o.type==\'CAMERA\' and int(o.name[:2])==cid))\n    # Dining hall B repeats the layout of A, pending its own reference.\n    d=coll(\'19.13 ｜ 食堂 B · 同布局暂放\',receiving,gap=\'G07\')\n    for obj in next(cc for cc in receiving.children if cc.name.startswith(\'19.09\')).objects:\n        if obj.type==\'CAMERA\':continue\n        o=obj.copy();d.objects.link(o);o.location.x+=132.\n    landing(receiving)\ninstall()\nfield_cam=cam(\'06 · 训练场及教学楼群\',(143,579,319),(-20,250,0),26)\ndorm_cam=cam(\'07 · 宿舍街望向塔楼\',(0,-194,3.0),(0,-42,10),42)\npoolcam=cam(\'13 · 训练场看台方向\',(*frameXY(18,-44),2.4),(*frameXY(-17,-111),6.6),43)\ncam(\'18 · 总平面图\',(49,101,1066),(49,101,0),48,0,1220)\ncam(\'19 · 观众席细部\',(*frameXY(-72,-59),14),(*frameXY(-31,-111),6.74),31)\ncam(\'20 · 南部球场\',(-20,-275,182),(-20,-23,2),32)\ncam(\'39 · 野外舞台\',(106.568,57.868,1.212),(95.5,46.8,1.61),18,.028)\ncam(\'40 · 教学翼梯间\',(66,80.66,8.17),(66,88,8.18),21.5)\n\nS[\'整合\']=\'全校 03 场地、设施、宿舍与原位室内 / 4.10.3 中轴、昼夜与侧庭\'\nfor sc in [S,I]:\n sc.render.engine=\'CYCLES\';sc.cycles.samples=96;sc.cycles.use_denoising=True\n sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100\n sc.view_settings.view_transform=S.view_settings.view_transform;sc.view_settings.look=S.view_settings.look\nlog(\'ALL\',len(S.objects),len(bpy.data.meshes),len(bpy.data.materials))\ndef landscape411():\n    r=random.Random(4115)\n    m=Mesh()\n    for s in (-1,1):\n        for j in range(4):\n            yy=-114-j*29.5\n            for t in (-1,1):\n                tree(s*r.uniform(13.75,14.5),yy+t*r.uniform(6.56,8.41),r.uniform(.726,1.03),0)\n                for k in range(6):\n                    tree(s*r.uniform(11.51,12.16),yy+t*(3.75+k*1.61),r.uniform(.61,1.02),3)\n                for k in range(4):\n                    tree(s*(14.13+k*1.74),yy+t*r.uniform(3.38,3.91),r.uniform(.66,.94),3)\n                m.box(s*10.74,yy+t*7.94,.021,.21,10.58,.127,\'pil\')\n                m.box(s*15.93,yy+t*2.69,.021,10.3,.22,.104,\'pil\')\n            for t in (-1,1):\n                m.box(s*8.311,yy+t*9.81,.059,.254,.593,.008,\'metal\')\n                for a in range(12):m.box(s*8.311,yy+t*9.81+(a-5.5)*.047,.067,.241,.015,.006,\'zinc\')\n        for j in range(100):\n            m.box(s*8.34,-97.32-j*1.2,.021,.191,1.191,.049,\'sill\')\n            m.box(s*9.423,-97.32-j*1.2,.025,1.954,1.194,.037,\'con\')\n    m.put(\'411 · 宿舍街排水与草缘 G11\',res,bev=.004)\n    # Grass edging of the inside training track. Short blades only on the nearest two verges.\n    for j in range(3):\n        tuft=Mesh()\n        for i in range(710):\n            x0=r.uniform(-2.,2.);y0=r.uniform(-.865,.865)\n            for a in range(3):\n                x=x0+r.uniform(-.035,.035);y=y0+r.uniform(-.035,.035);h=r.uniform(.021,.061)\n                dx=r.uniform(-.036,.034);dy=r.uniform(-.027,.027);rad=r.uniform(.003,.009)\n                k=r.choice((\'mead\',\'field\',\'blade2\',\'blade3\'))\n                pts=tuft.verts([(x-rad,y,.0),(x+rad,y,.0),(x+dx*.24+rad*.59,y+dy*.48,h*.56),(x+dx,y+dy,h),(x+dx*.24-rad*.59,y+dy*.48,h*.56)])\n                tuft.face(pts,k)\n        mesh=tuft.mesh(\'411 · 草道修边\')\n        for x in range(-128+j*4,130,12):\n            for y in (-38.96,-62.18,-71.87):\n                u,v=frameXY(x,y);link(mesh,\'411 · 草缘\',sports,u,v,.031,TRACK)\nlandscape411()\n\ndef windbreak411():\n    u=random.Random(197).uniform\n    for side in [-1,1]:\n        for k in range(29):\n            x=-123+k*8.63\n            if side<0 and abs(x)<81:continue\n            tree(*frameXY(x+u(-1.3,1.3),side*u(108.2,111.4)),u(1.29,1.91),1)\n        for k in range(28):\n            a=(-.792+k*.084)\n            x=side*(130+u(108.,111.5)*cos(a));y=108*sin(a)\n            if (-265<frameXY(x,y)[0]<-225 and frameXY(x,y)[1]>348) or (side==1 and y<-57):continue\n            tree(*frameXY(x,y),u(1.36,1.95),1)\n        for k in range(12):\n            tree(side*68.8,-102.5-10.2*k,u(.98,1.58),1)\n        for k in range(8):\n            tree(side*(88+u(-1.9,1.9)),-70+k*5,u(.89,1.29),1)\nwindbreak411()\n\n','Campus03.py','exec'),school_context)
    def unify411(S):
        import bpy,math,random,collections
        from mathutils import Vector as V
        PANEL411='# 特雷森学院 4.11 全校  /  Blender 4.5 LTS 的会话内面板\n# 打开工程后，在脚本工作区运行一次，不安装插件。\nimport bpy\nCTRL44=\'环境 · 天气、时间与季节\'\nCAM44=[(975,\'侧庭\'),(981,\'树桩\'),(987,\'弧厅\'),(993,\'穿廊\'),(995,\'窗拱\'),(997,\'灰缝\'),(999,\'墙脚\'),(921,"执壶"),(931,"群像"),(941,"门楣"),(951,"铜钟"),(961,"连拱"),(971,"高窗"),(901,"雨巷"),(911,"雪灯"),(881,"池面"),(891,"环瀑"),(261,\'钟塔\'),(271,\'西望\'),(281,\'东望\'),(291,\'泉畔\'),(1,\'前庭\'),(11,\'林荫道\'),(21,\'正门\'),(31,\'拱廊\'),(41,\'喷泉\'),(51,\'门廊\'),(61,\'砖墙\'),(71,\'灰缝\'),(81,\'长凳\'),(91,\'石板\'),(201,\'树皮\'),(211,\'绿篱\'),(221,\'根颈\'),(231,\'花草\'),(241,\'仰望\'),(251,\'树影\')]\nHOURS44=[(375,\'晨光\'),(540,\'上午\'),(720,\'正午\'),(1050,\'金色\'),(1155,\'暮蓝\'),(1290,\'夜色\')]\nWEATHER44=[\n    (\'晴天\',.19,0.,0.,0.,0.),(\'阴天\',.97,0.,0.,0.,0.),(\'小雨\',.83,.63,.31,0.,0.),\n    (\'阵雨\',.93,.97,.97,0.,0.),(\'雨后\',.68,1.,0.,0.,0.),(\'初晴\',.31,.85,0.,0.,0.),\n    (\'初雪\',.76,.21,0.,.49,.22),(\'大雪\',.84,.06,0.,1.,.94),(\'雪霁\',.23,.11,0.,0.,.96)]\ndef marks44(s):return {m.frame:m for m in s.timeline_markers if m.camera}\ndef clock44(s):\n    t=s.objects[\'43.1 ｜ 实际时刻与天空\']\n    return t[\'小时\'],t[\'实际云量\'],t[\'湿度\']\n\nclass TOUR49_OT_change(bpy.types.Operator):\n    bl_idname=\'tour49.change\'\n    bl_label=\'切换取景及光照\'\n    bl_options={\'UNDO\'}\n    mode:bpy.props.StringProperty()\n    value:bpy.props.IntProperty()\n    def execute(self,context):\n        s=context.scene\n        o=s.objects.get(CTRL44)\n        mm=marks44(s)\n        if not o or 300 not in mm:return {\'CANCELLED\'}\n        f=s.frame_current\n        act=self.mode;v=self.value\n        h,c,w=clock44(s)\n        touring=1001<=f<=1576\n        if act==\'format\':\n            if not bpy.data.filepath:\n                self.report({\'WARNING\'},\'请先保存工程\')\n                return {\'CANCELLED\'}\n            import datetime,os\n            dest=bpy.path.abspath(\'//renders/\'+datetime.datetime.now().strftime(\'Tour49_%Y%m%d_%H%M%S_%f\'))\n            os.makedirs(dest,exist_ok=True)\n            if s.use_preview_range:a,b=s.frame_preview_start,s.frame_preview_end\n            else:a,b=1001,1576\n            s.frame_start=a;s.frame_end=b;s.frame_step=1\n            s.render.filepath=os.path.join(dest,\'Tracen_\')\n            s.render.resolution_x=1920;s.render.resolution_y=1080\n            s.render.resolution_percentage=50 if v==0 else 100\n            s.render.use_file_extension=True;s.render.fps=24;s.render.fps_base=1.\n            s.cycles.samples=12 if v==0 else 192;s.cycles.use_denoising=True\n            if v==0:\n                s.render.image_settings.file_format=\'FFMPEG\'\n                e=s.render.ffmpeg;e.format=\'MPEG4\';e.codec=\'H264\';e.constant_rate_factor=\'HIGH\';e.ffmpeg_preset=\'GOOD\'\n            else:\n                s.render.image_settings.file_format=\'PNG\'\n                s.render.image_settings.color_mode=\'RGB\';s.render.image_settings.color_depth=\'16\'\n            self.report({\'INFO\'},\'已设置帧 %d–%d。按 Ctrl + F12 渲染。\'%(a,b))\n            return {\'FINISHED\'}\n\n        if act==\'tour\':\n            if v==0:\n                a=1001;b=1576\n            else:\n                a=1001+(v-1)*96;b=a+95\n            s.use_preview_range=True;s.frame_preview_start=a;s.frame_preview_end=b\n            s.frame_set(a);context.view_layer.update()\n            if context.screen:\n                for area in context.screen.areas:\n                    if area.type==\'VIEW_3D\':\n                        a=area.spaces.active;a.camera=s.camera;a.region_3d.view_perspective=\'CAMERA\'\n            return {\'FINISHED\'}\n        if act==\'range\':\n            if s.use_preview_range:a,b=s.frame_preview_start,s.frame_preview_end\n            elif touring:a,b=1001,1576\n            else:a=b=s.frame_current\n            s.frame_start=a;s.frame_end=b\n            self.report({\'INFO\'},\'输出帧范围 %d – %d\'%(a,b))\n            return {\'FINISHED\'}\n        if act==\'roof\':\n            for g in bpy.data.collections:\n                if g.name.startswith((\'A ｜ 常规版\',\'B ｜ 雪景版\')):\n                    off=int(g.name.startswith(\'B\'))!=v\n                    g.hide_render=off;g.hide_viewport=off\n            context.view_layer.update()\n            return {\'FINISHED\'}\n        keep=touring and act in (\'season\',\'weather\',\'clock\')\n        if not keep and (act in (\'stop\',\'clock\',\'reset\') or f<300 or f>=881 or act in (\'start\',\'motion\')):\n            if f<300:\n                o[\'云量\']=c;o[\'雨后湿度\']=w\n                o[\'雨量\']=0.;o[\'飘雪\']=0.;o[\'积雪\']=0.\n            if f<300 or f>=881:\n                if not touring:mm[300].camera=s.camera\n                else:mm[300].camera=mm[[961,41,931,921,941,951][(f-1001)//96]].camera\n            o[\'时刻\']=min(24.,max(0.,h))\n            s.use_preview_range=False\n            f=300\n        if act==\'reset\':\n            o[\'路面雨膜\']=1.;o[\'楼内灯光\']=1.;o[\'分区夜灯\']=1.;o[\'时刻\']=19.68;o[\'云量\']=.79;o[\'雨后湿度\']=.97;o[\'灯光倍率\']=1.\n            o[\'雨量\']=.6;o[\'飘雪\']=0.;o[\'积雪\']=0.;o[\'水波\']=.68\n            o[\'植被湿度\']=0.;o[\'叶季\']=0;mm[300].camera=mm[291].camera\n        elif act==\'camera\' and v in mm:mm[300].camera=mm[v].camera\n        elif act==\'season\':o[\'叶季\']=v\n        elif act==\'clock\':o[\'时刻\']=v/60.\n        elif act==\'weather\':\n            _,o[\'云量\'],o[\'雨后湿度\'],o[\'雨量\'],o[\'飘雪\'],o[\'积雪\']=WEATHER44[v]\n            o[\'植被湿度\']=0.\n            if v>=6:o[\'叶季\']=2\n        elif act==\'start\':\n            s.use_preview_range=True;s.frame_preview_start=301;s.frame_preview_end=588\n            f=301+(round(h*12)%288)\n        elif act==\'motion\':\n            o[\'时刻\']=min(24.,max(0.,h))\n            s.use_preview_range=True;s.frame_preview_start=590;s.frame_preview_end=877\n            f=590+(f-590)%288\n        elif act!=\'stop\':return {\'CANCELLED\'}\n        o.update_tag()\n        if f>=300 and not keep:s.camera=mm[300].camera\n        s.frame_set(f);context.view_layer.update()\n        if context.screen:\n            for area in context.screen.areas:\n                if area.type==\'VIEW_3D\':\n                    if act in (\'camera\',\'reset\',\'stop\',\'start\',\'motion\'):\n                        a=area.spaces.active;a.camera=s.camera\n                        a.region_3d.view_perspective=\'CAMERA\'\n                    area.tag_redraw()\n        return {\'FINISHED\'}\n\nclass TOUR49_PT_panel(bpy.types.Panel):\n    bl_idname=\'TOUR49_PT_panel\'\n    bl_label=\'特雷森学院    /    4.11 全校\'\n    bl_space_type=\'VIEW_3D\'\n    bl_region_type=\'UI\'\n    bl_category=\'学院\'\n    @classmethod\n    def poll(cls,context):return context.scene.objects.get(CTRL44) is not None\n    def draw(self,context):\n        layout=self.layout;s=context.scene;o=s.objects[CTRL44];f=s.frame_current\n        h,c,w=clock44(s)\n        mins=round(h*60);mm=marks44(s)\n        def buttons(box,choices,mode,active,columns):\n            flow=box.grid_flow(row_major=True,columns=columns,even_columns=True,even_rows=True,align=True)\n            for v,t in choices:\n                op=flow.operator(\'tour49.change\',text=t,depress=v==active)\n                op.mode=mode;op.value=v\n        if 1601 in mm:\n            box=layout.box()\n            box.label(text=\'全校   /   \'+s.camera.name.split(\' · \')[-1] if s.camera else \'全校\',icon=\'WORLD\')\n            buttons(box,[(0,\'晴天\'),(1,\'阴天\'),(3,\'阵雨\'),(4,\'雨后\')],\'weather\',-1,4)\n            buttons(box,[(519,\'晨光\'),(879,\'午后\'),(1052,\'夕照\'),(1136,\'入夜\')],\'clock\',mins,4)\n            box.label(text=\'室外 · 分区\')\n            for start,end in [(1601,1616),(1621,1635)]:\n                if start==1621:box.label(text=\'楼内 · 原位\')\n                keys=[(i,mm[i].name) for i in range(start,end) if i in mm]\n                buttons(box,keys,\'camera\',next((i for i,n in keys if mm[i].camera==s.camera),-1),3)\n            for k in [\'分区夜灯\',\'楼内灯光\',\'路面雨膜\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n        if 975 in mm:\n            box=layout.box();box.label(text=\'侧庭 · G06 待核\',icon=\'BOOKMARKS\')\n            buttons(box,CAM44[:4],\'camera\',next((v for v,n in CAM44[:4] if mm[v].camera==s.camera),-1),4)\n            if 995 in mm and \'侧厅旧墙\' in o:\n                buttons(box,CAM44[4:7],\'camera\',next((v for v,n in CAM44[4:7] if mm[v].camera==s.camera),-1),3)\n                box.prop(o,\'["侧厅旧墙"]\',text=\'对照 · 显示 4.10 旧墙\',toggle=True)\n            if \'侧厅雨窗\' in o:\n                if 1000 in mm:\n                    buttons(box,[(1000,\'窗珠近摄\')],\'camera\',1000 if mm[1000].camera==s.camera else -1,1)\n                box.prop(o,\'["侧厅雨窗"]\',text=\'玻璃   原版 0   试片 1\',slider=True)\n            if \'草坪试片\' in o:\n                buttons(box,[(984,\'花与草穗\'),(985,\'路缘庭灯\')],\'camera\',next((v for v in (984,985) if v in mm and mm[v].camera==s.camera),-1),2)\n                box.prop(o,\'["草坪试片"]\',text=\'狗牙根草坪\',toggle=True)\n                row=box.row()\n                row.enabled=not bool(o[\'侧厅旧墙\'])\n                row.prop(o,\'["砖面细节"]\',text=\'砖面细节\',slider=True)\n            box.label(text=\'脚本工作区 → 02_补图与推定\')\n        if 1001 in mm:\n            box=layout.box()\n            box.operator(\'tour49.change\',text=\'漫游全片 · 24 秒\',icon=\'CAMERA_DATA\').mode=\'tour\'\n            buttons(box,enumerate([\'入廊\',\'前庭\',\'绕泉\',\'执壶\',\'门楣\',\'钟室\'],1),\'tour\',(f-1001)//96+1 if 1001<=f<=1576 else -1,3)\n            for k in [\'景深\',\'调色\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n            box.label(text=\'拍摄时可直接切换时刻和天气\')\n            box.label(text=\'设置输出 · 再按 Ctrl + F12\')\n            buttons(box,[(0,\'540p MP4\'),(1,\'1080p PNG\')],\'format\',-1,2)\n        if 951 in mm:\n            box=layout.box();box.label(text=\'建筑版本 · 屋顶\')\n            roof=next(g for g in bpy.data.collections if g.name.startswith(\'A ｜ 常规版\'))\n            buttons(box,[(0,\'直坡\'),(1,\'弧坡\')],\'roof\',int(roof.hide_render),2)\n        box=layout.box()\n        tag=\'自由调光\' if f==300 else (\'昼夜循环\' if 301<=f<590 else (\'气象循环\' if 590<=f<881 else \'取景预设\'))\n        if 1001<=f<=1576:tag=\'漫游 · %d / 6\'%((f-1001)//96+1)\n        box.label(text=\'%02d:%02d   ·   %s\'%(mins//60,mins%60,tag),icon=\'TIME\')\n        if f!=300:box.operator(\'tour49.change\',text=\'保留光照，转到自由调光\').mode=\'stop\'\n        if f==300 or f>=590:box.prop(o,\'["时刻"]\',text=\'太阳时\',slider=True)\n        buttons(box,HOURS44,\'clock\',mins,3)\n        box.operator(\'tour49.change\',text=\'启用 24 小时循环\',icon=\'PREVIEW_RANGE\').mode=\'start\'\n        box.operator(\'tour49.change\',text=\'固定时刻，循环天气\',icon=\'TIME\').mode=\'motion\'\n        if s.use_preview_range:box.label(text=\'按空格播放或暂停，拖动时间轴选时\')\n        box=layout.box();box.label(text=\'天气与庭灯\')\n        buttons(box,enumerate(row[0] for row in WEATHER44),\'weather\',-1,3)\n        if f>=300:\n            for k in [\'云量\',\'雨量\',\'雨后湿度\',\'飘雪\',\'积雪\',\'水波\']:box.prop(o,\'["\'+k+\'"]\',text=k,slider=True)\n        else:box.label(text=\'云量 %.0f%%    湿度 %.0f%%\'%(c*100,w*100))\n        if o[\'雨量\']>o[\'雨后湿度\'] and f>=300:box.label(text=\'雨量提高地面湿度至 %.0f%%\'%(100*w))\n        box.prop(o,\'["灯光倍率"]\',text=\'夜灯倍率\',slider=True)\n        box=layout.box();box.label(text=\'植被\')\n        buttons(box,enumerate([\'夏叶\',\'秋色\',\'冬枝\',\'春花\']),\'season\',o[\'叶季\'],4)\n        box.prop(o,\'["植被湿度"]\',text=\'附加湿度\',slider=True)\n        box=layout.box();box.label(text=\'取景\')\n        pos=next((v for v,name in CAM44 if v in mm and mm[v].camera==s.camera),-1)\n        buttons(box,[(a,b) for a,b in CAM44[7:] if a in mm],\'camera\',pos,4)\n        layout.operator(\'tour49.change\',text=\'恢复泉畔夜雨\',icon=\'LOOP_BACK\').mode=\'reset\'\n        layout.label(text=\'F12 渲染当前画面\')\ndef register():\n    for cl in [TOUR49_OT_change,TOUR49_PT_panel]:\n        prev=getattr(bpy.types,cl.__name__,None)\n        if prev is not None:bpy.utils.unregister_class(prev)\n        bpy.utils.register_class(cl)\ndef unregister():\n    for cl in [TOUR49_PT_panel,TOUR49_OT_change]:\n        if getattr(bpy.types,cl.__name__,None):bpy.utils.unregister_class(cl)\nif __name__==\'__main__\':register()\n'
        NOTES411='特雷森学院   /   4.11   全校光影与材质\nBlender 4.5 LTS    ·    Cycles    ·    可离线使用\n\n打开 Tracen-Campus-411.blend 后按 F12 看宿舍街。实体视图不显示最终材质，首次渲染需建立缓存。\n用“脚本”工作区的文本编辑器打开内置的 01_Campus_Control.py，在编辑器里按 Alt + P 运行。回到“布局”，鼠标放在 3D 视图按 N，选“学院”。这个面板只在当前会话生效。\n上方选室外或楼内地点，再选天气和时间，按 F12。下方保留主轴、侧庭、季节、积雪、镜头和钟塔选项。使用手动参数时选第 300 帧。雨后模拟地面湿润，阵雨还会显示局部降雨。切换回晴天后若仍为冬枝，请将植被切至夏叶。\n不运行面板也能用时间轴。输入 1601–1615 看各区，1621–1634 看室内。直接手动设帧时，调整环境控制对象上的属性。1001–1576 为此前的主轴运镜，未改为全校动画。\n\n4.11 继承 03 全校总图和 4.10.3 主轴、侧庭。02 直坡与弧坡仍可切换。沿用相对尺寸，尚未用漫画面积换算。独立样间与原位房间共享数据，修改前如需独立编辑请另存并单用户化。\n4K 狗牙根用于草坪色彩与细节，近景草叶保留在侧庭。窑烧表面使用 Bricks016 的提取纹理。未加载清单中的外部树模型。\n分区夜灯控制街区与场馆新增灯。楼内灯光控制室内人工照明。路面雨膜控制地面积水亮度。主轴照明沿用原来的夜灯倍率。\n默认 1920 × 1080、96 采样、降噪。先试渲染可把输出缩放降至 50%，采样设 12–24。显存不足可用 CPU。静态检查时无需渲染序列。\n天气和时间控制器在第 300 帧工作。面板只提供操作入口，无需打开自动运行 Python 脚本。\n\nG11   暂定与补图\n• 宿舍道参考 TE2A94077B445、TCE3371FC3825，楼前树、矮篱和收边按画面补设。需要路面近照、楼间横路和入户灯近照。\n• 看台依据 TDE83E0439DB9、TA3A3D2B9AB2A。夜灯位置、看台反射和灯具色温是灯光设计。需要有盖席底部清晰夜景。\n• 室内窗光为模拟日光，窗玻璃与灯光按时刻联动。需要教室、图书馆及泳馆从日间到夜间的同机位画面。\n• 雨膜、积雪、室外材质的反射与颜色根据背景图推定。雨雪粒子覆盖主轴、侧庭、宿舍中路、运动场局部、场南路、乐亭前场及东西门附近路段，未做全校粒子碰撞。\n• 附属建筑位置、实际尺寸、屋顶细部与室内动线沿用旧版推定。楼内为原位房间，尚未打通全部楼层。未新增手游大厅。\n\nG09   远山和林线在高空机位逐渐淡出。场地外围补种的林带仅作景观推定，校外街区未详建。\n'
        ctrl=S.objects['环境 · 天气、时间与季节']
        w=S.objects['43.1 ｜ 实际时刻与天空'];t=S.objects['43.3 ｜ 光照权重'];c=S.objects['43.4 ｜ 天气与暮光权重']
        for tag,txt in [('路面雨膜','雨后路面和石材积水反光'),('楼内灯光','室内人工灯。外窗入光跟随天色'),('分区夜灯','训练区、宿舍、附属区和道路照明')]:
            ctrl[tag]=1.;ctrl.id_properties_ui(tag).update(min=0.,max=1.6,default=1.,precision=2,description=txt)
        defs={'a':(t,'明昼'),'g':(t,'云层漫射率'),'j':(t,'启灯率'),'n':(t,'夜晚'),'m':(c,'夜灯'),'f':(c,'红霞'),'t':(t,'暖霞'),'w':(w,'湿度'),'s':(ctrl,'叶季'),'l':(ctrl,'楼内灯光'),'b':(ctrl,'分区夜灯'),'v':(ctrl,'路面雨膜')}
        def drv(ob,key,expr,keys,idx=-1):
            d=ob.driver_add(key,idx).driver;d.type='SCRIPTED'
            for k in keys:
                x=d.variables.new();x.name=k;x.type='SINGLE_PROP';u,tag=defs[k];x.targets[0].id=u;x.targets[0].data_path='["'+tag+'"]'
            d.expression=expr
        rooms=list(next(ch for ch in S.collection.children if ch.name.startswith('19 ｜')).all_objects)
        for sc in bpy.data.scenes:
            if sc!=S:rooms.extend(sc.objects)
        inmesh={o.data for o in rooms if o.type in ('MESH','FONT')}
        indoor={}
        for geo in sorted(inmesh,key=lambda o:o.name):
            for i,m in enumerate(geo.materials):
                if not m:continue
                if m not in indoor:
                    im=m.copy();indoor[m]=im;im.name='R411 · '+m.name
                    im.use_nodes=True;nt=im.node_tree;nt.animation_data_clear();nt.nodes.clear()
                    p=nt.nodes.new('ShaderNodeBsdfPrincipled');p.location=(260,0)
                    out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(605,0);nt.links.new(p.outputs[0],out.inputs[0])
                    p.inputs['Base Color'].default_value=m.diffuse_color
                geo.materials[i]=indoor[m]
        def cat(k):
            if k.startswith('clay') or k in ('br2','brick','redstone'):return '陶砖'
            if k in {'sill','pil','wh','rim','ash','slate','sand','lightstone','panel','inter','cream','soffit','dorm','plinth','line','cel','mint','sage','board'}:return '灰泥与线脚'
            if k in {'tile','teal','rose','zinc','blue','light','portico','wing','deck','forest'}:return '立缝屋面与钢构'
            if k in {'road','con','lane','asphalt','walk','pave','patio'}:return '路面'
            if k in {'field','mead','turf','stripe2'}:return '修剪草坪'
            if k in {'dirt','sandy','cork','sport','stripe','cool','stands'}:return '训练场与看台'
            if k in {'glass','at','gl2','sunpane','mirror','milkglass'}:return '玻璃'
            if k in {'wood','oak','wal','honey','flute','tram','tread','floor'} or k.startswith('oakP'):return '木蜡与木纹'
            if k in {'bronze','gold','brass','metal','rail','argent','letter','medic'}:return '金属'
            if k in {'book','denim','chair','drape','bedding','bed'}:return '织物与纸张'
            if k in {'aquablue','pool','water','rill'}:return '泳池'
            return '室内配件'
        def rgb(v):
            if type(v) in (float,int):return (v,v,v,1)
            return (*v,1) if len(v)==3 else tuple(v)
        def shade(mat,k,isroom=False):
            nt=mat.node_tree;typ=cat(k)
            if isroom and k in {'turf','mead','field'}:typ='织物与纸张'
            if not isroom and typ in ('室内配件','织物与纸张','泳池'):return
            if not nt:return
            p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if not p:return
            out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
            pin=p.inputs;mat['4.11']=('室内 / ' if isroom else '室外 / ')+typ
            frame=nt.nodes.new('NodeFrame');frame.label='4.11    /    '+mat['4.11'];frame.use_custom_color=True;frame.color=(.12,.23,.24) if not isroom else (.27,.18,.09)
            x0,y0=p.location;frame.location=(x0-3210,min([n.location.y-n.height for n in nt.nodes if n!=frame]+[y0])-470)
            levels={};slots=collections.Counter()
            def nd(typ,label,seq=(),col=None):
                i=1+max([levels.get(v.node,0) for v in seq if isinstance(v,bpy.types.NodeSocket)]+[-1]) if col==None else col
                ob=nt.nodes.new('ShaderNode'+typ);ob.parent=frame;ob.location=(i*231,-slots[i]*382);slots[i]+=1;levels[ob]=i
                ob.name='411 · '+label;ob.label=label;return ob
            def setv(sock,val):
                if isinstance(val,bpy.types.NodeSocket):nt.links.new(val,sock)
                else:sock.default_value=rgb(val) if sock.type=='RGBA' else val
            def prev(sock):return sock.links[0].from_socket if sock.is_linked else sock.default_value
            def value(tag,expr,keys):
                r=nd('Value',tag).outputs[0];drv(r,'default_value',expr,keys);return r
            def mix(title,f,lo,hi,blend='MIX'):
                q=nd('MixRGB',title,[f,lo,hi]);q.blend_type=blend
                for i,e in enumerate((f,lo,hi)):setv(q.inputs[i],e)
                return q.outputs[0]
            def op(tag,mode,*seq):
                n=nd('Math',tag,seq);n.operation=mode
                for i,e in enumerate(seq):setv(n.inputs[i],e)
                return n.outputs[0]
            pos=nd('NewGeometry','坐标 · 场地同尺度').outputs['Position']
            def zoom(point,scale):
                n=nd('VectorMath','纹理方向',[point]);n.operation='MULTIPLY';setv(n.inputs[0],point);setv(n.inputs[1],scale);return n.outputs[0]
            def noise(tag,scale,point=pos,detail=3.):
                n=nd('TexNoise',tag,[point]);setv(n.inputs['Vector'],point)
                n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.61
                return n.outputs[0]
            def walls(scale,im):
                n=nd('SeparateXYZ','立面投影',[pos]);setv(n.inputs[0],pos);x,y,z=n.outputs
                u=op('转角连续','ADD',x,y)
                vec=nd('CombineXYZ','竖向排布',[u,z]);setv(vec.inputs[0],u);setv(vec.inputs[1],z)
                uv=zoom(vec.outputs[0],(scale,scale,1.))
                tex=nd('TexImage','压制陶土' if im.name.startswith('Kiln') else '下滑水珠',[uv]);tex.image=im;tex.extension='REPEAT';setv(tex.inputs[0],uv)
                return tex.outputs[0]
            def ramp(title,fac,amin,amax,lo,hi):
                n=nd('ValToRGB',title,[fac]);setv(n.inputs[0],fac);a,b=n.color_ramp.elements
                a.color=rgb(lo);b.color=rgb(hi);a.position=amin;b.position=amax
                return n.outputs[0]
            def bump(title,h,amt,dist):
                n=nd('Bump',title,[h,amt]);setv(n.inputs['Height'],h);setv(n.inputs['Strength'],amt);setv(n.inputs['Distance'],dist)
                if pin['Normal'].is_linked:setv(n.inputs['Normal'],prev(pin['Normal']))
                setv(pin['Normal'],n.outputs[0])
            def setp(name,val):setv(pin[name],val)
            base=prev(pin['Base Color'])
            if not isinstance(base,bpy.types.NodeSocket):base=tuple(base)
            wet=None if isroom else value('表面受水','w','w')
            rough=.57;shine=.0;deep=.0;dist=.0012;power=.17;tex=None;gloss=.24
            if typ=='玻璃':
                if isroom:
                    if k in ('sunpane','milkglass','glass','gl2','at'):
                        tint=mix('黄昏入光',value('残照','f','f'),(.62,.79,1.),(1.,.52,.207))
                        base=mix('夜窗',value('蓝调','j','j'),tint,(.028,.065,.142))
                        setp('Emission Color',base);setp('Emission Strength',value('天空亮度','0.20+1.65*a+1.13*t-0.49*a*g','atg'))
                        rough=.245;shine=.26
                    else:rough=.046;setp('Metallic',.98)
                else:
                    h=walls(.39,next(im for im in bpy.data.images if im.name.startswith('RainStreaked') and 'Height' in im.name))
                    bump('水滴折光',h,op('窗上水量','MULTIPLY',wet,.52),.0028)
                    rough=mix('湿窗散射',wet,.224,mix('雨道',h,.103,.242));shine=mix('清漆水层',wet,.135,.71);gloss=.078
                    base=mix('蓝灰外窗',.32,base,(.42,.6,.74),'MULTIPLY')
            elif typ=='木蜡与木纹':
                coord=zoom(pos,(1.45,20.4,24.5));tex=noise('木材纤维',2.45,coord,3.0)
                if k=='floor':
                    pl=nd('TexBrick','企口木地板',[pos]);setv(pl.inputs[0],pos)
                    for i,v in enumerate([(.57,.31,.125),(.312,.138,.045),(.094,.043,.022),1.,.003,.003,0.,1.46,.142],1):setv(pl.inputs[i],v)
                    base=pl.outputs[0];bump('板缝',pl.outputs[1],.17,.0016)
                base=mix('木纹透色',.89,base,ramp('温润橡木',tex,.254,.735,(.39,.28,.21),(1.07,1.01,.89)),'MULTIPLY')
                dist=.0014;power=.19;rough=.368;shine=.174;deep=.18
            elif typ=='陶砖':
                kiln=walls(.495,bpy.data.images['Kiln016.png'])
                sep=nd('SeparateColor','亮度、起伏、粗糙度',[kiln]);setv(sep.inputs[0],kiln)
                br,tex,matte=sep.outputs
                base=mix('窑烧层次',.59,base,ramp('干燥纹路',br,.19,.79,(.50,.411,.336),(1.24,1.18,1.11)),'MULTIPLY')
                rough=mix('烧结纹理',matte,.54,.88);dist=.0042;power=.25;deep=.26
            elif typ=='路面':
                stone=k in ('con','lane','walk','pave','patio')
                tex=noise('细砂骨料',88. if stone else 61.)
                base=mix('石材云斑',.78,base,ramp('冷暖与深浅',noise('浸润底色',.784),.21,.82,(.54,.56,.57),(1.04,1.01,.94)),'MULTIPLY')
                if not isroom:
                    wet=value('雨膜调节','min(1,v*w)','vw')
                    film=ramp('低处积水',noise('地势变化',.41),.385,.602,.21,1.)
                    film=op('水层深度','MULTIPLY',op('饱和阈值','MULTIPLY',wet,wet),film)
                    rough=mix('湿地粗糙度',film,.722,.115);shine=mix('镜面水膜',film,.0,.745);gloss=mix('水膜散射',film,.464,.11)
                    power=mix('水面压平',film,.255,.048)
                dist=.0031;deep=.39
            elif typ=='修剪草坪':
                tex=noise('底草',26.5)
                n=nd('VectorMath','顺跑道长轴斜向八度',[pos]);n.operation='DOT_PRODUCT';setv(n.inputs[0],pos);setv(n.inputs[1],(.990268,-.139173,0.))
                pat=op('草带宽度','MULTIPLY',n.outputs[1],.665 if k=='turf' else .29)
                band=op('顺逆光交替','SINE',pat)
                level=op('刈割散射','MULTIPLY_ADD',band,.069,.922)
                blades=nd('TexImage','狗牙根草坪 · 4K',[pos],2);blades.image=bpy.data.images['grass_bermuda_01_diff_4k.jpg'];setv(blades.inputs[0],zoom(pos,(.38,.38,1)))
                base=mix('新叶与老叶',.39,base,ramp('草地色调',blades.outputs[0],.023,.316,(.05,.185,.033),(.406,.674,.093)))
                base=mix('修剪方向',1.,base,level,'MULTIPLY')
                if not isroom:base=mix('冷季枯黄',value('草色','0.51 if s==2 else (0.28 if s==1 else 0.0)','s'),base,(.364,.289,.089))
                rough=.778;dist=.014;power=.35;deep=.23;setp('Sheen Weight',.095)
            elif typ=='训练场与看台':
                granular=k in ('dirt','sandy','cork','sport')
                tex=noise('石英砂和橡胶粒',62. if granular else 124.)
                base=mix('磨耗与压实',.8,base,ramp('颗粒团簇',noise('沉积',1.7),.22,.78,(.48,.46,.45),(1.18,1.15,1.07)),'MULTIPLY')
                if k in ('stripe','cool','stands'):base=mix('褪蓝',.26,base,(.273,.407,.53))
                dist=.008 if granular else .0016;power=.31;rough=.754 if granular else .471;deep=.39 if granular else .19
            elif typ=='金属':
                tex=noise('细拉丝',177.,zoom(pos,(.2,.26,1.)))
                rough=.304;power=.09;dist=.00063;shine=.11;setp('Metallic',.72 if k not in ('medic','metal','rail') else .36)
            elif typ=='立缝屋面与钢构':
                tex=noise('烤漆',79.);rough=.41;shine=.12;deep=.15;power=.108;setp('Metallic',.24)
                base=mix('屋面压色',.44,base,(.59,.62,.68),'MULTIPLY')
            elif typ=='织物与纸张':
                tex=noise('织物纤维',185.);power=.26;rough=.69;setp('Sheen Weight',.24 if k!='book' else .03)
                base=mix('织物深色',.39,base,(.52,.61,.677),'MULTIPLY')
            elif typ=='泳池':
                if k=='pool':
                    pl=nd('TexBrick','釉面缝线',[pos]);setv(pl.inputs[0],pos);pl.offset=0.
                    for i,v in enumerate([(.434,.706,.772),(.59,.84,.916),(.176,.32,.35),1.,.0026,.001,0.,.224,.224],1):setv(pl.inputs[i],v)
                    base=pl.outputs[0];tex=pl.outputs[1];rough=.276;shine=.41
                else:
                    tex=noise('涟漪',1.96,zoom(pos,(1.,2.1,1.)));dist=.031;power=.42;rough=.11;shine=.67;gloss=.049;setp('IOR',1.333)
                    base=mix('池水',tex,(.018,.253,.428),(.115,.78,.928))
            elif typ=='灰泥与线脚':
                tex=noise('石灰与砂眼',83.);rough=.635;deep=.142
                base=mix('粉化与日晒',.71,base,ramp('墙面色阶',noise('石粉',.84),.21,.79,(.727,.69,.63),(1.016,1.026,1.027)),'MULTIPLY')
                if k in ('sage','mint','board'):rough=.484;shine=.073
            elif k=='lamp':
                setp('Emission Color',(1.,.838,.63));setp('Emission Strength',value('灯管','(1.56+1.38*j+0.71*g)*l','jgl'))
            if tex is not None:
                bump('近景凹凸',tex,power,dist)
                base=mix('微观斑驳',.57 if typ in ('路面','训练场与看台','修剪草坪') else .257,base,ramp('细节',tex,.282,.74,.664,1.229),'MULTIPLY')
            if not isroom and typ not in ('玻璃','路面'):
                wetrough=.456 if typ in ('修剪草坪','陶砖') or k in ('dirt','sandy') else .224
                rough=mix('湿润反射',wet,rough,wetrough);shine=mix('雨后表层',wet,shine,.123 if wetrough>.4 else .42);gloss=.145
            if not isroom and deep:base=mix('水分压暗',op('吸水率','MULTIPLY',wet,deep),base,.083,'MULTIPLY')
            setp('Base Color',base);setp('Roughness',rough);setp('Coat Weight',shine);setp('Coat Roughness',gloss)
            if typ=='路面' and pin['Normal'].is_linked:setp('Coat Normal',prev(pin['Normal']))
            if not isroom and typ!='玻璃' and not any(n.type=='GROUP' and '覆雪' in n.label for n in nt.nodes) and out and out.inputs[0].is_linked:
                pre=prev(out.inputs[0]);ng=nt.nodes.new('ShaderNodeGroup');ng.node_tree=bpy.data.node_groups['44 · 留雪与清扫痕迹']
                ng.label='覆雪 · '+k;ng.location=out.location.copy();out.location.x+=265;ng.inputs[1].default_value=float(typ=='路面');ng.inputs[2].default_value=1.06
                setv(ng.inputs[0],pre);setv(out.inputs[0],ng.outputs[0])
        for original,im in indoor.items():shade(im,original.name.split()[0],True)
        for mat in list(bpy.data.materials):
            if mat.users and mat not in indoor.values():shade(mat,mat.name.split()[0])
        print('SURFACES',len(indoor),len([m for m in bpy.data.materials if '4.11' in m]),flush=True)

        lights={o.data for o in rooms if o.type=='LIGHT'}
        for light in lights:
            sunlight=light.name.startswith(('窗光','侧向天光','天窗','梯间 · 高窗','门楣光','梯侧'))
            watts=round(light.energy,3)
            if sunlight:
                drv(light,'energy',str(watts)+'*(0.040+(.91*a+.57*t)*(1-.38*g))','atg')
                for i,expr in enumerate(['.825+.13*a+.175*f-.42*j','.868+.094*a-.225*f-.28*j','1.-.59*f']):
                    drv(light,'color',expr,'afj',i)
            else:
                drv(light,'energy',str(watts)+'*l*(.405+.236*g+.43*j)','lgj')
                light.color=(1.,.852,.675)
                drv(light,'color','.82-.163*j','j',1);drv(light,'color','.69-.301*j','j',2)
        lb=bpy.data.collections.new('21 ｜ 4.11 · 分区照明与天气');S.collection.children.link(lb)
        def lightat(label,p,energy,tone=(1.,.63,.315),aim=None,width=.41):
            d=bpy.data.lights.new('411 · '+label,'AREA' if aim else 'POINT');d.color=tone
            if aim:d.shape='DISK';d.size=width
            else:d.shadow_soft_size=width
            drv(d,'energy',str(energy)+'*m*b','mb')
            L=bpy.data.objects.new(d.name,d);lb.objects.link(L);L.location=p
            if aim:L.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler()
            return L
        for o in list(S.objects):
            if o.name.startswith('场南线 · 步道灯'):lightat('场南线',o.location+V((0,0,4.04)),140,aim=o.location+V((0,0,.12)),width=.51)
            if o.name.startswith('巴士站 ') and o.type=='MESH':
                lightat('候车亭',o.location+V((0,0,2.48)),91,(1.,.799,.534),o.location,2.67)
        def track(x,y,z):return (-20+.990268*x+.139173*y,273-.139173*x+.990268*y,z)
        for i in range(-2,3):
            u=-22+i*8.45
            lightat('有盖席 · 挑檐',track(u,-112,10.5),1180,(.74,.873,1),track(u,-99,0),4.73)
            lightat('看台 · 顶光',track(u,-116,10.76),355,(1.,.829,.564),track(u,-115,5.7),2.81)
        for x,y in ((-244,355),(282,355),(287,287),(-273,7),(175,24),(-191,7),(-122,111),(120,100)):
            lightat('出入口漫射',(x,y-4,5.61),631,(1.,.764,.48),(x,y,1.4),4.84)
        for i in (-1,1):
            for j in range(4):
                y=-114-29.5*j
                lightat('门廊洗墙',(i*15.48,y,4.15),402,(1.,.631,.337),(i*20.1,y,1.31),3.9)
                lightat('楼间横路',(i*30.2,y+14.68,4.5),242,(1.,.723,.506),(i*30.2,y+14.68,0),1.8)
        for j in (-1,0,1):
            x=95.5+j*2.3;y=46.8-j*2.3
            lightat('乐亭 · 暖白天幕',(x+1.15,y+1.15,4.15-abs(j)*.53),199,(1.,.704,.425),(x-.3,y-.3,1.),2.1)
            lightat('乐亭 · 台唇反照',(x+2.8,y+2.8,.649),43,(1.,.53,.258),(x,y,2.49),2.7)
        print('LAMPS',len(lights),len(lb.objects),flush=True)
        S['分区夜灯数']=len(lb.objects);S['楼内独立光源数据']=len(lights)
        S['室内材质数']=len(indoor);S['室外材质数']=sum('4.11' in m and m not in indoor.values() for m in bpy.data.materials)
        # precipitation over open lanes and fields, excluding enclosed room shells
        rng=random.Random(411023);U=rng.uniform
        areas=[(0,-157,11.6,59,0),(0,0,157,27,1),(0,-128.6,194,2.38,1),(0,-87.3,123,7.31,1),(-209,7,59,2,0),(146,24,28,2.1,0),(0,0,10,8,2)]
        for snow,name in enumerate(['雨 · 分层风迹','雪 · 横风与涡流']):
            src=S.objects[name]
            points=[]
            for ox,oy,dx,dy,mode in areas:
                density=(.64 if snow else 1.36) if dy>23 and mode==1 else (2.04 if snow else 4.17)
                for i in range(int(4*dx*dy*density)):
                    x=ox+U(-dx,dx);y=oy+U(-dy,dy);pad=.11
                    if mode==1:x,y,pad=track(x,y,pad)
                    if mode==2:x,y=(x+y+12)*.707+95.5,(y-x+12)*.707+46.8
                    points.append((x,y,pad,U(0,1),rng.choice([1,1,2] if snow else [4,5,6]),U(.43,1.18),U(0,1),15.5-pad))
            mesh=bpy.data.meshes.new('411 · '+name);mesh.from_pydata([r[:3] for r in points],[],[])
            for j,key in enumerate(['初相','周期','大小','选择','落差']):
                at=mesh.attributes.new(key,'FLOAT','POINT');at.data.foreach_set('value',[r[3+j] for r in points])
            o=src.copy();o.name=mesh.name;o.data=mesh;lb.objects.link(o)
            o['覆盖']='宿舍街、训练区、场南线、东西路段、乐亭前场。局部粒子范围暂定。'
        # Reconstruct ray origin height to fade horizon cards on elevated views, including custom cameras.
        for mat in [ma for ma in bpy.data.materials if ma.name.startswith('G09 · ')]:
            nt=mat.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION')
            dest=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
            def nn(key,pos):
                ob=nt.nodes.new('ShaderNode'+key);ob.location=pos;return ob
            geo=nn('NewGeometry',(-1190,140));path=nn('LightPath',(-1190,-320));vec=nn('VectorMath',(-951,120));vec.operation='SCALE'
            lk=nt.links.new
            lk(geo.outputs['Incoming'],vec.inputs[0]);lk(path.outputs['Ray Length'],vec.inputs['Scale'])
            ori=nn('VectorMath',(-743,120));ori.operation='ADD';lk(geo.outputs['Position'],ori.inputs[0]);lk(vec.outputs[0],ori.inputs[1])
            zz=nn('SeparateXYZ',(-550,120));lk(ori.outputs[0],zz.inputs[0])
            fall=nn('MapRange',(-337,124));fall.label='远山与林线 · 高空淡出';fall.inputs[1].default_value=44.;fall.inputs[2].default_value=84.;fall.clamp=True;lk(zz.outputs['Z'],fall.inputs[0])
            tr=nn('BsdfTransparent',(0,-155));mx=nn('MixShader',(234,12));dest.location=(478,35)
            lk(fall.outputs[0],mx.inputs[0]);lk(em.outputs[0],mx.inputs[1]);lk(tr.outputs[0],mx.inputs[2]);lk(mx.outputs[0],dest.inputs[0])
        def cam(label,p,at,lens):
            data=bpy.data.cameras.new(label);data.lens=lens;data.clip_end=2600;data.clip_start=.07
            cam=bpy.data.objects.new(label,data);lb.objects.link(cam);cam.location=p
            cam.rotation_euler=(V(at)-V(p)).to_track_quat('-Z','Y').to_euler()
            return cam
        def find(n):return S.objects[n]
        views=[('全校俯瞰',cam('411 · 校区全景',(293,-663,694),(32,75,0),36.5)),('宿舍街',find('07 · 宿舍街望向塔楼')),('场地全景',find('06 · 训练场及教学楼群')),('蓝色看台',find('13 · 训练场看台方向')),('有盖席',find('19 · 观众席细部')),('球场',find('20 · 南部球场')),('野外舞台',find('39 · 野外舞台')),('南缘长路',cam('411 · 场南线',track(74,-128.6,1.68),track(-14,-128.65,3.84),31)),('研究中心',cam('411 · 西北角',(-211,313,15.1),(-245,373,7),35)),('大学部',cam('411 · 大学部',(246,338,5.4),(282,366,6.14),22)),('附属医院',cam('411 · 附属医院',(239,255,19),(287,308,7.17),31)),('西门',cam('411 · 西门',(-296,1.6,2.2),(-272,7.3,1.7),40)),('东门',cam('411 · 东门',(201,32,2.3),(175,24,1.75),41)),('停车与巴士',cam('411 · 北街',(258,431,3.2),(294,425,3.44),39)),('总平面',find('18 · 总平面图'))]
        for i,(label,ob) in enumerate(views):
            marker=S.timeline_markers.new(label,frame=1601+i);marker.camera=ob;ob.data.clip_end=max(ob.data.clip_end,1620.)
        for i,label in enumerate('拱窗长廊 教室 寝室 泳池 跳台 图书馆 活动室 会客室 体育馆 食堂A 学生会 训练员室 舞蹈室 教学楼梯'.split()):
            ob=next(o for o in S.objects if o.type=='CAMERA' and o.name.startswith('%02d · '%(i+21)) and '原位' in o.name) if i<13 else find('40 · 教学翼梯间')
            marker=S.timeline_markers.new(label,frame=1621+i);marker.camera=ob
        S.name='特雷森学院 ｜ 4.11 · 全校光影与材质'
        S['版本']='4.11';S['灯光依据']='G11 · 人工灯强度、雨膜、季节草色、补光位置与材质参数均为美术推定'
        hero=views[1][1]
        ctrl['时刻']=14.65;ctrl['云量']=.162;ctrl['雨后湿度']=.02;ctrl['雨量']=0.;ctrl['飘雪']=0.;ctrl['积雪']=0.;ctrl['叶季']=0
        for m in S.timeline_markers:
            if m.frame==300:m.camera=hero
        S.frame_set(300);S.camera=hero;ctrl.update_tag()
        for old in list(bpy.data.texts):
            if old.name.endswith('Control.py'):bpy.data.texts.remove(old)
        guide=bpy.data.texts.get('00_GUIDE') or bpy.data.texts.new('00_GUIDE')
        guide.clear();guide.write(NOTES411);guide.cursor_set(0,character=0)
        pt=bpy.data.texts.new('01_Campus_Control.py');pt.write(PANEL411);pt.cursor_set(0,character=0)
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='TEXT_EDITOR':area.spaces.active.text=pt
                if area.type=='VIEW_3D' and screen.name.startswith('Layout'):
                    area.spaces.active.camera=hero
                    reg=area.spaces.active.region_3d;reg.view_perspective='CAMERA';reg.view_camera_zoom=9
        bpy.context.view_layer.update()
    unify411(S)

    log('objects',len(S.objects),'meshes',len(bpy.data.meshes),'faces',sum(len(m.polygons) for m in bpy.data.meshes))
    S.render.filepath='//renders/Campus411_'
    S.render.use_file_extension=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'generating.blend'),compress=True)
    (out/'generating.blend').rename(out/'Tracen-Campus-411.blend')
    log('saved')



    # Release the background scene after the file has been saved, including its native drivers.
    bpy.ops.wm.read_factory_settings(use_empty=True)
