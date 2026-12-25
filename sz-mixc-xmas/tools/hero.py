# 主角建模（真正的 Blender）：Blender -b --factory-startup -P hero.py -- 输出目录 [视角...] [--draft]
# 全部用游戏坐标书写（米，Y 朝上，面朝 +Z，左侧 x<0），建网格时再转成 Blender 的 Z 朝上。
import bpy, sys, math, random, os
from math import sin, cos, pi, radians, exp
from mathutils import Vector as V, noise

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
G = lambda p: (p[0], -p[2], p[1])                       # 游戏 -> Blender
AD = V((sin(.87), -cos(.87), 0)); SH = V((.165, 1.355, -.005))   # 手臂方向、肩支点（与 sculpt.py 一致）
EL = SH + AD * .265; WR = EL + AD * .235
clamp = lambda x, a=0, b=1: max(a, min(b, x))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clamp((x - a) / (b - a)))
mix = lambda a, b, t: a + (b - a) * t

# ---------- 材质（名字 = 游戏里的颜色槽位） ----------
def lin(h): return tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294 for c in (h >> 16, h >> 8 & 255, h & 255))
MATS = {}
def mat(name, col, rough=.6, sss=0, sheen=0, metal=0, coat=0, bump=0, scale=400):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def put(k, v):
        if k in b.inputs: b.inputs[k].default_value = v
    put('Base Color', (*lin(col), 1)); put('Roughness', rough); put('Metallic', metal); put('Coat Weight', coat)
    put('Subsurface Weight', sss); put('Subsurface Radius', (1, .35, .2)); put('Subsurface Scale', .012); put('Sheen Weight', sheen)
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], t.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .001
        nt.links.new(t.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    MATS[name] = m
mat('coat', 0xd93a22, .55, sheen=.15, bump=.25, scale=260)
mat('scarf', 0xf3d9a4, .95, sheen=.5, bump=.8, scale=700)
mat('pants', 0x39466b, .85, sheen=.2, bump=.5, scale=900)
mat('shoe', 0xb5713c, .55, bump=.35, scale=300)
mat('skin', 0xf9b98c, .50, sss=.18, bump=.06, scale=900)
mat('hair', 0x3a221c, .56, sheen=.1)
mat('cream', 0xede3d1, .8, sheen=.3, bump=.4, scale=600)
mat('dark', 0x1a1214, .35)
mat('white', 0xf7f4ee, .12, coat=1)
mat('lip', 0xd07a68, .45, sss=.2)
mat('gold', 0xf0bd5c, .28, metal=1)
mat('iris', 0x6b4022, .15, coat=1)

# ---------- 建网格 ----------
def mesh(name, vs, fs, m, sub=0, solid=0, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([G(v) for v in vs], [], fs); me.validate()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); me.materials.append(MATS[m])
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if solid: s = ob.modifiers.new('solid', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
    if sub: s = ob.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = sub
    return ob
def rings(name, rs, m, cap=(1, 1), **k):
    """rs：同样点数的一圈圈顶点，缝成管子"""
    n = len(rs[0]); vs = [v for r in rs for v in r]; fs = []
    for i in range(len(rs) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; fs.append((a, b, b + n, a + n))
    for end, r, o in ((0, rs[0], 0), (1, rs[-1], (len(rs) - 1) * n)):
        if cap[end]:
            c = len(vs); vs.append(sum((V(v) for v in r), V()) / n); fs += [(o + j, o + (j + 1) % n, c) for j in range(n)]
    return mesh(name, vs, fs, m, **k)
def spline(keys, n):
    """Catmull-Rom 插值：keys 是等长数组的列表"""
    K = [keys[0]] + list(keys) + [keys[-1]]; out = []
    for i in range(n):
        u = i / (n - 1) * (len(keys) - 1); s = min(int(u), len(keys) - 2); t = u - s; a, b, c, d = K[s:s + 4]
        out.append([.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - w) * t * t + (3 * q - p - 3 * r + w) * t ** 3) for p, q, r, w in zip(a, b, c, d)])
    return out
def body(keys, n, seg, f=None, e=1.0):
    """竖直截面放样：每个 key = (y, 半宽, 前 z, 后 z)；f(p, 外法线, y, 角度) 返回外推距离"""
    R = []
    for y, w, zf, zb in spline(keys, n):
        r = []
        for j in range(seg):
            a = j / seg * 2 * pi; s, c = sin(a), cos(a); s = math.copysign(abs(s) ** e, s); c = math.copysign(abs(c) ** e, c)
            p = V((w * s, y, (zf + zb) / 2 + (zf - zb) / 2 * c)); nn = V((s, 0, c)).normalized()
            if f: p = p + nn * f(p, nn, y, a)
            r.append(p)
        R.append(r)
    return R
def tube(name, pts, rad, m, seg=12, flat=1.0, nrm=None, f=None, closed=False, **k):
    """沿折线扫掠；flat = 法线方向的厚度比例；nrm(p) 给出法线方向"""
    pts = [V(p) for p in pts]; R = []; last = None
    for i, p in enumerate(pts):
        t = ((pts[1] - pts[-2]) if closed and i in (0, len(pts) - 1) else pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = V(nrm(p)) if nrm else (last or V((0, 0, 1)) if abs(t.z) < .9 or last else V((1, 0, 0)))
        n = (n - t * n.dot(t)).normalized(); last = n; b = t.cross(n); r = rad(i / (len(pts) - 1)) if callable(rad) else rad
        R.append([p + (b * cos(a) + n * sin(a) * flat) * (r + (f(i / (len(pts) - 1), a) if f else 0)) for a in (j / seg * 2 * pi for j in range(seg))])
    return rings(name, R, m, **k)
def ball(name, c, r, m, seg=32, f=None):
    R = []
    for i in range(1, seg // 2):
        th = i / (seg // 2) * pi; R.append([])
        for j in range(seg):
            a = j / seg * 2 * pi; d = V((sin(th) * sin(a), cos(th), sin(th) * cos(a))); p = V(c) + V((d.x * r[0], d.y * r[1], d.z * r[2]))
            R[-1].append(p + d * f(p, d) if f else p)
    return rings(name, R, m)
def box(name, c, h, r, m, seg=4, f=None):
    bpy.ops.mesh.primitive_cube_add(size=2); o = bpy.context.object; o.name = name; o.data.name = name
    o.location = G(c); o.scale = (h[0], h[2], h[1]); bpy.ops.object.transform_apply(location=True, scale=True)
    b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg; o.data.materials.append(MATS[m])
    for p in o.data.polygons: p.use_smooth = True
    return o
g2 = lambda x, y, cx, cy, sx, sy: exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)

# ---------- 头 ----------
EYE = V((.0460, 1.580, .0625)); ER = .0305
HK = [(1.468, .012, .068, .036), (1.472, .036, .086, .006), (1.483, .060, .097, -.030), (1.502, .082, .102, -.062), (1.526, .098, .104, -.092),
      (1.555, .107, .104, -.112), (1.590, .109, .104, -.126), (1.625, .109, .104, -.132), (1.660, .104, .100, -.129), (1.690, .092, .086, -.115), (1.712, .069, .060, -.088), (1.725, .038, .026, -.053), (1.729, .006, -.008, -.020)]
def face(p, n, y, a):
    if p.z < 0: return 0
    x = abs(p.x); k = ss(0, .04, p.z)
    d = -.013 * g2(x, y, .046, 1.580, .029, .024) + .003 * g2(x, y, .044, 1.624, .030, .010)            # 眼窝、眉弓
    d += .003 * g2(x, y, 0, 1.572, .010, .022) + .0145 * g2(x, y, 0, 1.549, .0095, .0085) + .003 * g2(x, y, .009, 1.546, .005, .005)   # 鼻
    d += .008 * g2(x, y, .060, 1.532, .026, .021) + .003 * g2(x, y, 0, 1.484, .018, .010)                # 脸颊、下巴
    d += .0045 * g2(x, y, 0, 1.5255, .016, .0045) - .0055 * g2(x, y, 0, 1.5165 + x * x * 13, .024, .0022) + .0055 * g2(x, y, 0, 1.5135, .013, .0045) - .002 * g2(x, y, 0, 1.504, .014, .004)   # 嘴
    return d * k
HEAD0 = len(bpy.data.objects)
head_ = rings('head', body(HK, 150, 160, face), 'skin')
ca = head_.data.color_attributes.new('blush', 'FLOAT_COLOR', 'POINT')
for v_, c_ in zip(head_.data.vertices, ca.data):
    x_, y_, z_ = abs(v_.co.x), v_.co.z, -v_.co.y; q_ = (.75 * g2(x_, y_, .066, 1.532, .022, .014) + .45 * g2(x_, y_, 0, 1.549, .012, .010)) * (z_ > 0); c_.color = (q_, q_, q_, 1)
nt_ = MATS['skin'].node_tree; at_ = nt_.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'blush'; mx_ = nt_.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'
mx_.inputs[6].default_value = (*lin(0xf9b98c), 1); mx_.inputs[7].default_value = (*lin(0xe8694f), 1); nt_.links.new(at_.outputs['Fac'], mx_.inputs[0]); nt_.links.new(mx_.outputs[2], nt_.nodes['Principled BSDF'].inputs['Base Color'])
rings('neck', body([(1.36, .070, .045, -.075), (1.42, .054, .038, -.068), (1.50, .050, .040, -.070), (1.54, .052, .040, -.075)], 14, 40), 'skin')
for s in (-1, 1):
    c = V((s * EYE.x, EYE.y, EYE.z))
    ball('eye', c, (ER,) * 3, 'white', 40)
    look = V((s * .06, -.02, 1)).normalized(); up = V((0, 1, 0)); rt = up.cross(look).normalized(); up = look.cross(rt)
    def cap_(nm, ang, lift, m, off=(0, 0), n=28):     # 贴在眼球上的圆片：虹膜、瞳孔、高光
        d0 = (look + rt * off[0] + up * off[1]).normalized(); u = V((0, 1, 0)).cross(d0).normalized(); w = d0.cross(u)
        R = [[c + (d0 * cos(q) + (u * cos(a) + w * sin(a)) * sin(q)) * (ER + lift * (1 - (q / ang) ** 6)) for a in (j / n * 2 * pi for j in range(n))] for q in (ang * i / 8 for i in range(8, 0, -1))]
        rings(nm, R, m, cap=(0, 1))
    cap_('iris', .70, .0006, 'iris'); cap_('pupil', .42, .0011, 'dark')
    cap_('glint', .17, .0017, 'white', (.22, .28), 18); cap_('glint', .085, .0016, 'white', (-.22, -.24), 14)
    def lid(nm, e0, e1, R0, m='skin', n=30):          # 眼皮：比眼球略大的球壳，边缘到 e0(方位角)
        rr = []
        for i in range(9):
            row = []
            for j in range(n + 1):
                az = radians(mix(-98, 98, j / n)); e = mix(e0(az), e1, i / 8); q = R0 + (.0004 if i == 0 else .0012)
                row.append(c + V((sin(az) * cos(e), sin(e), cos(az) * cos(e))) * q)
            rr.append(row)
        vs = [v for r in rr for v in r]; w = n + 1
        return mesh(nm, vs, [(i * w + j, i * w + j + 1, i * w + w + j + 1, i * w + w + j) for i in range(8) for j in range(n)], m, sub=1, solid=.0016)
    ue = lambda az: radians(43) * max(0, cos(az * 1.12)) ** .7 + radians(4) * sin(az) * s - radians(3)
    lid('lid_u', ue, radians(88), ER); lid('lid_d', lambda az: -radians(38) * max(0, cos(az * 1.08)) ** .8 - radians(2), -radians(88), ER)
    P = []
    for j in range(25):
        az = radians(mix(-76, 76, j / 24)); e = ue(az); P.append(c + V((sin(az) * cos(e), sin(e), cos(az) * cos(e))) * (ER + .0022))
    tube('lash', P, lambda t: .0007 + .0018 * sin(pi * clamp(t * .92 + .04)), 'dark', 8)
    B = [(s * mix(.026, .068, t), 1.6300 + .0080 * sin(t * 2.6) - .005 * t) for t in (i / 12 for i in range(13))]
    def front(x, y):                                   # 脸部表面在 (x,y) 处的 z
        q = min(spline(HK, 200), key=lambda r: abs(r[0] - y)); _, w, zf, zb = q
        z = (zf + zb) / 2 + (zf - zb) / 2 * math.sqrt(max(0, 1 - (x / w) ** 2)); return z + face(V((x, y, z)), 0, y, 0)
    tube('brow', [(x, y, front(x, y) + .0010) for x, y in B], lambda t: .0012 + .0034 * sin(pi * (.16 + .74 * t)), 'hair', 10, flat=.55, nrm=lambda p: (p.x * 3, .1, 1), sub=1)
    # 耳朵：压扁的椭球，正面挖出耳廓
    def earf(p, d, s=s):
        y = (p.y - 1.572) / .033; z = (p.z + .012) / .021; r = math.hypot(y, z); return (-.0125 * exp(-(math.hypot(y - .12, z - .15) / .50) ** 2) + .0030 * exp(-((r - .80) / .15) ** 2) + .004 * exp(-(math.hypot(y + .05, z - .75) / .25) ** 2)) * ss(-.1, .4, d.x * s)
    ea = ball('ear', (s * .104, 1.572, -.014), (.012, .032, .021), 'skin', 72, earf)
    pv = V(G((s * .100, 1.572, .004))); ea.data.transform(__import__('mathutils').Matrix.Translation(pv) @ __import__('mathutils').Matrix.Rotation(s * -.42, 4, 'Z') @ __import__('mathutils').Matrix.Translation(-pv))   # 耳朵略外张
L_ = [(x, 1.5165 + x * x * 13) for x in (mix(-.024, .024, i / 16) for i in range(17))]
tube('mouth', [(x, y, front(x, y) + .0010) for x, y in L_], lambda t: .0004 + .0016 * sin(pi * t), 'lip', 8)

# ---------- 头发：打底的发壳 + 从发旋向外铺的发束 ----------
HC = V((0, 1.611, -.014)); HR = V((.115, .127, .125)); POLE = V((.10, .93, -.32)).normalized()
PX = V((0, 0, 1)); PX = (PX - POLE * PX.dot(POLE)).normalized(); PY = POLE.cross(PX)      # 方位角 0 = 正前
def hair_end(phi):
    a = abs((phi + pi) % (2 * pi) - pi); return mix(mix(1.20, 1.86, ss(.80, 1.20, a)), 2.22, ss(1.6, 2.5, a))
def scalp(phi, th, h=0):
    d = POLE * cos(th) + (PX * cos(phi) + PY * sin(phi)) * sin(th); return HC + V((d.x * (HR.x + h), d.y * (HR.y + h), d.z * (HR.z + h)))
hn = lambda p: V(((p[0] - HC.x) / HR.x ** 2, (p[1] - HC.y) / HR.y ** 2, (p[2] - HC.z) / HR.z ** 2)).normalized()
rings('hair_base', [[scalp(j / 64 * 2 * pi, hair_end(j / 64 * 2 * pi) * i / 16, .004 * (1 - (i / 16) ** 8) - .002) for j in range(64)] for i in range(1, 17)], 'hair', cap=(1, 0))
def lock(phi, t0, t1, w, lift, sweep, flick, thick=.42):
    N = 14; P = []
    for i in range(N):
        t = i / (N - 1); th = mix(t0, t1, t); ph = phi + sweep * t ** 1.6
        P.append(scalp(ph, th, .003 + lift * sin(pi * min(1, t * .8 + .12)) + flick * ss(.55, 1, t) ** 1.5))
    tube('hair', P, lambda t: w * (.35 + .65 * ss(0, .3, t)) * (1 - ss(.45, 1.02, t) * .93), 'hair', 24, f=lambda t, a: w * .07 * cos(a * 8) * sin(pi * clamp(t, 0, 1)), flat=thick, nrm=hn, sub=1)
R_ = random.uniform
for layer, (n, a, b, w, lift) in enumerate([(30, .55, 1.0, .017, .004), (26, .30, .80, .018, .010), (20, .06, .58, .018, .015)]):
    for i in range(n):
        phi = (i + layer * .33 + R_(-.22, .22)) / n * 2 * pi; e = hair_end(phi); f = max(0, cos(phi)) ** 2    # f：越靠前刘海越蓬
        lock(phi, e * a * R_(.8, 1.1), e * (b + R_(-.05, .07) + (.12 * f if layer < 2 else .10)), w * R_(.85, 1.2) * (1 + .35 * f), lift * R_(.75, 1.3) * 1.35 + .016 * f, .42 * f + R_(-.1, .16), .005 + .012 * f + R_(0, .008))
for i in range(13):                                     # 蓬松刘海：均匀铺满额头，发梢停在眉毛上方
    u = i / 12 * 2 - 1; lock(u * .92 - .10, .34 + .05 * (i % 2), 1.38 + .06 * (i % 3) + .10 * abs(u), .0250 - .003 * (i % 2), .031 + .006 * (i % 2), .20, .014, .55)
for i in range(6):                                      # 头顶翘起的几缕
    lock(.5 + i * 1.05, .04, .42 + .05 * (i % 3), .013, .013, .35, .007)

# 头整体放大约 17%（绕颈部支点），卡通比例更讨喜
from mathutils import Matrix
HP = V(G((0, 1.46, -.015))); HM = Matrix.Translation(HP) @ Matrix.Scale(1.17, 4) @ Matrix.Translation(-HP)
for o in list(bpy.data.objects):
    if o.name.split('.')[0] in ('head', 'eye', 'iris', 'pupil', 'glint', 'lid_u', 'lid_d', 'lash', 'brow', 'ear', 'mouth', 'hair', 'hair_base'): o.data.transform(HM)
# ---------- 羽绒服 ----------
def puff(y, pitch): return abs(sin(y / pitch * pi)) ** .55
def wr(p, s, a): return a * noise.noise(V(p) * s)
JK = [(.835, .162, .124, -.128), (.86, .170, .131, -.135), (.95, .171, .133, -.132), (1.05, .168, .134, -.128), (1.15, .172, .134, -.126), (1.25, .176, .128, -.122),
      (1.32, .170, .112, -.112), (1.37, .135, .090, -.098), (1.405, .098, .074, -.086), (1.43, .080, .068, -.080)]
Q = .070
def jf(p, n, y, a):
    seam = 1 - .85 * exp(-(p.x / .010) ** 2) * (p.z > 0)                                 # 拉链处收紧
    pk = .75 + .25 * noise.noise(V((a * 3, int((y - .835) / Q) * 5.1, 0)))
    return (.014 * puff(y - .835, Q) * pk - .006) * seam + wr(V((p.x, p.y * 2.2, p.z)), 26, .0045) * puff(y - .835, Q) - .004 * (1 - seam)
rings('jacket', body(JK, 150, 180, jf, .92), 'coat', cap=(0, 0))
rib = lambda a, n, h: h * abs(sin(a * n / 2))
rings('hem', body([(.796, .158, .120, -.124), (.802, .167, .128, -.132), (.836, .170, .131, -.135), (.850, .162, .124, -.128)], 14, 288, lambda p, n, y, a: rib(a, 96, .003)), 'dark', cap=(0, 0))
rings('collar', [[V((x * (r + h), y0 + .012 * (z > 0) * 0, -.010 + z * (r * .92 + h))) for x, z in ((sin(j / 72 * 2 * pi), cos(j / 72 * 2 * pi)) for j in range(72))]
      for r, h, y0 in [(.080, 0, 1.405), (.084, .010, 1.425), (.080, .013, 1.445), (.075, .006, 1.462), (.070, 0, 1.458), (.068, 0, 1.42)]], 'coat', cap=(0, 0), sub=1)
for s in (-1, 1):
    m_ = lambda p, s=s: V((p[0] * s, p[1], p[2])); BX = V((AD.y, -AD.x, 0)) * -1
    R = []; N = 110; LEN = .478
    for i in range(N):
        t = mix(-.055, LEN, i / (N - 1)); base = mix(.074, .056, ss(0, .45, t)) * (1 - .5 * (1 - ss(-.056, -.005, t))); c = SH + AD * t; row = []
        for j in range(72):
            a = j / 72 * 2 * pi; d = BX * sin(a) + V((0, 0, 1)) * cos(a); q = c + d * base
            bend = .006 * exp(-((t - .262) / .035) ** 2) * max(0, sin(a))                 # 肘弯挤压
            row.append(m_(q + d * (.0095 * puff(t + .01, .076) * (.8 + .2 * noise.noise(q * 9)) - .004 + wr(q, 24, .009) - bend)))
        R.append(row)
    rings('sleeve', R, 'coat')
    rings('cuff', [[m_(SH + AD * t + (BX * sin(a) + V((0, 0, 1)) * cos(a)) * (r + rib(a, 44, .0022))) for a in (j / 132 * 2 * pi for j in range(132))] for t, r in [(.468, .040), (.474, .047), (.488, .047), (.500, .043), (.502, .034)]], 'dark')
    # 口袋：斜插袋口
    P = [V((s * (.082 + .040 * u), 1.015 - .090 * u, 0)) for u in (i / 10 for i in range(11))]
    tube('pocket', [(p.x, p.y, .131 * math.sqrt(1 - (p.x / .185) ** 2) + .017) for p in P], lambda t: .0055 * (.5 + .5 * sin(pi * clamp(t, .05, .95))), 'dark', 10, flat=.5, nrm=lambda p: (p.x * 4, 0, 1), sub=1)
Z = [(0, y, spline([(k[2],) for k in JK], 200)[int((y - .835) / .595 * 199)][0] + .000) for y in (mix(.84, 1.425, i / 60) for i in range(61))]
fz = lambda y: min(spline(JK, 240), key=lambda r: abs(r[0] - y))[2]
Z = [(0, y, fz(y) - .003) for y in (mix(.84, 1.42, i / 60) for i in range(61))]
tube('zip', Z, .0085, 'dark', 10, flat=.45, nrm=lambda p: (0, 0, 1));
for i in range(84):
    y = .845 + i * .0068; tz = box('tooth', (0, y, fz(y) + .0012), (.0030, .0020, .0014), .0006, 'gold', 1)
box('puller', (0, 1.265, fz(1.265) + .006), (.0042, .014, .0018), .0016, 'gold', 3)
# 兜帽，堆在颈后
rings('hood', [[V((sin(a) * r * 1.12, 1.425 + y + .028 * cos(a) * -1, -.062 + cos(a) * r * .86)) + V((0, 1, 0)) * wr((sin(a) * 2, y * 9, cos(a)), 2.2, .008) for a in (j / 64 * 2 * pi for j in range(64))]
      for r, y in [(.070, -.050), (.100, -.045), (.120, -.018), (.122, .010), (.108, .030), (.090, .026), (.078, .005), (.066, -.020)]], 'coat', cap=(0, 0), sub=2)

# ---------- 围巾 ----------
def loop(cy, R, r, tilt, ph, z0):
    n = 480; pts = []
    for i in range(n + 1):
        a = i / n * 2 * pi; pts.append(V((sin(a) * R * 1.10, cy + sin(tilt) * -cos(a) * R + .006 * sin(a * 2 + ph), z0 + cos(a) * R)))
    tube('scarf', pts, lambda t: r * (1 + .10 * sin(t * 2 * pi * 3 + ph)), 'scarf', 84, flat=.80, nrm=lambda p: (p[0], .25, p[2] - z0),
         f=lambda t, a: .0034 * abs(sin(a * 7)) + .0012 * sin(t * 2 * pi * 60 + 2.2 * abs(sin(a * 7))), closed=True, cap=(0, 0))
loop(1.432, .088, .031, .22, 0, .002); loop(1.466, .078, .026, -.02, 1.7, -.004)
def tail(x0, y0, y1, w, zoff, lean):
    n = 240; R = []
    for i in range(n):
        t = i / (n - 1); y = mix(y0, y1, t); ww = w * mix(.72, 1, ss(0, .4, t)); z = fz(clamp(y, .84, 1.42)) + zoff + .012 + .012 * (1 - ss(0, .3, t)); x = x0 + lean * t; row = []
        for a in (j / 96 * 2 * pi for j in range(96)):
            u = math.copysign(abs(cos(a)) ** .6, cos(a)); v = math.copysign(abs(sin(a)) ** .8, sin(a)); row.append(V((x + u * ww, y, z + v * .0095 + .0032 * abs(sin(u * 9)) * (v > 0) + .0010 * sin(y * 800 + 2.2 * abs(sin(u * 9))) - .10 * (x + u * ww) ** 2 * 8 * .5)))
        R.append(row)
    rings('scarf', R, 'scarf')
    for k in range(9):                                  # 流苏
        u = (k / 8 * 2 - 1) * .92; b = V((x0 + lean + u * w, y1 + .003, fz(y1) + zoff + .012 - .4 * (x0 + lean + u * w) ** 2))
        tube('fringe', [b + V((R_(-.003, .003) * q, -.036 * q, .003 * sin(q * 3))) for q in (0, .3, .6, 1)], lambda t: .0040 - .0012 * t, 'scarf', 8, sub=1)
tail(.030, 1.400, 1.145, .036, .014, .020); tail(.066, 1.395, 1.215, .034, .006, .014)

# ---------- 裤子 ----------
for s in (-1, 1):
    LK = [(.150, .100, -.014, .046), (.19, .100, -.014, .048), (.225, .100, -.012, .059), (.27, .099, -.009, .062), (.36, .099, -.002, .061), (.47, .098, .006, .065), (.58, .094, .004, .071), (.70, .086, -.002, .077), (.80, .076, -.005, .080), (.90, .062, -.006, .080)]
    R = []
    for y, cx, cz, r in spline(LK, 130):
        row = []
        for j in range(88):
            a = j / 88 * 2 * pi; d = V((sin(a), 0, cos(a))); q = V((cx, y, cz)) + d * r
            kn = exp(-((y - .47) / .06) ** 2); an = exp(-((y - .27) / .05) ** 2)
            f = .0045 * kn * sin(y * 120 + a * 1.2) * max(0, -cos(a)) + .0065 * an * sin(y * 150 + 1.6 * sin(a * 1 + 1)) + wr(V((q.x, q.y * 1.3, q.z)), 13, .005)
            f -= .0016 * exp(-(d.z / .05) ** 2) * (d.x > 0); row.append(V(((q.x + d.x * f) * s, q.y, q.z + d.z * f)))      # 侧缝
        R.append(row)
    rings('pants', R, 'pants')
rings('pants', body([(.775, .06, .055, -.075), (.80, .115, .084, -.096), (.86, .140, .100, -.108), (.93, .142, .100, -.108)], 24, 80), 'pants')

# ---------- 靴子 ----------
for s in (-1, 1):
    X = .101; m2 = lambda v, s=s: V((v[0] * s, v[1], v[2]))
    # 鞋身：沿脚长方向的截面 (z, 半宽, 高, 圆度)
    FK = [(-.082, .020, .070), (-.074, .038, .098), (-.050, .047, .118), (-.015, .049, .126), (.020, .049, .116), (.050, .051, .096), (.080, .053, .078), (.108, .049, .066), (.128, .036, .052), (.138, .014, .036)]
    R = []
    for z, w, h in spline(FK, 60):
        row = []
        for j in range(56):
            a = j / 56 * 2 * pi; u = math.copysign(abs(sin(a)) ** .85, sin(a)); v = cos(a); y = .030 + (h - .030) * max(0, v) ** .8 if v > 0 else .030 + .012 * v
            q = V((X + u * w, y, z)); crease = .0022 * sin(z * 300) * exp(-((z - .052) / .018) ** 2) * max(0, v); row.append(m2(q + V((0, crease, 0))))
        R.append(row)
    rings('boot', R, 'shoe')
    rings('boot', [[m2(V((X + sin(a) * r, y, -.016 + cos(a) * r * 1.06))) for a in (j / 64 * 2 * pi for j in range(64))] for y, r in [(.075, .050), (.11, .054), (.15, .055), (.185, .058), (.198, .0605), (.204, .058), (.200, .052), (.17, .049)]], 'shoe', cap=(0, 0), sub=1)
    tube('trim', [m2(V((X + sin(a) * .058, .201, -.016 + cos(a) * .0615))) for a in (j / 48 * 2 * pi for j in range(49))], .0105, 'cream', 14, cap=(0, 0), closed=True, f=lambda t, a: .0030 * noise.noise(V((sin(t * 2 * pi) * 9, cos(t * 2 * pi) * 9, a * 3))))
    def outline(z): return next(mix(a[1], b[1], (z - a[0]) / (b[0] - a[0])) for a, b in zip(FK, FK[1:]) if a[0] <= z <= b[0])
    for y0, y1, g, m in ((.004, .034, .0065, 'cream'), (.034, .040, .0045, 'dark')):        # 鞋底、沿条
        pts = []
        zs = [mix(-.082, .138, .5 - .5 * cos(i / 40 * pi)) for i in range(41)]
        for z in zs: pts.append((outline(z) + g, z + (g if z > .12 else -g if z < -.07 else 0)))
        loop_ = [(w, z) for w, z in pts] + [(-w, z) for w, z in reversed(pts)]
        tread = lambda i: .0022 * (i % 4 < 2) if m == 'cream' else 0
        rings('sole', [[m2(V((X + w * k, y, z))) for i, (w, z) in enumerate(loop_)] for y, k in ((y0, .93), (y0 + .003, .99), (y1 - .003, 1.0), (y1, .97))], m)
    for k in range(5):                                  # 鞋带
        zc = .058 - k * .0125; yc = .098 + k * .010 + (.012 if k > 2 else 0) * (k - 2)
        for q in (-1, 1): tube('lace', [m2(V((X + u * .023, yc + .008 - .012 * u * u + q * u * .0045, zc + .004 - q * u * .004))) for u in (i / 6 - 1 for i in range(13))], .0032, 'cream', 8, sub=1)

# ---------- 手：手掌 + 手指，体素融合 ----------
def fuse(objs, name, m, vox, it):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True
    k = o.modifiers.new('k', 'CORRECTIVE_SMOOTH'); o.modifiers.remove(k); k = o.modifiers.new('k', 'SMOOTH'); k.factor = .5; k.iterations = it
    return o
BX = V((-AD.y, AD.x, 0))
for s in (-1, 1):
    H = lambda x, t, z, s=s: (lambda p: V((p.x * s, p.y, p.z)))(WR + (BX * x + AD * t + V((0, 0, z))) * 1.16)
    parts = [tube('h', [H(0, -.03, 0), H(0, 0, 0), H(0, .02, .001), H(0, .045, .002), H(-.001, .070, .001), H(-.003, .086, 0)], lambda t: [.021, .021, .026, .033, .035, .030][round(t * 5)], 'skin', 20, flat=.50 if False else 1, nrm=lambda p: (0, 0, 1), sub=1)]
    parts[0].data.transform(__import__('mathutils').Matrix.Identity(4))
    for z, L in ((.0265, .052), (.0090, .060), (-.0090, .056), (-.0255, .044)):                # 四指，自然微弯
        pts = [H(0, .070, z * .95), H(-.001, .086, z), H(-.006, .086 + L * .45, z * 1.03), H(-.017, .086 + L * .8, z * 1.02), H(-.027, .086 + L, z)]
        parts.append(tube('h', pts, lambda t: [.0095, .0100, .0092, .0086, .0062][round(t * 4)], 'skin', 14, sub=1))
    parts.append(tube('h', [H(0, .018, .018), H(-.005, .036, .033), H(-.012, .056, .046), H(-.018, .076, .052), H(-.022, .086, .053)], lambda t: [.0135, .0135, .0112, .0100, .0070][round(t * 4)], 'skin', 14, sub=1))
    palm = parts[0]                                      # 手掌压扁：沿手背方向 BX 缩放
    c0 = V(G(H(0, .04, 0))); ax = V(G(V((BX.x * s, BX.y, 0)))).normalized()
    for v in palm.data.vertices: d = (v.co - c0).dot(ax); v.co -= ax * d * .40 * ss(0, .03, (v.co - V(G(H(0, 0, 0)))).dot(V(G(V((AD.x * s, AD.y, 0))))))
    fuse(parts, 'hand', 'skin', .0022, 5)

# ---------- 背包 ----------
def cushion(name, c, h, m, bulge=.012, r=.035):
    o = box(name, c, h, r, m, 6);
    s_ = o.modifiers.new('s', 'SUBSURF'); s_.levels = s_.render_levels = 1; return o
cushion('pack', (0, 1.170, -.200), (.118, .160, .062), 'pants', r=.045)
cushion('pocket2', (0, 1.105, -.262), (.090, .072, .028), 'pants', r=.022)
cushion('flap', (0, 1.285, -.212), (.122, .052, .070), 'shoe', r=.035)
box('buckle', (0, 1.236, -.287), (.016, .022, .005), .003, 'gold'); box('tab', (0, 1.255, -.283), (.011, .040, .004), .003, 'shoe')
tube('zip2', [(mix(-.066, .066, i / 12), 1.150 + .004 * sin(i / 12 * pi), -.2905) for i in range(13)], .0028, 'gold', 8)
tube('handle', [(.030 * cos(a), 1.335 + .026 * sin(a), -.180) for a in (i / 12 * pi for i in range(13))], .0062, 'shoe', 10)
for s in (-1, 1):
    pts = spline([(.080, 1.315, -.145), (.094, 1.400, -.100), (.103, 1.432, -.030), (.110, 1.405, .055), (.116, 1.330, .100), (.126, 1.22, .112), (.146, 1.10, .092), (.184, 1.02, .042), (.192, .99, -.03), (.155, 1.01, -.128), (.100, 1.03, -.165)], 60)
    tube('strap', [(p[0] * s, p[1], p[2]) for p in pts], lambda t: .0195 if t < .62 else mix(.0195, .011, ss(.62, .70, t)), 'shoe', 14, flat=.32, nrm=lambda p: (p.x * 1.0, (p.y - 1.2) * 1.3, p.z + .0), sub=1)

# ---------- 摄影棚与渲染 ----------
def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['.']; out = os.path.abspath(args[0]); draft = '--draft' in args; want = [a for a in args[1:] if a[0] != '-']
    dg = bpy.context.evaluated_depsgraph_get(); tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.evaluated_get(dg).data.polygons)
    print('OBJECTS', len(bpy.data.objects), 'TRIS', tris)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32 if draft else 160; sc.cycles.use_denoising = True
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
        for d in pr.devices: d.use = d.type == 'METAL'
        sc.cycles.device = 'GPU'
    except Exception as e: print('GPU 不可用，用 CPU：', e)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .38, .52, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    mat('floor', 0x59627a, .9)
    rings('floor', [[(sin(a) * q, h, cos(a) * q) for a in (j / 96 * 2 * pi for j in range(96))] for q, h in [(.5, 0), (4, 0), (6, 0), (7.2, .12), (8.2, .55), (8.8, 1.4), (9, 2.6), (9, 9)]], 'floor', cap=(1, 0), sub=2)
    tgt = bpy.data.objects.new('t', None); sc.collection.objects.link(tgt)
    def aim(o, t):
        c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    lt = bpy.data.objects.new('lt', None); lt.location = G((0, 1.2, 0)); sc.collection.objects.link(lt)
    for pos, e, sz, col in (((-1.8, 2.7, 2.4), 95, 1.3, (1, .93, .84)), ((2.4, 1.6, 1.9), 28, 1.8, (.72, .84, 1)), ((1.5, 2.5, -1.7), 110, .8, (1, .78, .55)), ((-1.7, 2.2, -1.6), 60, .8, (.6, .75, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = sz; l.color = col; o = bpy.data.objects.new('l', l); o.location = G(pos); sc.collection.objects.link(o); aim(o, lt)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; aim(cam, tgt); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    views = dict(front=((.0, 1.05, 4.6), (0, .91, 0), 82, 900, 1200), three=((-2.0, 1.35, 3.9), (0, .91, 0), 78, 900, 1200), back=((2.0, 1.45, -3.6), (0, .91, 0), 74, 900, 1200), side=((-1.5, 1.60, .25), (0, 1.57, -.01), 80, 900, 900), face=((-.42, 1.62, 1.35), (0, 1.585, .0), 76, 1100, 1100))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'hero.blend'))
    for n, (p, t, f, x, y) in views.items():
        if want and n not in want: continue
        cam.location = G(p); tgt.location = G(t); cam.data.lens = f; k = .6 if draft else 1; sc.render.resolution_x = int(x * k); sc.render.resolution_y = int(y * k)
        sc.render.filepath = os.path.join(out, f'hero_{n}.png'); bpy.ops.render.render(write_still=True)
main()
