# 主角导出：hero.blend -> 减面、烘 AO、绑骨 -> 写进 game/chars.js 的 "hero" 部件（可重复运行，只替换 hero）
# 用法：Blender -b ../renders/hero.blend -P export_hero.py
# 注意：重跑 sculpt.py 会重写整个 chars.js，之后要再跑一次本脚本。
import bpy, json, base64, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
A = np.array; L = lambda v: np.linalg.norm(v, axis=-1)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game', 'chars.js')
SLOT = dict(coat=0, scarf=1, pants=2, shoe=3, skin=4, hair=5, cream=6, dark=7, white=8, lip=9, gold=10, iris=12)
# 每个物体的目标三角面数：精细档、简化档（0 = 简化档里省掉）
BUD = dict(head=(4200, 1300), neck=(150, 60), ear=(450, 110), eye=(1520, 300), iris=(420, 110), pupil=(420, 80), glint=(200, 36), lid_u=(600, 150), lid_d=(600, 150), lash=(200, 50), brow=(160, 50), mouth=(136, 40),
    hair=(76, 24), hair_base=(500, 200), jacket=(5000, 1500), sleeve=(2200, 650), hem=(800, 180), collar=(400, 100), cuff=(360, 90), pocket=(80, 24), zip=(200, 50), tooth=(12, 0), puller=(40, 0), hood=(900, 220),
    scarf=(1300, 360), fringe=(36, 0), pants=(1700, 480), boot=(900, 220), sole=(200, 60), lace=(36, 0), trim=(360, 80), hand=(1000, 220), pack=(600, 130), pocket2=(360, 70), flap=(420, 90), buckle=(60, 12), tab=(60, 12), zip2=(60, 0), handle=(110, 24), strap=(420, 90))
HEAD = {'head', 'ear', 'eye', 'iris', 'pupil', 'glint', 'lid_u', 'lid_d', 'lash', 'brow', 'mouth', 'hair', 'hair_base'}

# ---------- 权重：与 sculpt.py 同一套公式 ----------
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
AD = A([math.sin(.87), -math.cos(.87), 0.]); SH = A([.165, 1.355, -.005]); WR = SH + AD * .5
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ell(p, c, r): q = p - A(c); r = A(r); k0 = L(q / r); return k0 * (k0 - 1) / np.maximum(L(q / (r * r)), 1e-6)
def cap(p, a, b, r0, r1): a, b = A(a), A(b); ba = b - a; t = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1); return L(p - a - t[..., None] * ba) - (r0 + (r1 - r0) * t)
mir = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
def torso(p):
    d = ell(p, (0, 1.245, -.008), (.178, .165, .118)); d = smin(d, ell(p, (0, 1.02, 0), (.168, .21, .122)), .09); d = smin(d, ell(p, (0, .90, -.004), (.168, .12, .126)), .06)
    return smin(d, cap(mir(p), (.05, 1.385, -.012), (.15, 1.352, -.01), .052, .058), .05)
def weights(n, p):
    w = np.zeros((len(p), 13)); x, y = p[:, 0], p[:, 1]
    def side(b, v): w[:, b] += v * (x < 0); w[:, b + 1] += v * (x >= 0)
    if n in HEAD: w[:, 2] = 1
    elif n == 'neck': a = ss(1.40, 1.49, y); w[:, 2] = a; w[:, 1] = 1 - a
    elif n in ('scarf', 'fringe'): a = .55 * ss(1.42, 1.50, y); w[:, 2] = a; w[:, 1] = 1 - a
    elif n in ('cuff', 'hand'): side(5, np.ones(len(p)))
    elif n in ('boot', 'sole', 'lace', 'trim'): a = ss(.15, .085, y); side(11, a); side(9, 1 - a)
    elif n == 'pants':
        h = ss(.94, .80, y); k = ss(.53, .41, y); R = ss(-.03, .03, x); w[:, 0] = 1 - h; t = h * (1 - k); w[:, 7] = t * (1 - R); w[:, 8] = t * R; side(9, h * k)
    elif n in ('pack', 'pocket2', 'flap', 'buckle', 'tab', 'zip2', 'handle', 'collar', 'hood'): w[:, 1] = 1
    else:                                               # 外套、袖子、衣摆、拉链、口袋、背带
        a = np.zeros(len(p))
        if n in ('jacket', 'sleeve'):
            t = (mir(p) - SH) @ AD; a = ss(-.035, .05, torso(p) - cap(mir(p), SH, WR, .058, .045)) * ss(-.02, .075, t)
            if n == 'sleeve': a = np.maximum(a, ss(.05, .16, t))
            e = ss(.215, .315, t); side(3, a * (1 - e)); side(5, a * e)
        r = 1 - a; c = ss(.93, 1.10, y); th = ss(.90, .78, y) * .6; R = ss(-.07, .07, x); b = r * (1 - c)
        w[:, 1] += r * c; w[:, 0] += b * (1 - th); w[:, 7] += b * th * (1 - R); w[:, 8] += b * th * R
    return w

# ---------- 取网格 ----------
def grab(o):
    """应用修改器后的顶点（游戏坐标）、三角形、法线、腮红"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); n = len(m.vertices)
    P = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', P); N = np.empty(n * 3, np.float32); m.vertices.foreach_get('normal', N); F = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', F)
    a = m.color_attributes.get('blush'); B = np.zeros(n, np.float32)
    if a and a.domain == 'POINT': c = np.empty(n * 4, np.float32); a.data.foreach_get('color', c); B = c[::4].copy()
    ev.to_mesh_clear(); g = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1).astype(float)
    return g(P.reshape(-1, 3)), F.reshape(-1, 3), g(N.reshape(-1, 3)), B
objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in BUD]
miss = {o.name.split('.')[0] for o in bpy.data.objects if o.type == 'MESH'} - set(BUD) - {'floor'}; assert not miss, miss
full = []; parts = [[], []]
for o in objs:
    n = o.name.split('.')[0]; slot = SLOT[o.data.materials[0].name.split('.')[0]]
    if n == 'tooth': o.modifiers.clear()
    if n == 'scarf': o.modifiers.new('w', 'WELD').merge_threshold = .0003; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 12      # 针织纹由着色器画，网格只留大形
    src = grab(o); full.append(src[:2]); kd = KDTree(len(src[0]))
    for i, v in enumerate(src[0]): kd.insert(v, i)
    kd.balance()
    for l in (0, 1):
        want = BUD[n][l]
        if not want: continue
        if want < len(src[1]):
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = want / len(src[1]); P, F, _, _ = grab(o); o.modifiers.remove(d)
        else: P, F = src[:2]
        ix = [kd.find(v)[1] for v in P]; parts[l].append((n, slot, P, F, src[2][ix], src[3][ix]))      # 法线、腮红取自高模

# ---------- AO 与隐藏面 ----------
off = 0; VV = []; FF = []
for P, F in full: VV += [tuple(v) for v in P]; FF += [tuple(int(i) + off for i in f) for f in F]; off += len(P)
bvh = BVHTree.FromPolygons(VV, FF); RAYS = []
for i in range(28): z = 1 - (i + .5) / 28 * .92; a = i * 2.39996; r = math.sqrt(1 - z * z); RAYS.append((r * math.cos(a), r * math.sin(a), z))
def sky(P, N):
    ao = np.ones(len(P)); hid = np.zeros(len(P), bool)
    for i, (p, n) in enumerate(zip(P, N)):
        n = Vector(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); o = Vector(p) + n * .0022; s = W = 0; esc = False
        for a, b, c in RAYS:
            d = bvh.ray_cast(o, u * a + v * b + n * c)[3]; W += c
            if d is None: esc = True; s += c
            else: s += c * min(1, d / .16)
        ao[i] = s / W; hid[i] = not esc
    return ao, hid
meta = []; vb = b''; ib = b''; V0 = I0 = 0
raw = open(OUT, encoding='utf8').read(); head, body = raw.split('window.CHARS=', 1); C = json.loads(body.strip().rstrip(';')); ov = base64.b64decode(C['v']); oi = base64.b64decode(C['i'])
if 'hero' in C['m']: h = C['m'].pop('hero'); ov = ov[:h[0][0] * 20]; oi = oi[:h[0][2] * 2]
assert max(m[0] + m[1] for q in C['m'].values() for m in q if m) * 20 == len(ov) and max(m[2] + m[3] for q in C['m'].values() for m in q if m) * 2 == len(oi)
for l in (0, 1):
    R = []; T = []; k = 0; stat = {}
    for n, slot, P, F, N, B in parts[l]:
        ao, hid = sky(P, N)
        if n in HEAD or n in ('neck', 'collar'): F = F[~hid[F].all(1)]                       # 永远看不到的面（眼球背面、发根）直接去掉
        if n in ('eye', 'iris', 'pupil', 'glint'): ao = np.maximum(ao, .85)
        if n in ('head', 'lid_u', 'lid_d', 'mouth'): ao = np.maximum(ao, .93 * ss(-.01, .04, P[:, 2]))   # 脸正面不留脏斑
        used = np.unique(F); re = np.full(len(P), -1); re[used] = np.arange(len(used)); F = re[F]; P, N, B, ao = P[used], N[used], B[used], ao[used]
        w = weights(n, P); assert np.allclose(w.sum(1), 1, atol=1e-6), n
        ix = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, ix, 1); ww /= ww.sum(1, keepdims=True); wi = np.round(ww * 255).astype(int); wi[:, 0] += 255 - wi.sum(1)
        r = np.zeros(len(P), dtype=[('p', '<i2', 3), ('m', 'u1', 3), ('n', 'i1', 3), ('b', 'u1', 4), ('w', 'u1', 4)])
        r['p'] = np.round(P * 16000); r['m'] = np.stack([np.full(len(P), slot), np.clip(.34 + .66 * ao, 0, 1) * 255, np.clip(B, 0, 1) * 255], -1); r['n'] = np.round(N / np.maximum(L(N)[:, None], 1e-9) * 127); r['b'] = ix; r['w'] = wi
        R.append(r.tobytes()); T.append((F + k).astype('<u2').tobytes()); k += len(P); stat[n] = stat.get(n, 0) + len(F)
    assert k < 65536, k
    nv = b''.join(R); ni = b''.join(T); meta.append([(len(ov) + len(vb)) // 20, k, (len(oi) + len(ib)) // 2, len(ni) // 2]); vb += nv; ib += ni
    print('LOD', l, 'tris', len(ni) // 6, 'verts', k, stat)
C['m']['hero'] = meta; C['v'] = base64.b64encode(ov + vb).decode(); C['i'] = base64.b64encode(oi + ib).decode()
open(OUT, 'w', encoding='utf8').write(head + 'window.CHARS=' + json.dumps(C) + ';\n'); print('chars.js', os.path.getsize(OUT))
