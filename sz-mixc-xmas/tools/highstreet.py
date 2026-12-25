# 高街：按真实轮廓 + 实景照片特征生成 game/street.js（纯 Python，不需要 Blender）
# 用法：python highstreet.py，然后 python make_street_page.py
# 每间店 = 自己的外立面 + 自己的室内；店名和装置均为原创。坐标：x 东，y 北，z 上，米；导出时转成游戏的 (x, z, -y)
import json, math, os, random, struct, base64, sys
PUB = '--public' in sys.argv; LOGO = not PUB            # 公开版不画品牌标志，只写文字
from math import sin, cos, pi, hypot, atan2
HERE = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(os.path.join(HERE, '..', 'reference', 'site.json')))
random.seed(5); R = random.uniform; pick = random.choice
ZO = 0; TINT = (1, 1, 1); INDOOR = False                # 当前楼层高度、室内灯色（只给楼上和商场用）
class ZL(list):                                         # 追加时自动加上楼层高度
    def __init__(s, f): s.f = f
    def append(s, t): t = s.f(t); t is not None and list.append(s, t)
Q = {}; GSIGN = []; ROOMS = []; PLAT = []; RAMP = []; VOL = []; ZONE = []; GROUP = {}
GL = ZL(lambda q: [(x, y, z + ZO) for x, y, z in q]); BULB = ZL(lambda t: (t[0], t[1], t[2] + ZO, *t[3:])); SIGNS = ZL(lambda t: (*t[:3], t[3] + ZO, *t[4:])); LIGHTS = ZL(lambda t: t if not ZO and not INDOOR else None)
CIRC = ZL(lambda t: (*t[:3], (t[3] if len(t) > 3 else 0) + ZO)); SOLID = ZL(lambda t: (*t[:4], t[4] + ZO, (t[5] if len(t) > 5 else 0) + ZO)); KEEP = ZL(lambda t: (*t, ZO))
# 材质 kind：0 积雪哑光 1 发光 5 铺装 6 沥青 10 石材 20 砖 21 亮窗 22 哑光无雪 24 木纹 25 瓷砖 26 塔楼 27 大屏 28 绿墙 9 水
RM = 0                                                  # 当前在做第几间店的室内，0 是街上；页面按它分块绘制
def quad(c, k, p, uv=None):
    if TINT != (1, 1, 1) and k not in (1, 21, 27): c = sum(min(255, int((c >> s & 255) * t / 6) * 6) << s for s, t in zip((16, 8, 0), TINT))
    if ZO: p = [(x, y, z + ZO) for x, y, z in p]
    Q.setdefault((RM, c, k), []).append((p, uv or [(0, 0)] * 4))
class Edge:
    def __init__(e, a, b): e.a = a; e.L = math.dist(a, b); e.t = ((b[0] - a[0]) / e.L, (b[1] - a[1]) / e.L); e.n = (e.t[1], -e.t[0])
    def p(e, s, d, z): return (e.a[0] + e.t[0] * s + e.n[0] * d, e.a[1] + e.t[1] * s + e.n[1] * d, z)
    def sub(e, s0, s1): return Edge(e.p(s0, 0, 0)[:2], e.p(s1, 0, 0)[:2])
    def pane(e, c, k, s0, s1, d, z0, z1, unit=False): quad(c, k, [e.p(s0, d, z0), e.p(s1, d, z0), e.p(s1, d, z1), e.p(s0, d, z1)], [(0, 0), (1, 0), (1, 1), (0, 1)] if unit or k in (21, 27) else [(s0, z0), (s1, z0), (s1, z1), (s0, z1)])
    def glass(e, s0, s1, d, z0, z1): GL.append([e.p(s0, d, z0), e.p(s1, d, z0), e.p(s1, d, z1), e.p(s0, d, z1)])
    def box(e, c, k, s0, s1, d0, d1, z0, z1, back=True):
        P = e.p; q = lambda a, b, c_, d, u: quad(c, k, [a, b, c_, d], u); W = [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]; E = [(d0, z0), (d1, z0), (d1, z1), (d0, z1)]; T = [(s0, d0), (s1, d0), (s1, d1), (s0, d1)]
        q(P(s0, d1, z0), P(s1, d1, z0), P(s1, d1, z1), P(s0, d1, z1), W); back and q(P(s1, d0, z0), P(s0, d0, z0), P(s0, d0, z1), P(s1, d0, z1), W); q(P(s1, d0, z0), P(s1, d1, z0), P(s1, d1, z1), P(s1, d0, z1), E); q(P(s0, d0, z0), P(s0, d1, z0), P(s0, d1, z1), P(s0, d0, z1), E); q(P(s0, d0, z1), P(s1, d0, z1), P(s1, d1, z1), P(s0, d1, z1), T)
        if z0 > .3: q(P(s0, d0, z0), P(s1, d0, z0), P(s1, d1, z0), P(s0, d1, z0), T)
    def solid(e, s0, s1, d0, d1, h):
        c = [e.p(s, d, 0) for s in (s0, s1) for d in (d0, d1)]; SOLID.append((min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c), h))
def cyl(c, k, x, y, z0, z1, r0, r1=None, n=8, cap=True):
    r1 = r0 if r1 is None else r1; a = [(cos(i / n * 2 * pi), sin(i / n * 2 * pi)) for i in range(n)]
    for i in range(n): u, v = a[i], a[(i + 1) % n]; quad(c, k, [(x + u[0] * r0, y + u[1] * r0, z0), (x + v[0] * r0, y + v[1] * r0, z0), (x + v[0] * r1, y + v[1] * r1, z1), (x + u[0] * r1, y + u[1] * r1, z1)])
    if cap and r1 > .02:
        for i in range(0, n, 2): u, v, w = a[i], a[(i + 1) % n], a[(i + 2) % n]; quad(c, k, [(x, y, z1), (x + u[0] * r1, y + u[1] * r1, z1), (x + v[0] * r1, y + v[1] * r1, z1), (x + w[0] * r1, y + w[1] * r1, z1)])
def ball(c, k, x, y, z, rx, ry=None, rz=None, n=10, m=6):
    ry = ry or rx; rz = rz or rx; P = lambda i, j: (x + cos(i / n * 2 * pi) * sin(j / m * pi) * rx, y + sin(i / n * 2 * pi) * sin(j / m * pi) * ry, z + cos(j / m * pi) * rz)
    for i in range(n):
        for j in range(m): quad(c, k, [P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j)])
def tube(c, k, a, b, r0, r1, n=5):
    d = [b[i] - a[i] for i in range(3)]; l = math.sqrt(sum(q * q for q in d)) or 1; d = [q / l for q in d]; h = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); u = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]); l = math.sqrt(sum(q * q for q in u)); u = [q / l for q in u]; v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); g = lambda P, r, i: tuple(P[j] + (u[j] * cos(i / n * 2 * pi) + v[j] * sin(i / n * 2 * pi)) * r for j in range(3))
    for i in range(n): quad(c, k, [g(a, r0, i), g(a, r0, i + 1), g(b, r1, i + 1), g(b, r1, i)])
def bulb(x, y, z, r=.04, w=0): BULB.append((x, y, z, r, w))
def leaf(x, y, z, s, c=None): a = R(0, 6.3); b = R(-1, 1); u = (cos(a) * s, sin(a) * s, b * s * .5); v = (-sin(a) * s * .5, cos(a) * s * .5, R(-.5, .5) * s); quad(c or pick((0x4c7f3e, 0x5f9446, 0x3c6e3a)), 23, [(x - u[0], y - u[1], z - u[2]), (x - v[0], y - v[1], z - v[2]), (x + u[0], y + u[1], z + u[2]), (x + v[0], y + v[1], z + v[2])])
def sign(t, e, s, d, z, h, c=0xffe6c0): x, y, _ = e.p(s, d, 0); SIGNS.append((t, x, y, z, e.n[0], e.n[1], h, c))
def light(x, y, r, c, i): LIGHTS.append((x, y, r, c, i))
MULTI = (0xb83a2a, 0x2f6b58, 0xd9a24a, 0x3f5f7a, 0xe9dccb, 0x7d3550, 0xc9694a, 0x5a4a7a, 0x8fb0a0, 0xd8d0c4)

# ====================== 室内 ======================
class Room:                                             # x 沿店面 0..w，y 从店面往里 0..D，z 高
    def __init__(r, e, w, D, H): r.e, r.w, r.D, r.H = e, w, D, H
    def b(r, c, x, y, z, w, d, h, solid=True, k=22): r.e.box(c, k, x - w / 2, x + w / 2, -y - d / 2, -y + d / 2, z, z + h); solid and z < 1.2 and h > .25 and r.e.solid(x - w / 2, x + w / 2, -y - d / 2, -y + d / 2, z + h)
    def c(r, c, x, y, z0, z1, r0, r1=None, n=8, solid=False, k=22): X, Y, _ = r.e.p(x, -y, 0); cyl(c, k, X, Y, z0, z1, r0, r1, n); solid and CIRC.append((X, Y, max(r0, r1 or 0)))
    def o(r, c, x, y, z, a, b=None, d=None, n=8, m=5, k=22): X, Y, _ = r.e.p(x, -y, 0); ball(c, k, X, Y, z, a, b, d, n, m)
    def line(r, c, a, b, w=.02, k=22): tube(c, k, r.e.p(a[0], -a[1], a[2]), r.e.p(b[0], -b[1], b[2]), w, w, 4)
    def pic(r, c, x, y, z, w, h, k=22): r.e.pane(c, k, x - w / 2, x + w / 2, -y, z, z + h, True)
    def t(r, s, x, y, z, h, c=0xffe6c0): sign(s, r.e, x, -y, z, h, c)
    def bulb(r, x, y, z, s=.04, w=0): bulb(*r.e.p(x, -y, z), s, w)
    def lamp(r, x, y, z, c=0x2a2527, s=.16): r.c(c, x, y, z + .14, r.H, .012, n=4); r.c(c, x, y, z, z + .16, s, s * .3); r.o(0xffe2b0, x, y, z - .02, s * .45, n=6, m=4, k=1)
    def leafy(r, x, y, z, s, n=16, c=None): [leaf(*r.e.p(x + R(-s, s), -y + R(-s, s), z + R(0, s * 1.6)), R(.08, .16), c) for _ in range(n)]
    def pot(r, x, y, s=1, c=0x8a8a86): r.c(c, x, y, .04, .45 * s, .18 * s, .24 * s, solid=True); r.leafy(x, y, .5 * s, .34 * s, 24)
    def table(r, x, y, w=.8, d=.8, c=0x9a6840, h=.74): r.b(c, x, y, h, w, d, .05, False); r.e.solid(x - w / 2, x + w / 2, -y - d / 2, -y + d / 2, h); r.c(0x2a2527, x, y, .04, h, .05, n=6)
    def stool(r, x, y, c=0x2a2527, h=.46): r.c(c, x, y, h - .06, h, .18, n=10); r.c(0x2a2527, x, y, .04, h, .03, n=5)
    def chair(r, x, y, c, f=1): r.b(c, x, y, .42, .42, .42, .06, False); r.b(c, x, y + .19 * f, .48, .42, .05, .42, False); [r.c(0x2a2527, x + a, y + b, .04, .42, .018, n=4) for a in (-.17, .17) for b in (-.17, .17)]
    def rack(r, x, y, w, cols, a=1.5):                  # 挂衣杆
        [r.c(0xb08a50, x + q * w / 2, y, .04, a, .02, n=5) for q in (-1, 1)]; r.b(0xb08a50, x, y, a, w, .03, .03, False); r.e.solid(x - w / 2, x + w / 2, -y - .2, -y + .2, 1.4); s = -w / 2 + .12
        while s < w / 2 - .1: h = R(.6, .95); r.b(pick(cols), x + s, y, a - h, .05, .44, h - .03, False); s += R(.1, .15)
    def dummy(r, x, y, top, bot, scarf=None):           # 人台
        r.c(0x2a2527, x, y, .04, .08, .22, n=12, solid=True); [r.c(bot, x + q, y, .1, .95, .06, .09) for q in (-.09, .09)]; r.c(top, x, y, .85, 1.25, .2, .16); r.c(top, x, y, 1.25, 1.5, .17, .2); [r.line(top, (x + q * .2, y, 1.46), (x + q * .3, y + .05, .95), .05) for q in (-1, 1)]; r.c(scarf or 0xe9e4da, x, y, 1.5, 1.6, .1 if scarf else .05); r.o(0xe9e4da, x, y, 1.75, .1, .11, .13)
    def wallshelf(r, fill, levels=(.5, .95, 1.4, 1.85, 2.3), c=0x9a6840, side='back', a=.4, b=None, dep=.35):  # 靠墙货架，fill(x, y, z) 摆一件并返回占宽
        b = b or (r.w if side == 'back' else r.D) - .4; L = b - a; F = (lambda s, q: (a + s, r.D - q)) if side == 'back' else (lambda s, q: (q, a + s)) if side == 'left' else (lambda s, q: (r.w - q, a + s)); X, Y = F(L / 2, dep / 2 + .04)
        dim = (L, dep) if side == 'back' else (dep, L); r.e.solid(X - dim[0] / 2, X + dim[0] / 2, -Y - dim[1] / 2, -Y + dim[1] / 2, 2.4)
        for z in levels:
            r.b(c, X, Y, z - .04, *dim, .04, False); s = .15
            while s < L - .15: s += fill(*F(s, dep / 2 + .06), z)
def shoe(r, x, y, z, c): r.b(c, x, y, z + .03, .11, .28, .07, False); r.b(c, x, y + .07, z + .1, .1, .13, .07, False); r.b(0xf2efe8, x, y, z, .12, .3, .035, False)
def bottle(r, x, y, z, c, h=.28, s=.045): r.c(c, x, y, z, z + h * .65, s, n=6); r.c(c, x, y, z + h * .65, z + h, s * .4, n=5)
def bun(r, x, y, z, c=0xc98a45): r.o(c, x, y, z + .04, .08, .06, .05, 6, 4)
def book(r, x, y, z, along):                             # 书只画朝外的面
    h = R(.2, .32); w = R(.035, .08); c = pick(MULTI); P = r.e.p
    if along: r.e.pane(c, 22, x - w / 2, x + w / 2, -y + .1, z, z + h); quad(c, 22, [P(x - w / 2, -y - .1, z + h), P(x + w / 2, -y - .1, z + h), P(x + w / 2, -y + .1, z + h), P(x - w / 2, -y + .1, z + h)])
    else: q = .1 if x < r.w / 2 else -.1; quad(c, 22, [P(x + q, -y - w / 2, z), P(x + q, -y + w / 2, z), P(x + q, -y + w / 2, z + h), P(x + q, -y - w / 2, z + h)]); quad(c, 22, [P(x - .1, -y - w / 2, z + h), P(x + .1, -y - w / 2, z + h), P(x + .1, -y + w / 2, z + h), P(x - .1, -y + w / 2, z + h)])
    return w + .008
def tree_s(r, x, y, h, c=0x2a6a48):
    r.c(0x5a4434, x, y, .04, h * .2, .06); [r.c(c, x, y, h * (.15 + .25 * i), h * (.5 + .25 * i if i < 2 else 1), h * .24 * (1 - .27 * i), .03, 10) for i in range(3)]; r.c(0x7a3a2a, x, y, .04, .25, .2, .24, solid=True)
    for i in range(int(h * 14)): q = i / (h * 14); a = i * 2.4; r.bulb(x + cos(a) * h * .25 * (1 - q), y + sin(a) * h * .25 * (1 - q), h * (.2 + .75 * q), .03)

def i_digital(r):                                       # 数码旗舰：长木桌、整墙屏幕、旋转楼梯
    for x in (4, 9.5, 17.5, 23):
        for y in (3.4, 7.2): r.b(0xc79a66, x, y, .72, 3.6, 1.2, .1); [r.b(0xc79a66, x + q, y, .04, .1, 1, .68, False) for q in (-1.6, 1.6)]; [(r.b(0x14161a, x - 1.4 + i * .7, y - .25, .83, .22 if i % 2 else .42, .02, .3, False), r.pic(pick((0x5fa8e0, 0xe88a5a, 0x7fd0b0, 0xd070a0)), x - 1.4 + i * .7, y - .27, .85, .18 if i % 2 else .38, .26, 1)) for i in range(5)]
    r.e.pane(0x4a7ad0, 27, 7, 20, -r.D + .08, .9, 4.0); r.b(0xf4f2ee, 13.4, 10.6, .04, 4.4, .8, 1.0); r.t('在此体验', 13.4, 10.15, .62, .3, 0x6a6a70)
    for i in range(14): a = i * .34 + .4; r.b(0xf4f2ee, 13.4 + cos(a) * 1.3, 5.4 + sin(a) * 1.3, .1 + i * .28, .95, .5, .08, i < 5)
    r.c(0xf4f2ee, 13.4, 5.4, .04, 4.6, .22, n=14, solid=True); [r.pot(x, 1.2, 1.5, 0xf0eeea) for x in (1.2, 25.6)]
def i_cloth(r):                                         # 极简女装：石灰墙、弧形挂杆、试衣帘
    pal = (0xe6ddd0, 0xc9b49a, 0x8f7a66, 0xf2ece2, 0x5d5a58); [r.rack(x, y, 2.4, pal) for x, y in ((2.2, 4), (2.2, 6.4), (11.6, 4), (11.6, 6.4))]; [r.dummy(x, 1.3, *q) for x, q in ((1.6, (0xc9b49a, 0x5d5a58)), (3.2, (0xe6ddd0, 0x8f7a66)), (11, (0x8f7a66, 0xe6ddd0)))]
    r.b(0xd8cfc2, r.w / 2, 4.8, .04, 2.6, 1.2, .5); [r.b(pick(pal), r.w / 2 - .9 + i * .45, 4.8, .54, .34, .5, R(.06, .2), False) for i in range(5)]
    for i in range(3):
        for j in range(8): r.c(0xb89a7c, 8.6 + i * 1.4 + j * .15, r.D - 1.1, .1, 2.5, .08, n=6)
        r.b(0xb08a50, 9.1 + i * 1.4, r.D - 1.1, 2.5, 1.2, .04, .04, False)
    r.b(0xe9e4da, 3, r.D - 1.3, .04, 2.6, .6, 1.02); r.pic(0xdfe8ea, 6.6, r.D - .06, .3, 1, 2.1)
def i_sneaker(r):                                       # 球鞋墙：红色发光框，地上画半个球场
    r.b(0xb06a3a, r.w / 2, r.D / 2, .04, r.w - .2, r.D - .2, .012, False); [r.b(0xf2efe8, r.w / 2 + cos(i / 20 * pi) * 3, 3 + sin(i / 20 * pi) * 3, .053, .3, .3, .004, False) for i in range(21)]
    def f(x, y, z): shoe(r, x, y, z, pick((0xe94f37, 0xf2efe8, 0x2f7d9a, 0x2a2527, 0xf0b840, 0x6fcf97))); return .42
    for q in ('back', 'left', 'right'): r.wallshelf(f, (.45, .85, 1.25, 1.65, 2.05, 2.45), 0xeeeeee, q, 1.2 if q != 'back' else .4)
    [r.b(0xff4030, x, r.D - .42, 2.75, .12, .1, .7, False, 1) for x in (.5, r.w - .5)]; r.b(0xff4030, r.w / 2, r.D - .42, 3.4, r.w - 1, .1, .1, False, 1)
    for x in (4.2, 9.8): r.b(0x2a2527, x, 4.6, .04, 2.2, .7, .42); r.b(0xe94f37, x, 4.6, .46, 2.2, .7, .05, False)
    r.b(0xf4f4f4, r.w / 2, 5, .04, .9, .9, 1); shoe(r, r.w / 2, 5, 1.06, 0xe94f37); r.c(0xd9d9d9, r.w / 2, r.D - .7, 2.9, 2.92, .23, n=12)
def i_cinema(r):                                        # 影院大堂：爆米花吧台、海报灯箱、红毯
    r.b(0x9a2430, r.w / 2, 4.4, .04, 2.4, 8.2, .015, False); r.b(0x7a1a26, 3, 6.4, .04, 4.2, .9, 1.05); r.b(0xffd070, 3, 5.93, .3, 4, .03, .08, False, 1); r.t('爆米花', 3, 6.5, 3.1, .6, 0xffd070)
    r.b(0xb82a2a, 1.6, 6.5, 1.1, .9, .6, 1.2, False); [r.o(0xffe9a0, 1.6 + R(-.35, .35), 6.18, 1.35 + R(0, .5), .06, n=5, m=3) for _ in range(22)]; [(r.c(0xf2efe8, 2.9 + i * .3, 6.3, 1.1, 1.4, .07, .1), r.o(0xffe9a0, 2.9 + i * .3, 6.3, 1.42, .1, n=6, m=4)) for i in range(5)]
    for i in range(4): y = 2 + i * 2; r.b(0x1a1a1e, r.w - .12, y, .9, .1, 1.3, 1.95, False); r.b(MULTI[i], r.w - .19, y, 1, .03, 1.1, 1.75, False, 1); r.o(0xffe9c0, r.w - .24, y, 2.1, .02, .32, .32, 10, 5, 1)
    for x in (r.w / 2 - 1.4, r.w / 2 + 1.4): [r.c(0xc8a050, x, y, .04, 1, .04, n=6, solid=True) for y in (2.4, 4.2, 6)]; [r.b(0x9a2430, x, y, .85, .05, 1.7, .05, False) for y in (3.3, 5.1)]
    r.e.pane(0xd07a4a, 27, r.w / 2 - 1.8, r.w - 1.2, -r.D + .06, .6, 3.4); [r.bulb(r.w / 2 - 1.9 + i * .35, r.D - .08, 3.55, .05) for i in range(16)]
def i_books(r):                                         # 书店：到顶书墙、阶梯座位、阅读灯
    for q in ('back', 'left', 'right'): r.wallshelf(lambda x, y, z, q=q: book(r, x, y, z, q == 'back'), (.1, .5, .9, 1.3, 1.7, 2.1, 2.5, 2.9, 3.3), 0x8a5c38, q, 1.4 if q != 'back' else .4)
    for i in range(4): r.b(0xa87446, r.w / 2, 6.2 + i * .7, .04, 5.2 - i * .3, .7, .22 + i * .22, True, 24)
    [r.b(pick(MULTI), r.w / 2 + R(-2, 2), 6.2 + i * .7, .27 + i * .22, .4, .4, .1, False) for i in range(3) for _ in (0, 1)]
    for x in (3.4, r.w - 3.4):
        r.b(0xa87446, x, 3.4, .72, 2.2, 1, .06); [r.b(0x5a3a24, x + q, 3.4, .04, .08, .8, .68, False) for q in (-1, 1)]
        for i in range(7): [r.b(pick(MULTI), x - .9 + i * .3, 3.4 + q, .78 + j * .035, .22, .3, .03, False) for q in (-.22, .22) for j in range(random.randint(1, 5))]
        r.lamp(x, 3.4, 2, 0x2f6b58, .22)
    r.b(0x5a3a24, 2, 1.1, .04, 1.4, .5, .95); [r.line(0x5a3a24, (r.w - .9 + q, r.D - 2.4, .04), (r.w - .55, r.D - 2.4 + q, 3.1), .03) for q in (0, .35)]
def i_perfume(r):                                       # 香氛：黑色石台、玻璃瓶阵、花艺
    [r.c(0x1c1a1e, x, y, .04, h, .55, n=20, solid=True) for x, y, h in ((3, 3.4, .9), (4.4, 4.4, .7), (9, 3.6, .9), (10.2, 4.8, .7))]
    for x, y, h in ((3, 3.4, .9), (4.4, 4.4, .7), (9, 3.6, .9), (10.2, 4.8, .7)): [bottle(r, x + cos(a) * .33, y + sin(a) * .33, h, pick((0xe8b878, 0xd88a9a, 0x9ac0b8, 0xf0e0c0)), .24, .05) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]; r.leafy(x, y, h, .18, 12, 0xd88a9a)
    def f(x, y, z): bottle(r, x, y, z, pick((0xe8b878, 0xd88a9a, 0x9ac0b8, 0xf0e0c0, 0xb89ad0)), R(.18, .34), .05); return .19
    r.wallshelf(f, (.9, 1.3, 1.7, 2.1), 0xc8a050); [r.b(0xffe0b0, r.w / 2, r.D - .06, z, r.w - 1, .02, .03, False, 1) for z in (1.2, 1.6, 2.0, 2.45)]; r.b(0x1c1a1e, r.w / 2, 6.4, .04, 3.4, .7, 1); r.o(0xf0e0c0, r.w / 2, 4.3, 3.2, .5, n=14, m=8, k=1); r.t('雪 松 与 橙', r.w / 2, r.D - .1, 3, .5, 0xe8c080)
def i_coffee(r):                                        # 咖啡：吧台、磨豆机、黑板、窗边高凳
    r.b(0x3d5a50, r.w / 2 - .6, 5, .04, r.w - 2.4, .8, 1.05, True, 25); r.b(0xd8b080, r.w / 2 - .6, 5, 1.09, r.w - 2.2, .95, .06, False, 24); r.b(0xc8c8cc, 2, 5.1, 1.15, 1, .5, .5, False); [r.c(0x2a2527, 1.7 + i * .3, 4.8, 1.25, 1.35, .04) for i in range(3)]
    for i in range(3): r.c(0x2a2527, 3.3 + i * .32, 5.1, 1.15, 1.45, .09); r.c(0xb07a40, 3.3 + i * .32, 5.1, 1.45, 1.7, .07, .12)
    r.b(0x202422, r.w / 2, r.D - .08, 1.7, r.w - 1.2, .05, 1.4, False); r.t('手冲 拿铁 热可可', r.w / 2, r.D - .14, 2.6, .42, 0xf2efe0); r.t('肉桂卷 姜饼', r.w / 2, r.D - .14, 2.05, .36, 0xffc880); r.b(0xd8b080, 1.7, .55, 1.02, 2.6, .4, .06, True, 24); [r.stool(.8 + i * .75, 1.1, 0xd8b080, .72) for i in range(3)]; [r.lamp(x, 4.9, 2.3, 0x3d5a50, .2) for x in (1.6, 3.2, 4.8)]; r.table(5.4, 2.4, .7, .7); r.chair(5.4, 3, 0x3d5a50); [r.c(0xf2efe8, 5.4 + q, 2.4, .79, .88, .04, .05) for q in (-.15, .15)]
def i_outdoor(r):                                       # 户外：搭好的帐篷、皮划艇、岩壁
    x, y = 4, 4.4; T = 1.7
    for q in (-1, 1): p = [r.e.p(x + q * 1.2, -y + 1.3, .05), r.e.p(x + q * 1.2, -y - 1.3, .05), r.e.p(x, -y - 1.3, T), r.e.p(x, -y + 1.3, T)]; quad(0xe08a2a, 22, p)
    p = [r.e.p(x - 1.2, -y - 1.3, .05), r.e.p(x + 1.2, -y - 1.3, .05), r.e.p(x, -y - 1.3, T), r.e.p(x, -y - 1.3, T)]; quad(0xc06a1a, 22, p); r.e.solid(x - 1.2, x + 1.2, -y - 1.3, -y + 1.3, 1.5); r.b(0x3f5f7a, x, y, .05, 1.2, 2, .08, False); r.o(0xffe0a0, x, y - .6, .4, .12, k=1)
    r.o(0xd8402a, r.w / 2 + 1, r.D - 2.4, 3.2, 2.2, .35, .22, 12, 6); r.o(0x2a2527, r.w / 2 + 1, r.D - 2.4, 3.34, .5, .2, .1); [r.line(0x8a8a86, (r.w / 2 + 1 + q, r.D - 2.4, 3.3), (r.w / 2 + 1 + q, r.D - 2.4, r.H), .015) for q in (-1.4, 1.4)]
    for i in range(26): r.o(pick((0xe94f37, 0xf0b840, 0x3f9a7a, 0x4a7ad0)), r.w - .1, 1.6 + R(0, 6), .5 + R(0, 3), .1, .14, .12, 6, 4)
    r.b(0x8f8a80, r.w - .02, 4.6, .04, .1, 6.8, 3.9, False, 10); r.rack(8.6, 3, 2.4, (0xe08a2a, 0x2f7d66, 0x3f5f7a, 0xe94f37)); [r.b(c, 1 + i * .8, r.D - .45, 1.1, .5, .35, .75, False) or r.b(0x2a2527, 1 + i * .8, r.D - .65, 1.3, .35, .1, .35, False) for i, c in enumerate((0x2f7d66, 0xe08a2a, 0x3f5f7a, 0x7d3550, 0xd8d0c4))]; r.b(0x8a5c38, 3, r.D - .4, 1.0, 5, .5, .06, True, 24); r.pot(6.6, 1.2, 1.3)
def i_glasses(r):                                       # 眼镜：弧形白墙、一格一副
    def f(x, y, z): c = pick((0x2a2527, 0x8a5c38, 0xb83a2a, 0xc8a050)); [r.o(c, x + q * .05, y - .05, z + .05, .04, .012, .035, 6, 4) for q in (-1, 1)]; return .28
    r.wallshelf(f, (.9, 1.15, 1.4, 1.65, 1.9, 2.15), 0xf4f2ee); r.wallshelf(lambda x, y, z: (r.b(0x2a2527, x, y, z + .02, .05, .16, .05, False), .3)[1], (.9, 1.2, 1.5, 1.8, 2.1), 0xf4f2ee, 'left', 1.4)
    [r.o(0xf4f2ee, x, y, .5, .7, .7, .48, 14, 7) or CIRC.append((*r.e.p(x, -y, 0)[:2], .7)) for x, y in ((3.4, 3.4), (6.2, 4.8))]; [r.c(0xdfe8ea, x, y, 1.0, 1.02, .5, n=16) for x, y in ((3.4, 3.4), (6.2, 4.8))]; [r.o(0xdfe8ea, r.w - .15, y, 1.6, .03, .4, .55, 14, 7) for y in (2.4, 4, 5.6)]; r.t('E', 1.2, r.D - .5, 3.3, .7, 0x40e0c0); r.b(0xbfe0d8, r.w / 2, 6.6, .04, 2.6, .6, .95)
def i_toys(r):                                          # 玩具：积木城堡、小火车、巨型小熊
    x, y = r.w / 2, 4.6; r.c(0x3f8a5a, x, y, .04, .3, 1.9, n=24, solid=True); [r.b(0x8a5c38, x + cos(a) * 1.6, y + sin(a) * 1.6, .3, .16, .3, .03, False) for a in (i / 26 * 2 * pi for i in range(26))]; [r.b(c, x + cos(a) * 1.6, y + sin(a) * 1.6, .34, .24, .26, .26, False) for a, c in ((0, 0xe94f37), (.25, 0xf0b840), (.5, 0x4a7ad0), (.75, 0x3f9a7a))]
    for q, w in ((-.6, -.4), (.6, -.4), (-.6, .5), (.6, .5)): r.c(0xe9c060, x + q, y + w, .3, 1.5, .2, n=8); r.c(0xe94f37, x + q, y + w, 1.5, 1.95, .27, .02, 8)
    r.b(0xf0dca0, x, y, .3, 1.2, .9, .8, False)
    bx, by = 2.2, 6.4; r.o(0xb07a48, bx, by, .75, .75, .65, .75, 12, 8); CIRC.append((*r.e.p(bx, -by, 0)[:2], .8)); r.o(0xb07a48, bx, by - .1, 1.75, .5, .46, .46, 12, 8); [r.o(0xb07a48, bx + q * .38, by - .1, 2.12, .16, .1, .16) for q in (-1, 1)]; r.o(0xe8c8a0, bx, by - .5, 1.65, .2, .12, .15); [r.o(0x2a2527, bx + q * .17, by - .54, 1.87, .04) for q in (-1, 1)]; [r.o(0xb07a48, bx + q * .5, by - .6, .3, .22, .4, .22) for q in (-1, 1)]; r.c(0xb83a2a, bx, by - .1, 1.32, 1.45, .4, n=12)
    def f(x_, y_, z): c = pick((0xe94f37, 0xf0b840, 0x4a7ad0, 0x3f9a7a, 0xd070a0)); pick((lambda: r.b(c, x_, y_, z, .2, .2, .2, False), lambda: r.o(c, x_, y_, z + .12, .12, n=7, m=5), lambda: (r.o(c, x_, y_, z + .1, .1, n=6, m=4), r.o(c, x_, y_, z + .24, .07, n=6, m=4))))(); return .34
    r.wallshelf(f, (.5, 1, 1.5, 2, 2.5), 0xfff0d0); r.wallshelf(f, (.5, 1, 1.5, 2), 0xfff0d0, 'right', 1.2); [r.o(c, 1.5 + i * .9, 2 + i % 2, 3.3, .24, .24, .3, 8, 6) for i, c in enumerate((0xe94f37, 0x4a7ad0, 0xf0b840, 0x3f9a7a, 0xd070a0, 0xe94f37, 0x4a7ad0, 0xf0b840, 0x3f9a7a))]; r.b(0xf0b840, r.w - 2.6, 1.3, .04, 1.8, .6, .9)
def i_atrium(r):                                        # 商场中庭：扶梯、二层回廊、大圣诞树
    for x in (3.4, 5.2):
        for i in range(16): r.b(0x4a4c52, x, 5.4 + i * .42, .04 + i * .27, 1.1, .42, .27, i < 7)
        for q in (-.62, .62): quad(0xc8ccd0, 22, [r.e.p(x + q, -5, .1), r.e.p(x + q, -12.2, 4.6), r.e.p(x + q, -12.2, 5.5), r.e.p(x + q, -5, 1)]); r.line(0x1a1a1e, (x + q, 5, 1), (x + q, 12.2, 5.5), .04)
    r.b(0xf0ece4, r.w / 2, r.D - 1, 4.6, r.w, 2, .3, False); r.b(0xf0ece4, r.w - 1, r.D / 2, 4.6, 2, r.D, .3, False); [r.b(0xc8a050, r.w / 2 + 3, r.D - 2, 5.8, r.w - 6.4, .05, .05, False)]; r.b(0xc8a050, r.w - 2, r.D / 2, 5.8, .05, r.D, .05, False)
    tree_s(r, 11.5, 6.5, 6.4); CIRC.append((*r.e.p(11.5, -6.5, 0)[:2], 1.6)); [r.b(c, 11.5 + cos(a) * 1.9, 6.5 + sin(a) * 1.9, .04, .6, .6, .5) for a, c in ((.3, 0xb83a2a), (1.5, 0x2f6b58), (2.9, 0xd9a24a), (4.4, 0xb83a2a), (5.4, 0x3f5f7a))]; r.c(0xf4f2ee, 14.4, 2.6, .04, 1.1, .9, n=18, solid=True); r.t('问询', 14.4, 1.66, .7, .34, 0x6a5a40)
    for i in range(3): r.e.pane(MULTI[i * 3], 22, r.w / 2 - 6 + i * 5, r.w / 2 - 2 + i * 5, -r.D + .05, .1, 3.2); r.t(('旗舰层', '影院层', '美食层')[i], r.w / 2 - 4 + i * 5, r.D - .1, 3.6, .5, 0xffe0a0)
    for i in range(40): r.bulb(R(2, r.w - 3), R(3, r.D - 3), r.H - R(.3, 2.4), .06)
def i_bar(r):                                           # 酒馆：酒墙、长吧台、绿皮卡座
    def f(x, y, z): bottle(r, x, y, z, pick((0x8a4a1a, 0x2f6b48, 0xc8902a, 0x6a1a2a, 0xd8d8c8)), R(.28, .38)); return .13
    r.wallshelf(f, (1.1, 1.55, 2, 2.45), 0x4a2a1a); [r.b(0xffb050, r.w / 2, r.D - .05, z, r.w - 1, .02, .05, False, 1) for z in (1.5, 1.95, 2.4)]; r.b(0x3a2218, r.w / 2, 6, .04, r.w - 2.6, .7, 1.08, True, 24); r.b(0xc8a050, r.w / 2, 5.95, 1.12, r.w - 2.4, .85, .05, False); [r.stool(1.8 + i * .85, 5.1, 0x2f5a48, .76) for i in range(6)]
    r.b(0x2f5a48, .5, 2.6, .04, .7, 2.6, .5); r.b(0x2f5a48, .2, 2.6, .5, .2, 2.6, .7, False); r.table(1.4, 2.6, .7, 1.2, 0x3a2218); [r.lamp(x, 5.9, 2.35, 0xc8a050, .15) for x in (2, 3.4, 4.8, 6.2)]; r.t('今夜热红酒', r.w - 2, r.D - .5, 3.05, .4, 0xff7a5a)
def i_hotpot(r):                                        # 火锅：圆桌铜锅、红灯笼、水墨屏风
    for x in (2.6, 6.4, 11, 14.8):
        for y in (2.6, 6.4):
            r.c(0x5a2a1a, x, y, .7, .76, .72, n=16, solid=True); r.c(0x2a1a14, x, y, .04, .7, .16); r.c(0xc8803a, x, y, .76, .94, .2, .27, 12); r.c(0xd8402a, x, y, .92, .935, .24, n=12); r.c(0xc8803a, x, y, .94, 1.2, .07); [r.c(0xf2efe8, x + cos(a) * .5, y + sin(a) * .5, .76, .8, .06, .1) for a in (.4, 1.5, 2.6, 3.7, 4.8, 5.9)]; [r.stool(x + cos(a) * 1.05, y + sin(a) * 1.05, 0x9a2a20) for a in (0, 1.57, 3.14, 4.71)]
            r.c(0x3a3a3e, x, y, 1.9, r.H, .07); r.c(0xc8803a, x, y, 1.7, 1.95, .32, .08, 12)
    [r.o(0xff5a30, x, 4.5, 3.4, .32, .32, .38, 10, 6, 1) for x in (1.4, 4.5, 8.7, 13, 16.2)]
    for i in range(5): r.b(0xe9dfc8, 8.75 + (i - 2) * 1.1, r.D - 1.3, .1, 1, .06, 2.3); r.o(0x4a5a5a, 8.75 + (i - 2) * 1.1, r.D - 1.34, .9 + (i * 7 % 3) * .2, .4, .02, .35)
    r.b(0x5a2a1a, 1.6, r.D - 1.2, .04, 2, .6, 1.05); r.t('热气腾腾', 8.75, r.D - .1, 3.1, .7, 0xffc060)
def i_record(r):                                        # 唱片：斜面唱片箱、封面墙、试听椅
    for y in (2.8, 4.8, 6.8):
        for x in (3, 6, 9):
            r.b(0x8a5c38, x, y, .5, 2.2, .9, .4, True, 24); [r.c(0x2a2527, x + q, y, .04, .5, .03, n=5) for q in (-.9, .9)]; s = -1.02
            while s < 1.0: r.b(pick(MULTI), x + s, y, .62, .035, .32 * 2, .36, False); s += .075
    for i in range(int((r.w - 1) / .55)):
        for j in range(4): c = pick(MULTI); r.pic(c, .75 + i * .55, r.D - .07, 1 + j * .58, .48, .48); r.pic(pick(MULTI), .75 + i * .55, r.D - .09, 1.1 + j * .58 + R(0, .1), R(.12, .3), R(.1, .26))
    r.b(0x3a3a3e, 1, 1.4, .04, 1.2, .6, .9); r.c(0x14141a, 1, 1.4, .95, .97, .24, n=18); r.c(0xe94f37, 1, 1.4, .97, .98, .08, n=10); r.o(0xd9a24a, r.w - 1.3, 1.8, .45, .5, .5, .4, 12, 6); CIRC.append((*r.e.p(r.w - 1.3, -1.8, 0)[:2], .5)); r.t('ON AIR', r.w - 2, r.D - .1, 3.5, .45, 0xff4a3a)
def i_bakery(r):                                        # 面包：玻璃柜、木架、砖炉
    r.b(0xf2e6d0, 5, 5.2, .04, 6.4, .8, .85, True, 25); r.e.glass(1.8, 8.2, -4.8, .9, 1.35); r.b(0xd8b080, 5, 5.3, .89, 6.4, .6, .04, False)
    for i in range(26): bun(r, 2 + i % 13 * .48, 5.1 + i // 13 * .24, .93, pick((0xc98a45, 0xb0702e, 0xe0b070)))
    def f(x, y, z): pick((lambda: bun(r, x, y, z), lambda: r.b(0xb8762e, x, y, z, .16, .26, .13, False), lambda: r.o(0xc98a45, x, y, z + .07, .06, .2, .06, 6, 4)))(); return .27
    r.wallshelf(f, (.8, 1.2, 1.6, 2), 0xa87446, 'back', 4.4); r.wallshelf(f, (.6, 1, 1.4, 1.8), 0xa87446, 'right', 1.4)
    r.b(0x9a5540, 2, r.D - .7, .04, 2.6, 1.3, 2.6, True, 20); r.o(0x2a1510, 2, r.D - 1.36, 1.15, .6, .04, .42, 12, 6); r.o(0xff8a30, 2, r.D - 1.4, .98, .4, .03, .18, 8, 5, 1); r.table(10.6, 2.2, 1, 1, 0xd8b080); [bun(r, 10.6 + R(-.3, .3), 2.2 + R(-.3, .3), .79) for _ in range(6)]; r.t('刚出炉', 7.8, r.D - .1, 2.7, .5, 0xffc060)
def i_camera(r):                                        # 相机：暗房红灯、照片绳、老相机柜
    def f(x, y, z): c = pick((0x2a2527, 0x4a4a4e, 0x8a5c38)); r.b(c, x, y, z, .18, .1, .12, False); r.c(0x14141a, x, y - .09, z + .02, z + .1, .035); r.b(0xb8b8bc, x, y, z + .12, .08, .06, .03, False); return .3
    r.wallshelf(f, (.6, 1, 1.4, 1.8, 2.2), 0x2a2a2e, 'left', 1.3); r.wallshelf(f, (.6, 1, 1.4, 1.8, 2.2), 0x2a2a2e, 'back', .4, 6)
    for j in range(3): y = 2.2 + j * 1.7; r.line(0x8a8a86, (3, y, 2.5), (r.w - .3, y, 2.5), .01); [(r.b(0xf2efe8, 3.4 + i * .62, y, 2.0, .4, .01, .46, False), r.pic(pick((0x3f5f7a, 0xc9694a, 0x5a7a5a, 0x8a7a9a, 0x2a2527)), 3.4 + i * .62, y - .012, 2.1, .33, .32)) for i in range(11)]
    r.b(0x5a1015, r.w - 2.1, r.D - 1.6, .04, 4, .1, 3.2); r.b(0x2a0508, r.w - 2.1, r.D - 1.66, .1, 1, .03, 2.1, False); r.o(0xff2a1a, r.w - 2.1, r.D - 1.75, 2.6, .14, k=1); r.t('暗房', r.w - 3.4, r.D - 1.7, 2.3, .4, 0xff4a3a); [r.line(0x2a2527, (5 + cos(a) * .5, 5.6 + sin(a) * .5, .04), (5, 5.6, 1.3), .025) for a in (0, 2.1, 4.2)]; r.b(0x8a5c38, 5, 5.6, 1.3, .4, .45, .34, False); r.c(0xc8a050, 5, 5.25, 1.38, 1.56, .08); CIRC.append((*r.e.p(5, -5.6, 0)[:2], .5)); r.b(0x2a2a2e, 8, 6.9, .04, 1.8, .5, .95)
def i_bikes(r):                                         # 单车：挂墙车、工具板、维修架
    def bike(x, y, z, c, up=0):
        for q in (-.52, .52):
            for i in range(14): a, b = i / 14 * 2 * pi, (i + 1) / 14 * 2 * pi; r.line(0x1a1a1e, (x + q + cos(a) * .33, y, z + .34 + sin(a) * .33), (x + q + cos(b) * .33, y, z + .34 + sin(b) * .33), .022)
            [r.line(0xb8b8bc, (x + q - cos(a) * .32, y, z + .34 - sin(a) * .32), (x + q + cos(a) * .32, y, z + .34 + sin(a) * .32), .005) for a in (0, .8, 1.6, 2.4)]
        P = dict(r=(x - .52, y, z + .34), b=(x - .06, y, z + .32), s=(x - .2, y, z + .85), h=(x + .36, y, z + .82), f=(x + .52, y, z + .34)); [r.line(c, P[u], P[v], .022) for u, v in ('rb', 'bs', 'sr', 'bh', 'sh', 'hf')]; r.b(0x2a2527, x - .22, y, z + .9, .24, .1, .05, False); r.line(0x2a2527, (x + .34, y - .22, z + .95), (x + .34, y + .22, z + .95), .018)
    C = (0xe94f37, 0x2f7d9a, 0xf0b840, 0x3f9a7a, 0xf2efe8, 0x7d3550)
    for i in range(3): bike(2.2 + i * 2.2, 2.4, .04, C[i]); r.e.solid(1.4 + i * 2.2, 3 + i * 2.2, -2.6, -2.2, 1)
    for i in range(6): bike(1.6 + (i % 3) * 2.4, r.D - .3, 1.2 + i // 3 * 1.35, C[i])
    r.b(0xe0b060, r.w - 2.4, r.D - .08, 1, 3.6, .05, 2, False); [r.b(pick((0x2a2527, 0xb83a2a, 0x8a8a8e)), r.w - 4 + i * .3, r.D - .13, 1.3 + (i * 5 % 4) * .38, .06, .03, .3, False) for i in range(11)]; r.b(0x8a5c38, r.w - 2.4, r.D - .6, .85, 3.6, .7, .08, True, 24); [r.b(0x3a3a3e, r.w - 2.4 + q, r.D - .6, .04, .1, .6, .8, False) for q in (-1.6, 1.6)]
    bike(r.w - 3, 4, .55, 0xf0b840); r.c(0x3a3a3e, r.w - 3.1, 4.2, .04, 1.3, .04, solid=True); [r.c(0x1a1a1e, r.w - .5, 1.6 + i * .1, .1, .75, .3, n=12) for i in range(0, 9, 3)]
def i_gallery(r):                                       # 画廊：白墙大画、中央雕塑、长凳
    def art(x, y, w, h, side=0):
        F = lambda c, a, b, u, v, o: r.pic(c, x + a, y - o, 1 + b, u, v) if not side else r.b(c, (r.w - .03 - o if side > 0 else .03 + o), y + a, 1 + b, .02, u, v, False)
        F(0x2a2527, 0, 0, w + .1, h + .1, .04); F(pick((0xf2ead8, 0xe0e6e8, 0xf0d8c8)), 0, .05, w, h, .055); [F(pick(MULTI), R(-w * .3, w * .3), .05 + R(0, h * .5), R(w * .15, w * .4), R(h * .15, h * .45), .06 + i * .004) for i in range(6)]
    [art(2.4 + i * 3.7, r.D - .02, 2.4, 1.9) for i in range(3)]; [art(0, y, 2, 1.6, q) for q in (-1, 1) for y in (2.6, 5.8)]
    x, y = r.w / 2, 4.2; r.c(0xf4f2ee, x, y, .04, .5, .8, n=20, solid=True)
    for i in range(30): a, b = i * .42, (i + 1) * .42; r.line(0xc8a050, (x + cos(a) * .5 * sin(i / 30 * pi), y + sin(a) * .5 * sin(i / 30 * pi), .5 + i * .07), (x + cos(b) * .5 * sin((i + 1) / 30 * pi), y + sin(b) * .5 * sin((i + 1) / 30 * pi), .57 + i * .07), .05)
    r.b(0x8a5c38, 3, 6.2, .4, 1.8, .45, .07, True, 24); [r.b(0x2a2527, 3 + q, 6.2, .04, .06, .4, .36, False) for q in (-.8, .8)]; r.b(0xf4f2ee, r.w - 1.6, 1.4, .04, 1.4, .5, 1.05)
def i_flower(r):                                        # 花店：花桶阶梯、藤蔓、冬青花环
    for i in range(3):
        r.b(0x6a7a5a, .9, 2 + i * .55, .04, 1.4, .55, .2 + i * .25); r.b(0x6a7a5a, r.w - .9, 2 + i * .55, .04, 1.4, .55, .2 + i * .25)
        for x in (.5, .95, 1.35, r.w - 1.35, r.w - .95, r.w - .5): r.c(0x9aa0a4, x, 2 + i * .55, .24 + i * .25, .55 + i * .25, .1, .14); r.leafy(x, 2 + i * .55, .58 + i * .25, .13, 9); r.leafy(x, 2 + i * .55, .72 + i * .25, .13, 14, pick((0xe94f6a, 0xf0b840, 0xf2efe8, 0xd070c0, 0xe0503a)))
    [r.leafy(R(.3, r.w - .3), R(1, r.D - .5), r.H - .9, .4, 14) for _ in range(12)]; r.b(0x8a5c38, r.w / 2, 5.4, .04, 2.6, .7, .95, True, 24); [r.leafy(r.w / 2 + cos(i / 12 * 6.28) * .5, r.D - .15, 2 + sin(i / 12 * 6.28) * .5, .1, 8, 0x2a6a48) for i in range(12)]; [r.o(0xd8302a, r.w / 2 + cos(i / 8 * 6.28) * .5, r.D - .28, 2.1 + sin(i / 8 * 6.28) * .5, .05, n=5, m=4) for i in range(8)]
def i_tea(r):                                           # 茶：榻榻米台、茶罐墙、柿子枝
    r.b(0xa87446, 3, 5.6, .04, 5.4, 3, .32, True, 24); [r.b(0xc8b878, 1.4 + i * 1.6, 5.6, .36, 1.5, 2.8, .03, False) for i in range(3)]; r.b(0x5a3a24, 3, 5.6, .39, 1.6, .8, .28, False); [r.c(0xb8c8b8, 2.6 + i * .3, 5.5, .67, .73, .035, .05) for i in range(4)]; r.o(0x3a3a3e, 3.6, 5.8, .77, .11, .11, .09); [r.b(0x7a2f2a, 3 + a, 5.6 + b, .39, .5, .5, .08, False) for a, b in ((-1.3, 0), (1.3, 0), (0, -.9))]
    def f(x, y, z): r.c(pick((0x2f5a48, 0x7a2f2a, 0xc8a050, 0xe9dfc8)), x, y, z, z + .26, .09, n=8); return .25
    r.wallshelf(f, (.9, 1.3, 1.7, 2.1, 2.5), 0x6a4228, 'back', 6); r.wallshelf(f, (.9, 1.3, 1.7, 2.1), 0x6a4228, 'right', 1.4); r.b(0x6a4228, 8.4, 5.4, .04, 2.6, .7, 1, True, 24); r.c(0xc8803a, 7.8, 5.4, 1.04, 1.4, .16, .12, 10)
    for i in range(7): a = (1 + i * .16, 7.6, .4 + i * .32); b = (1.16 + i * .22, 7.6 + R(-.2, .2), .72 + i * .34); r.line(0x4a3020, a, b, .03); r.o(0xf08030, b[0] + .1, b[1], b[2] - .1, .09, n=7, m=5)
    [r.o(0xffe0b0, x, 5.6, 3, .36, .36, .26, 12, 6, 1) for x in (1.8, 4.2)]
def i_aqua(r):                                          # 海洋馆：整墙水族箱、水母柱
    r.e.pane(0x16546e, 1, .4, r.w - .4, -r.D + .05, .6, 3.3); r.b(0x10202a, r.w / 2, r.D - .4, .04, r.w - .4, .8, .55); r.b(0x10202a, r.w / 2, r.D - .4, 3.3, r.w - .4, .8, .5, False); r.e.glass(.3, r.w - .3, -r.D + .8, .6, 3.3); r.e.solid(.2, r.w - .2, -r.D, -r.D + .8, 3)
    for _ in range(34): x, z = R(.8, r.w - .8), R(1, 3); y = r.D - R(.25, .65); c = pick((0xff8a30, 0xf0d040, 0xe94f6a, 0x70e0d0, 0xf2efe8)); q = pick((-1, 1)); r.o(c, x, y, z, .15, .04, .08, 7, 4); quad(c, 22, [r.e.p(x + q * .13, -y, z), r.e.p(x + q * .26, -y, z + .09), r.e.p(x + q * .26, -y, z - .09), r.e.p(x + q * .13, -y, z)])
    [r.leafy(R(.8, r.w - .8), r.D - .4, .6, .14, 12, pick((0x3f9a6a, 0xe0607a, 0x9a60c0))) for _ in range(14)]
    for x, y in ((3, 3.6), (r.w - 3, 3.6)):
        r.c(0x10202a, x, y, .04, .5, .62, n=18, solid=True); r.c(0x10202a, x, y, 3.2, r.H, .62, n=18); r.c(0x243a80, x, y, .5, .56, .55, n=18, k=1)
        for i in range(5): X, Y, Z = x + R(-.25, .25), y + R(-.25, .25), 1.1 + i * .42; r.o(pick((0xf0a0e0, 0xa0d0ff)), X, Y, Z, .13, .13, .1, 8, 5, 1); [r.line(0xe0c0ff, (X + q, Y, Z - .04), (X + q * 1.4, Y, Z - .34), .008) for q in (-.07, 0, .07)]
        for i in range(12): a = i / 12 * 2 * pi; b = (i + 1) / 12 * 2 * pi; GL.append([r.e.p(x + cos(a) * .6, -y - sin(a) * .6, .5), r.e.p(x + cos(b) * .6, -y - sin(b) * .6, .5), r.e.p(x + cos(b) * .6, -y - sin(b) * .6, 3.2), r.e.p(x + cos(a) * .6, -y - sin(a) * .6, 3.2)])
    r.b(0x1a4a5a, r.w / 2, 5.7, .04, 2, .6, 1); r.t('潜入深海', r.w / 2, 6, 3.6, .6, 0x70e0ff)
def i_pottery(r):                                       # 陶器：拉坯机、窑、器皿架
    def vase(x, y, z, c, s=1): r.c(c, x, y, z, z + .1 * s, .05 * s, .1 * s); r.c(c, x, y, z + .1 * s, z + .22 * s, .1 * s, .05 * s); r.c(c, x, y, z + .22 * s, z + .28 * s, .05 * s, .065 * s)
    C = (0x8fb0a0, 0x5a7a8a, 0xe0d4c0, 0xb07050, 0x3a4a50)
    def f(x, y, z): c = pick(C); vase(x, y, z, c, R(.8, 1.25)) if random.random() < .6 else r.c(c, x, y, z, z + .1, .06, .13, 10); return .33
    r.wallshelf(f, (.6, 1.05, 1.5, 1.95, 2.4), 0xb08858); r.wallshelf(f, (.6, 1.05, 1.5, 1.95), 0xb08858, 'left', 1.4)
    for x in (4.4, 7): r.b(0x8a8a86, x, 3.4, .04, .9, .9, .55); r.c(0x5a5a5e, x, 3.4, .59, .63, .3, n=16); vase(x, 3.4, .63, 0xc09070, 1.2); r.stool(x, 4.3, 0xb08858)
    r.c(0xb06a4a, r.w - 1.5, r.D - 1.5, .04, 1.7, 1, .9, 18, True, 20); r.o(0xb06a4a, r.w - 1.5, r.D - 1.5, 1.7, .9, .9, .6, 16, 6); r.b(0x2a1510, r.w - 1.7, r.D - 2.5, .5, .6, .1, .7, False); r.b(0xff7a20, r.w - 1.7, r.D - 2.56, .55, .45, .02, .3, False, 1); r.b(0xb08858, 5.7, 6, .04, 2.6, .7, .9, True, 24); [vase(5 + i * .5, 6, .94, C[i], 1.1) for i in range(4)]
def i_dessert(r):                                       # 甜品：粉色冰淇淋、旋转蛋糕、棋盘地
    [(r.c(0xe0a860, x, 1.7, .04, 1.3, .06, .42, 12, True), [r.o(c, x, 1.7, 1.4 + i * .42, .46 - i * .08, n=10, m=6) for i, c in enumerate((0xf8b0c0, 0xfff0d8, 0x9ae0c8))], r.o(0xe02a3a, x, 1.7, 2.55, .13)) for x in (1.5,)]
    r.b(0xf8c0cc, r.w / 2 + 1, 5.6, .04, 6, .8, 1.02, True, 25); r.b(0xffffff, r.w / 2 + 1, 5.6, 1.06, 6.2, .95, .05, False)
    for i in range(6): x = r.w / 2 - 1.3 + i * .92; c = pick((0xf8b0c0, 0x6a3a24, 0xfff0d8, 0x9ae0c8, 0xe8c050)); r.c(0xffffff, x, 5.6, 1.11, 1.2, .05); r.c(0xffffff, x, 5.6, 1.2, 1.22, .24, n=14); r.c(c, x, 5.6, 1.22, 1.42, .19, n=14); [r.o(0xe02a3a, x + cos(a) * .13, 5.6 + sin(a) * .13, 1.45, .035, n=5, m=4) for a in (0, 1.25, 2.5, 3.75, 5)]
    for x, y in ((4.4, 2.6), (7, 3.2), (9.6, 2.4)): r.c(0xffffff, x, y, .72, .76, .42, n=16, solid=True); r.c(0xe8c050, x, y, .04, .72, .04); r.chair(x - .75, y, 0xf8b0c0); r.chair(x + .75, y, 0x9ae0c8)
    for i in range(9): r.o((0xf8b0c0, 0xffffff, 0x9ae0c8)[i % 3], 1 + i * (r.w - 2) / 8, r.D - .5, 3 + (i % 2) * .4, .32, k=22)
    r.e.pane(0xf8d0d8, 22, 0, r.w, -r.D + .04, 0, r.H); r.t('今日份甜', r.w / 2 + 1, r.D - .15, 2.2, .7, 0xff6a90)
def i_music(r):                                         # 乐器：吉他墙、三角钢琴、鼓
    for i in range(9):
        x, z, c = .9 + i * 1.05, 1.5 + (i % 2) * .5, pick((0xc8802a, 0x8a2a1a, 0x2a2527, 0xe0b060, 0x2f6a7a)); r.o(c, x, r.D - .16, z, .19, .06, .2, 10, 6); r.o(c, x, r.D - .16, z + .27, .14, .06, .14, 10, 6); r.o(0x14100c, x, r.D - .23, z + .1, .06, .01, .06); r.b(0x4a2a1a, x, r.D - .2, z + .35, .05, .04, .62, False); r.b(0x2a1a14, x, r.D - .2, z + .97, .08, .04, .15, False)
    x, y = 3.4, 3.6; r.b(0x14141a, x, y, .7, 1.5, 1, .3); r.o(0x14141a, x + .1, y + .8, .85, .65, .9, .15, 14, 5); r.b(0xf4f2ee, x, y - .55, .8, 1.3, .16, .04, False); [r.b(0x14141a, x - .55 + i * .12, y - .52, .84, .05, .1, .03, False) for i in range(10)]; [r.c(0x14141a, x + a, y + b, .04, .7, .05) for a, b in ((-.6, -.3), (.6, -.3), (.1, 1.3))]; quad(0x1a1a20, 22, [r.e.p(x - .7, -y - .1, 1), r.e.p(x - .7, -y - 1.5, 1), r.e.p(x + .3, -y - 1.5, 1.8), r.e.p(x + .3, -y - .1, 1.8)]); r.b(0x14141a, x, y - 1.25, .42, .9, .35, .08, False); r.e.solid(x - .5, x + .6, -y - 1.6, -y + 1.2, 1)
    x, y = 8, 4.6; r.o(0xb83a2a, x, y, .45, .4, .28, .4, 14, 8); [r.c(0xb83a2a, x + a, y + b, z, z + .22, .2, n=12) for a, b, z in ((-.25, .1, .85), (.25, .1, .85), (-.7, -.2, .5), (.7, -.1, .4))]; [(r.c(0xe0b84a, x + q, y + .2, 1.35, 1.37, .26, n=14), r.c(0x8a8a8e, x + q, y + .2, .04, 1.35, .015, n=4)) for q in (-.8, .8)]; CIRC.append((*r.e.p(x, -y, 0)[:2], .9)); r.b(0x6a4228, r.w - 1.2, 1.5, .04, 1.4, .5, 1, True, 24)

# ====================== 外立面（照实景归类） ======================
def fins(e, c, s0, s1, z0, z1, step, d0=.05, d1=.4, w=.06): n = max(1, round((s1 - s0) / step)); [e.box(c, 0, s0 + (i + .5) * (s1 - s0) / n - w / 2, s0 + (i + .5) * (s1 - s0) / n + w / 2, d0, d1, z0, z1, False) for i in range(n)]
def lou(e, c, z0, z1, step, d=.35, k=0): n = int((z1 - z0) / step); [e.box(c, k, 0, e.L, 0, d, z0 + i * step, z0 + i * step + step * .55, False) for i in range(n)]
def grid(e, c, s0, s1, z0, z1, ns, nz, d=0, w=.05): [e.box(c, 22, s0 + (s1 - s0) * i / ns - w, s0 + (s1 - s0) * i / ns + w, d - .05, d + .1, z0, z1) for i in range(ns + 1)]; [e.box(c, 22, s0, s1, d - .05, d + .1, z0 + (z1 - z0) * i / nz - w, z0 + (z1 - z0) * i / nz + w) for i in range(nz + 1)]
WARM = (0xe8a868, 0xf0c890, 0xc88a50, 0x2c3440, 0x2c3440)
def wins(e, s0, s1, z0, z1, ns, nz, d=.02): [e.pane(pick(WARM), 21, s0 + (s1 - s0) * i / ns + .06, s0 + (s1 - s0) * (i + 1) / ns - .06, d, z0 + (z1 - z0) * j / nz + .06, z0 + (z1 - z0) * (j + 1) / nz - .06) for i in range(ns) for j in range(nz)]
def up_stone(e, H, h, c, col=0xcfcac0, box=8.6):        # 浅色石材 + 黑框两层高玻璃盒子
    a, b = 1.6, e.L - 1.1; e.pane(col, 10, 0, e.L, 0, H, h); wins(e, a, b, H + .5, box, max(3, round((b - a) / 2.2)), 2, .3); grid(e, 0x1c1b1e, a, b, H + .5, box, max(3, round((b - a) / 2.2)), 2, .32, .06); e.box(0x1c1b1e, 22, a - .1, b + .1, 0, .62, box, box + .3); e.box(0x1c1b1e, 22, a - .1, b + .1, 0, .62, H, H + .5); [e.box(0x1c1b1e, 22, q - .1, q + .1, 0, .6, H, box) for q in (a, b)]
def up_slat(e, H, h, c, col=0xa8d8c4):                  # 通体竖向格栅盒子，内透光
    t = min(h, 12.5); e.pane(0xd8f0e4 if col == 0xa8d8c4 else col, 21, .2, e.L - .2, .1, H + .1, t); fins(e, col, .1, e.L - .1, H, t, .34, .1, .55, .05); [e.box(col, 0, 0, e.L, 0, .6, z, z + .18) for z in (H, t)]; t < h and (e.pane(0x55585e, 10, 0, e.L, 0, t, h), wins(e, .5, e.L - .5, t + .6, h - .4, max(2, round(e.L / 2.4)), 1))
def up_blue(e, H, h, c, col=0x6d8296): t = min(h, 13); [wins(e, 0, e.L, z, min(z + 3.6, t), max(2, round(e.L / 1.9)), 1) for z in (H + .3 + i * 3.8 for i in range(int((t - H) / 3.8) or 1))]; fins(e, col, 0, e.L, H, t, .7, .05, .6, .09); e.box(0x8a949c, 0, 0, e.L, 0, .65, H, H + .3); e.box(0x8a949c, 0, 0, e.L, 0, .65, t - .3, t); t < h and e.pane(0xb8b4ac, 10, 0, e.L, 0, t, h)
def up_bronze(e, H, h, c, col=0x5f4335): e.pane(0x2a1c16, 22, 0, e.L, 0, H, h); lou(e, col, H, h - 1.6, .42, .4); e.pane(0xf0c890, 21, 0, e.L, .05, h - 1.6, h - .3); e.box(col, 0, 0, e.L, 0, .55, h - .3, h)
def up_collage(e, H, h, c, col=0):                      # 彩色拼贴墙
    e.pane(0x2c2a2e, 22, 0, e.L, 0, H, h); x = 0; C = (0xe0b038, 0xc8423a, 0x2f7d74, 0xe8dcc8, 0xd87a8a, 0x3f5f9a, 0xe07a3a)
    while x < e.L - .4:
        w = min(R(1.6, 3.4), e.L - x); z = H + .1
        while z < h - .3: q = min(R(1.4, 3), h - z); a = pick(C); e.box(a, 22, x + .05, x + w - .05, 0, R(.12, .4), z, z + q - .1, False); random.random() < .4 and e.pane(pick(C), 22, x + w * .25, x + w * .7, .43, z + q * .25, z + q * .7); z += q
        x += w
def up_portal(e, H, h, c, col=0xc02a26):                # 深色玻璃 + 彩色大门框
    t = min(h, 11.5); wins(e, .4, e.L - .4, H + .4, t - .5, max(3, round(e.L / 1.8)), 3); grid(e, 0x2a2c32, .4, e.L - .4, H + .4, t - .5, max(3, round(e.L / 1.8)), 3); e.box(0xf0eeea, 22, 0, e.L, 0, .8, t - .5, t); [e.box(0xf0eeea, 22, *q, 0, .8, 0, t) for q in ((0, .35), (e.L - .35, e.L))]; e.box(col, 22, .35, e.L - .35, 0, .75, H - .1, H + 1.15); t < h and e.pane(0x4c4f56, 10, 0, e.L, 0, t, h)
def up_led(e, H, h, c, col=0xd0704a): t = min(h, 13); e.pane(0x26272c, 10, 0, e.L, 0, H, h); e.box(0x14151a, 22, .9, e.L - .9, 0, .45, H + 1.3, t); e.pane(col, 27, 1.1, e.L - 1.1, .47, H + 1.5, t - .2); fins(e, 0x3a3c42, 0, .9, H, t, .3); fins(e, 0x3a3c42, e.L - .9, e.L, H, t, .3)
def up_wood(e, H, h, c, col=0xa8733f): t = min(h, 11); e.pane(0xe8a868, 21, 0, e.L, .02, H, t); fins(e, col, 0, e.L, H, t, .5, .05, .5, .1); [e.box(0x3a2a20, 0, 0, e.L, 0, .55, z, z + .22) for z in (H, (H + t) / 2, t)]; t < h and e.pane(0xc4bfb4, 10, 0, e.L, 0, t, h)
def up_pleat(e, H, h, c, col=0xd8c8a8):                 # 金色折板，夜里打亮
    t = min(h, 14); n = round(e.L / .9); w = e.L / n
    for i in range(n): quad(col, 22, [e.p(i * w, .05, H), e.p((i + .5) * w, .5, H), e.p((i + .5) * w, .5, t), e.p(i * w, .05, t)]); quad(col, 22, [e.p((i + .5) * w, .5, H), e.p((i + 1) * w, .05, H), e.p((i + 1) * w, .05, t), e.p((i + .5) * w, .5, t)])
    e.box(0xffd890, 1, 0, e.L, .5, .56, H, H + .08); t < h and e.pane(0xb8b4ac, 10, 0, e.L, 0, t, h)
def up_sand(e, H, h, c, col=0xd2b48c):                  # 水广场楼：米色竖板、玻璃、绿墙相间
    fl = [H + (h - H) * i / 3 for i in range(4)]
    for z0, z1 in zip(fl, fl[1:]):
        s = 0
        while s < e.L - .05:
            w = min(pick((.7, .9, 1.4)), e.L - s); q = random.random(); w = e.L - s if e.L - s - w < .5 else w
            if q < .5: e.box(pick((col, 0xc4a478, 0xdcc4a0)), 22, s + .03, s + w - .03, 0, .16, z0 + .12, z1, False)
            elif q < .78: e.pane(pick(WARM), 21, s + .04, s + w - .04, .03, z0 + .12, z1)
            else: e.pane(0x3f7a3a, 28, s + .02, s + w - .02, .1, z0 + .12, z1)
            s += w
        e.box(0x6a6058, 22, 0, e.L, 0, .24, z0, z0 + .14)
# 首层门面
def front(e, H, st, name, sc, door):
    L = e.L; fr = dict(bar=0x3a2218, white=0xf0eeea, wood=0x8a5c38, brass=0xb08a50).get(st, 0x1c1b1e); a, b = .35, L - .35; dl, dr = door - 1.05, door + 1.05
    for s0, s1 in ((0, a), (b, L)): e.box(fr if st != 'arch' else 0x9a5540, 22 if st != 'arch' else 20, s0, s1, -.3, .12, 0, H)
    if st == 'arch':                                    # 砖拱（里巷常见）
        n = max(3, round(L / 3.4)); w = L / n; door = (round(door / w - .5) + .5) * w; dl, dr = door - 1.05, door + 1.05
        for i in range(n):
            x0, x1 = i * w, (i + 1) * w; m = (x0 + x1) / 2; r = w / 2 - .4
            for s0, s1 in ((x0, x0 + .4), (x1 - .4, x1)): e.box(0x9a5540, 20, s0, s1, -.3, .15, 0, H)
            zc = H - r - .25
            for j in range(10): t0, t1 = j / 10 * pi, (j + 1) / 10 * pi; p0, p1 = (m + cos(t0) * r, zc + sin(t0) * r), (m + cos(t1) * r, zc + sin(t1) * r); quad(0x9a5540, 20, [e.p(p0[0], .15, p0[1]), e.p(p0[0], .15, H), e.p(p1[0], .15, H), e.p(p1[0], .15, p1[1])], [p0, (p0[0], H), (p1[0], H), p1]); quad(0x7a4030, 22, [e.p(p0[0], .15, p0[1]), e.p(p1[0], .15, p1[1]), e.p(p1[0], -.3, p1[1]), e.p(p0[0], -.3, p0[1])])
            if abs(m - door) > .1: e.glass(x0 + .4, x1 - .4, -.1, .5, H - .3); e.box(fr, 22, x0 + .4, x1 - .4, -.2, .1, 0, .5)
    else:
        sill = .7 if st in ('wood', 'bar') else .12
        for s0, s1 in ((a, dl), (dr, b)):
            if s1 - s0 < .3: continue
            e.glass(s0, s1, -.08, sill, H - .1); e.box(fr, 24 if st == 'wood' else 22, s0, s1, -.2, .06, 0, sill); n = max(1, round((s1 - s0) / (1.1 if st in ('wood', 'bar') else 2.4))); [e.box(fr, 22, s0 + (s1 - s0) * i / n - .035, s0 + (s1 - s0) * i / n + .035, -.14, .04, sill, H) for i in range(n + 1)]
            st in ('wood', 'bar') and e.box(fr, 22, s0, s1, -.12, .03, 2.5, 2.58)
        e.glass(dl, dr, -.08, 2.75, H - .1); e.box(fr, 22, dl, dr, -.16, .06, 2.62, 2.75)
    for q, s in ((-1, dl), (1, dr)):                    # 敞开的门扇
        GL.append([e.p(s, -.1, .1), e.p(s + q * .12, -1, .1), e.p(s + q * .12, -1, 2.55), e.p(s, -.1, 2.55)]); e.box(0xb08a50, 22, s + q * .1 - .02, s + q * .1 + .02, -.9, -.86, .9, 1.4); e.box(fr, 22, s + q * .12 - .02, s + q * .12 + .02, -1.03, -.98, .04, 2.58); quad(fr, 22, [e.p(s, -.1, 2.52), e.p(s + q * .12, -1, 2.52), e.p(s + q * .12, -1, 2.6), e.p(s, -.1, 2.6)])
    e.box(0x2a2527, 22, dl + .2, dr - .2, .15, 1.15, .03, .05); e.box(fr, 22, 0, L, -.3, .16, H - .12, H + .02)
    e.solid(0, dl, -.3, .05, H); e.solid(dr, L, -.3, .05, H); return door
UP = dict(stone=up_stone, slat=up_slat, blue=up_blue, bronze=up_bronze, collage=up_collage, portal=up_portal, led=up_led, wood=up_wood, pleat=up_pleat, sand=up_sand)
def shop(e, name, inside, up, h, H=4.5, D=9, st='', col=None, floor=(0x9a7450, 24), wall=0xe6ddd0, sc=0xffe6c0, lamp=(1, .82, .58), door=None, keep=('店员', '欢迎光临。'), at=None, sz=.62, ss=None):
    global RM; L = e.L; door = front(e, H, st, name, sc, door or L / 2); r = Room(e, L, D, H - .15); P = e.p
    quad(floor[0], floor[1], [P(0, -.0, .04), P(L, 0, .04), P(L, -D, .04), P(0, -D, .04)], [(0, 0), (L, 0), (L, D), (0, D)]); quad(0xd8d2c8 if wall != 0x1a2a34 else 0x10181e, 22, [P(0, -.1, H - .13), P(L, -.1, H - .13), P(L, -D, H - .13), P(0, -D, H - .13)]); e.pane(wall, 22, 0, L, -D, 0, H)
    for s in (.05, L - .05): quad(wall, 22, [P(s, 0, 0), P(s, -D, 0), P(s, -D, H), P(s, 0, H)])
    e.solid(0, L, -D - .3, -D, H); e.solid(-.12, .12, -D, 0, H); e.solid(L - .12, L + .12, -D, 0, H)
    c = [P(s, d, 0) for s in (0, L) for d in (.7, -D)]; ROOMS.append((min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c), H - .15, name, *P(door, 0, 0)[:2], *e.n, 0, 0))
    RM = len(ROOMS); inside(r); RM = 0; lum = sum((wall >> k & 255) + (floor[0] >> k & 255) for k in (0, 8, 16)) / 1530; amb = .66 - .38 * lum; nx = max(1, round(L / 4)); ny = max(1, round(D / 4.5))
    for i in range(nx):
        for j in range(ny): x, y = (i + .5) * L / nx, (j + .5) * D / ny; e.box(0xfff0d8, 1, x - .45, x + .45, -y - .06, -y + .06, H - .2, H - .15); X, Y, _ = P(x, -y, 0); light(X, Y, 5.4, lamp, amb)
    kw = {} if col is None else dict(col=col); UP[up](e, H, h, None, **kw); X, Y, _ = P(L / 2, 2, 0); light(X, Y, 6.5, lamp, .5)
    if up == 'portal': sign(name, e, L / 2, .8, H + .5, .8, 0xffffff)
    elif up == 'stone': sign(name, e, L / 2, .68, H + .25, .42, sc)
    elif up == 'led': sign(name, e, L / 2, .3, H + .65, .75, sc)
    else: ss = ss or L / 2; e.box(0x1c1b1e, 22, ss - len(name) * sz * .62, ss + len(name) * sz * .62, .1, .72, H + .28, H + .42 + sz * 1.25); sign(name, e, ss, .75, H + .38 + sz * .62, sz, sc)
    sx, sy = at or (L / 2, D - 2); X, Y, _ = P(sx, -sy, 0); KEEP.append((keep[0], keep[1], X, Y, atan2(e.n[0], -e.n[1])))
    X, Y, _ = P(door, -.2, 0); return r

# ---------- 24 间店 ----------
def E(a, b): return Edge(a, b)
def row(a, b, units):                                   # 从 a 到 b 依次排店，宽度按比例缩放
    e = E(a, b); t = sum(u[0] for u in units); s = 0
    for w, f in units: w = w * e.L / t; f(e.sub(s, s + w)); s += w
W1 = (0x9a7450, 24); TILE = (0xcfcac2, 25); DARK = (0x4a4a50, 25); K = lambda *a, **k: (lambda e: shop(e, *a, **k))
def up_gate(e, H, h, c, col=0x8a6a48): s0 = e.L - 3.98; [e.pane(col, 24, *q) for q in ((0, s0, 0, H, 11), (s0, e.L, 0, 9.35, 11), (s0, e.L, 0, H, 5.1))]; e.pane(0xb8b4ac, 10, 0, e.L, 0, 11, h); fins(e, 0xa8733f, 0, s0, H, 11, .5, .02, .4, .1)
UP['gate'] = up_gate
# 南侧（Mall 一侧，自东向西）
shop(E((-2.89, 10.19), (-16.81, 10.07)), '白描', i_cloth, 'stone', 29, H=4.6, floor=(0xd8d0c4, 25), wall=0xe8e0d4, keep=('苏苏', '外套可以试，试衣间在帘子后面。'), at=(3, 8.4))
row((57.62, 13.47), (50.11, 13.41), [(7.5, K('南风咖啡', i_coffee, 'gate', 29, st='wood', floor=(0x8a8d8a, 25), wall=0xe0d6c4, keep=('阿南', '热可可刚煮好，外面冷，先暖暖手。'), at=(3.2, 6), sz=.42, ss=1.8))])
row((50.11, 13.41), (-2.92, 13.03), [
    (14, K('跳跳球鞋', i_sneaker, 'portal', 29, floor=(0xc08a54, 24), wall=0x26262a, lamp=(1, .9, .8), keep=('阿跃', '地上是半个球场，新鞋可以跑两步试试。'), at=(10.5, 7.4))),
    (12, K('星幕影院', i_cinema, 'led', 29, floor=DARK, wall=0x3a1a22, lamp=(1, .66, .5), sc=0xffd070, keep=('售票员', '下一场是《雪夜列车》，爆米花要甜的还是咸的？'), at=(4.4, 7.3))),
    (14, K('木木书房', i_books, 'wood', 29, st='wood', wall=0x5a3a24, col=0x7a5230, keep=('木木', '台阶上可以坐着看，看多久都行。'), at=(2, 1.9))),
    (13, K('鲸尾香氛', i_perfume, 'pleat', 29, st='brass', floor=(0x2c2a30, 25), wall=0x3a343c, lamp=(1, .7, .5), sc=0xffe0b0, keep=('小鲸', '这瓶是雪松和橙子，像今晚的味道。'), at=(6.5, 7.1)))])
row((91.15, 13.71), (57.62, 13.47), [
    (12, K('山野户外', i_outdoor, 'blue', 43, wall=0xc8bfa8, keep=('大山', '帐篷刚搭好，里面那盏灯是样品。'), at=(8.6, 7))),
    (10, K('拾光眼镜', i_glasses, 'slat', 43, st='white', col=0xe4e6ea, floor=(0xe0dedb, 25), wall=0xf4f2ee, lamp=(.92, .96, 1), keep=('拾光', '来，看看视力表最上面那个字母。'), at=(5, 7.4))),
    (11.5, K('云朵玩具', i_toys, 'collage', 43, st='white', floor=(0xe0c890, 24), wall=0xbfe0ea, keep=('云朵', '小火车今天歇着，大熊是店里的老大。'), at=(8.9, 2.1)))])
shop(E((120.34, 13.92), (112.33, 13.87)), '半盏酒馆', i_bar, 'portal', 43, st='bar', col=0x1f4a3a, floor=(0x5a3a28, 24), wall=0x3a2620, lamp=(1, .58, .32), keep=('老半', '热红酒，加肉桂和橙片。小朋友只能喝姜茶。'), at=(4, 7))
# 北侧（自西向东）
shop(E((-39.38, 29.9), (-21.88, 30.15)), '暖暖锅', i_hotpot, 'bronze', 11, D=9.5, st='bar', floor=(0x5a4038, 25), wall=0x7a3a2a, lamp=(1, .6, .36), sc=0xffb060, keep=('暖姐', '两位？铜锅刚端上来，汤底是番茄和菌菇。'), at=(1.6, 8.9))
row((-11.22, 30.56), (50.11, 30.98), [
    (12, K('白昼唱片', i_record, 'stone', 16, col=0x4a4c52, floor=(0x7a5a40, 24), wall=0x3f4a4e, lamp=(1, .78, .56), keep=('老白', '想听哪张自己放，记得把唱针抬起来。'), at=(2.4, 1.5))),
    (13, K('松果面包', i_bakery, 'slat', 16, st='wood', floor=(0xc8b090, 25), wall=0xf0e4cc, keep=('松果', '栗子包五分钟后出炉，要不要等一等？'), at=(5, 6.4))),
    (11, K('夜航相机', i_camera, 'portal', 16, col=0xe0a820, floor=DARK, wall=0x34363c, lamp=(1, .74, .5), keep=('夜航', '绳子上晾的都是这条街的照片。'), at=(8, 7.6))),
    (13, K('山雀单车', i_bikes, 'collage', 16, floor=(0x8a8a86, 25), wall=0xd8d4cc, keep=('山雀', '爆胎了？推进来，十分钟修好。'), at=(8.6, 5.2))),
    (12.3, K('棱镜画廊', i_gallery, 'stone', 16, col=0xeceae4, st='white', floor=(0xb0aca4, 25), wall=0xf6f4f0, lamp=(1, .97, .92), keep=('馆员', '中间那件叫《上升的雪》，可以绕着看。'), at=(10.7, 2.1)))])
row((61.94, 31.38), (108.47, 31.86), [
    (11, K('雪柿茶铺', i_tea, 'sand', 21, st='wood', floor=(0x8a6a48, 24), wall=0xe4d8c0, keep=('雪柿', '脱了鞋上来坐，柿子茶不苦。'), at=(8.4, 6.2))),
    (12, K('潮汐海洋馆', i_aqua, 'sand', 21, floor=(0x22343e, 25), wall=0x1a2a34, lamp=(.3, .7, 1), sc=0x80e8ff, keep=('潮汐', '两边的柱子里是水母，轻一点说话。'), at=(6, 6.6), sz=.56)),
    (11.5, K('青瓦陶器', i_pottery, 'sand', 21, st='arch', floor=(0xa89880, 25), wall=0xe0d4c0, keep=('青瓦', '拉坯机空着，想试试就坐下。'), at=(5.7, 6.9), door=5.7)),
    (12, K('一间甜品', i_dessert, 'sand', 21, st='white', floor=(0xf4dce0, 25), wall=0xfbeef0, lamp=(1, .84, .84), sc=0xff90b0, keep=('甜甜', '草莓的卖完了，巧克力还有两块。'), at=(7, 6.8)))])
shop(E((112.17, 31.9), (122.87, 32.01)), '风铃乐器', i_music, 'sand', 21, st='brass', wall=0xd8c4a8, keep=('风铃', '钢琴是调好的，弹一首圣诞歌吧。'), at=(9.5, 2.3))

# ====================== 楼体 ======================
ALL = S['buildings']; SHOPE = [(E(a, b)) for a, b in ()]
def inside(q, p):
    r = False
    for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
        if (y1 > q[1]) != (y2 > q[1]) and q[0] < (x2 - x1) * (q[1] - y1) / (y2 - y1) + x1: r = not r
    return r
def ccw(p): return p if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(p, p[1:] + p[:1])) > 0 else p[::-1]
def tris(p):                                            # 耳切，屋顶用
    p = ccw(p)[:]; out = []; g = 0
    while len(p) > 3 and g < 900:
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; g += 1; A = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if A > 1e-6 and not any(inside(q, [a, b, c]) for q in p if q not in (a, b, c)): out.append((a, b, c)); p.pop(i); break
            if A <= 1e-6 and abs(A) < 1e-6: p.pop(i); break
        else: break
    return out + [tuple(p[:3])]
FRONTS = ((-50.4, -23.2, 11, 12), (-16.9, 57.7, 10, 13.6), (57.5, 108.7, 13.4, 13.9), (112.3, 120.4, 13.8, 14), (-39.5, -21.8, 29.8, 30.2), (-11.3, 55.3, 30.5, 31.1), (61.9, 108.6, 31.3, 31.9), (112.1, 122.9, 31.8, 32.1))
for b in ALL:
    if b['id'] == 533679882: continue                       # 优衣库，见 mall.py
    p = ccw([tuple(a) for a in b['p']]); h, z0 = b['h'], b['base']; tall = h > 60; bid = b['id']; core = not tall and any(-70 < x < 185 and 5 < y < 92 for x, y in p)
    [quad(0x8d8a86, 0, [(*t[0], h), (*t[1], h), (*t[2], h), (*t[2], h)]) for t in tris(p)]; z0 > 1 and [quad(0x6a6058, 22, [(*t[0], z0), (*t[1], z0), (*t[2], z0), (*t[2], z0)]) for t in tris(p)]
    for a, c in zip(p, p[1:] + p[:1]):
        L = math.dist(a, c)
        if L < .05: continue
        e = E(a, c); m = e.p(L / 2, .4, 0); cover = max([o['h'] for o in ALL if o is not b and o['base'] == 0 and inside(m[:2], o['p'])] or [0]); lo = max(z0, cover)
        if lo >= h: continue
        if any(x0 <= min(a[0], c[0]) and max(a[0], c[0]) <= x1 and y0 <= m[1] - e.n[1] * .4 <= y1 for x0, x1, y0, y1 in FRONTS) and abs(e.n[1]) > .9 and bid != 782886841: continue
        if tall or b['kind'] == 'apartments': e.pane((0x3c4a5e, 0x44505c, 0x38485a)[bid % 3] if b['glass'] or b['kind'] != 'apartments' else 0x8a8078, 26, 0, L, 0, lo, h); continue
        if not core: e.pane(0xb0aaa0, 10, 0, L, 0, lo, h); L > 6 and [wins(e, 1, L - 1, z, z + 2.2, max(1, round(L / 4)), 1) for z in (lo + 1.4 + i * 4.6 for i in range(int((h - lo) / 4.6)))]; continue
        if (min(a[0], c[0]) > 108.4 and max(a[0], c[0]) < 112.4 and 13 < m[1] < 33) or (bid == 533679847 and min(a[0], c[0]) > 50 and m[1] < 31.5): continue   # 桥洞
        if bid == 782886841:                            # 华为：白色飘带玻璃馆
            q = abs(e.n[1]) > .9 and e.n[1] > 0
            if L < 26 or abs(e.n[1]) < .9: e.glass(0, L, 0, .1, 4.6); grid(e, 0xe8e8e8, 0, L, .1, 4.4, max(1, round(L / 2.6)), 1, .02, .03)
            e.glass(0, L, 0, 5.4, 9.8); grid(e, 0x6a6e74, 0, L, 5.45, 9.8, max(1, round(L / 2.8)), 1, .02, .025)
            for zc, o in ((4.7, 1.3), (9.8, 1.9)):
                g = [(0, 0), (o, .25), (o, .5), (0, .75)]; e0, e1 = e.p(0, 0, 0), e.p(L, 0, 0); pr = E(p[p.index(a) - 1], a); nx = E(c, p[(p.index(c) + 1) % len(p)]); mit = lambda u, v: ((u[0] + v[0]) / (1 + u[0] * v[0] + u[1] * v[1]), (u[1] + v[1]) / (1 + u[0] * v[0] + u[1] * v[1])); m0, m1 = mit(pr.n, e.n), mit(e.n, nx.n)
                for (d0, h0), (d1, h1) in zip(g, g[1:]): quad(0xf6f5f2, 22, [(a[0] + m0[0] * d0, a[1] + m0[1] * d0, zc + h0), (c[0] + m1[0] * d0, c[1] + m1[1] * d0, zc + h0), (c[0] + m1[0] * d1, c[1] + m1[1] * d1, zc + h1), (a[0] + m0[0] * d1, a[1] + m0[1] * d1, zc + h1)])
            continue
        if bid in (1268947094, 1268947091): e.pane(0x3a2a24, 22, 0, L, 0, lo, min(4.5, h)); up_bronze(e, max(4.5, lo), h, None); lo < 1 and wins(e, 0, L, .4, 4.1, max(1, round(L / 2.4)), 1); continue
        if bid in (1268947103, 1268947095): lo < 4 and wins(e, .3, L - .3, .2, 4.3, max(1, round(L / 2.6)), 1); up_sand(e, max(4.5, lo), h, None); continue
        e.pane((0xb8b4ac, 0x8d8a88, 0xc4bfb4)[bid % 3], 10, 0, L, 0, lo, h)
        if L > 5: [wins(e, 1, L - 1, z, z + 2.4, max(1, round(L / 3.2)), 1) for z in (lo + 1 + i * 4.8 for i in range(int((h - lo) / 4.8)))]; h > 20 and lo < 25 and e.box(0xffd890, 1, 0, L, 0, .08, h - .3, h - .2)
# Mall 高层：打亮的金色折板（实景里面向深南大道和高街一侧）
for a, c in (((50, 13.4), (22, 13.2)),): e = E(a, c); e.pane(0xe0b868, 21, 1, e.L - 1, .06, 17, 27); fins(e, 0xd8b878, 1, e.L - 1, 17, 27, 1.2, .05, .5, .12)
def bridge(p):
    p = ccw([tuple(a) for a in p]); [quad(0xd8d6d2, 0, [(*t[0], z), (*t[1], z), (*t[2], z), (*t[2], z)]) for t in tris(p) for z in (5.36, 9.25)]
    for a, c in zip(p, p[1:] + p[:1]):
        e = E(a, c); e.box(0xf0eeea, 22, 0, e.L, -.1, .1, 5.1, 5.7); e.box(0xf0eeea, 22, 0, e.L, -.1, .1, 9, 9.35)
        if e.L > 6: e.glass(0, e.L, 0, 5.7, 9); grid(e, 0x5a5e66, 0, e.L, 5.7, 9, round(e.L / 2), 1, 0, .03); [bulb(*e.p(s * .3, .16, 5.2), .04) for s in range(int(e.L / .3))]; sign('圣诞快乐', e, e.L / 2, .16, 7.4, 1.1, 0xffc060)
[bridge(p) for p in S['bridges']]

# ====================== 街面（照实景：沥青 + 双黄线 + 浅色人行道） ======================
def flat(c, k, x0, x1, y0, y1, z): quad(c, k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
Y0, Y1 = 18.3, 26.3; YC = (Y0 + Y1) / 2
flat(0xa8a6a4, 5, -64, 124, 9, 33, .025); flat(0x3a3b40, 6, -64, 123, Y0, Y1, .04); [flat(0xe0b030, 22, -48, 123, YC + q, YC + q + .11, .05) for q in (-.2, .1)]; [flat(0xd8d4cc, 22, -48, 123, y, y + .28, .0625) for y in (Y0 - .28, Y1)]
[flat(0xe8e6e2, 22, -58.5 + i * .95, -58 + i * .95, Y0, Y1, .05) for i in range(7)]; GSIGN.append(('圣诞快乐', -35.5, YC, 2.6, 0xe8e6e2)); flat(0x9a9894, 5, 123, 178, 14, 84, .025)
def flowerbed(x, y, w=2.2, d=1.1):
    e = E((x - w / 2, y - d / 2), (x + w / 2, y - d / 2)); e.box(0xb8b4ae, 0, 0, w, -d, 0, 0, .38); SOLID.append((x - w / 2, y - d / 2, x + w / 2, y + d / 2, .4)); [leaf(x + R(-w, w) * .45, y + R(-d, d) * .42, .42 + R(0, .16), R(.1, .17)) for _ in range(26)]; [leaf(x + R(-w, w) * .45, y + R(-d, d) * .42, .54 + R(0, .1), R(.07, .12), pick((0xd8302a, 0xe0483a, 0xf0e8dc))) for _ in range(24)]
def tree(x, y, s=1):                                    # 实景的分叉老树：主干弯曲、三脚支撑、叶子稀
    P = [(x, y, .3)]; a = R(0, 6.3)
    for i in range(3): P.append((P[-1][0] + cos(a) * .16, P[-1][1] + sin(a) * .16, P[-1][2] + .8 * s)); a += R(-1, 1)
    [tube(0x6a5444, 22, P[i], P[i + 1], .15 - i * .02, .13 - i * .02, 6) for i in range(3)]; tips = []
    def br(p, d, l, r, n):
        q = tuple(p[i] + d[i] * l for i in range(3)); tube(0x6a5444, 22, p, q, r, r * .65, 4)
        for i in range(2):
            t = i * .5 + .5; bulb(*(p[j] + d[j] * l * t for j in range(3)), .035)
        if n == 0: tips.append(q); return
        for i in range(2 if n > 1 else 3): b = R(0, 6.3); v = (d[0] + cos(b) * .75, d[1] + sin(b) * .75, d[2] * .8 + .25); k = math.sqrt(sum(u * u for u in v)); br(q, tuple(u / k for u in v), l * .72, r * .62, n - 1)
    for i in range(3): b = i * 2.1 + R(-.3, .3); br(P[-1], (cos(b) * .72, sin(b) * .72, .68), 1.15 * s, .085, 2)
    [leaf(t[0] + R(-.4, .4), t[1] + R(-.4, .4), t[2] + R(-.25, .4), R(.1, .17), pick((0x7a9a4a, 0x93a850, 0x5f8a42))) for t in tips for _ in range(11)]
    [bulb(x + cos(i * .8) * .17 + (P[min(3, int(i / 14))][0] - x), y + sin(i * .8) * .17 + (P[min(3, int(i / 14))][1] - y), .4 + i * .055, .028) for i in range(42)]
    [tube(0x9aa0a4, 22, (x + cos(q) * .75, y + sin(q) * .75, .3), (x, y, 1.9), .025, .025, 4) for q in (.5, 2.6, 4.7)]; tube(0xe0702a, 22, (x, y, 1.82), (x, y, 1.98), .19, .19, 8); light(x, y, 5, (1, .72, .4), .28); CIRC.append((x, y, .3)); flowerbed(x, y)
def lamppost(x, y, q, t):                               # 黑色折臂灯杆 + 橙色道旗
    tube(0x1c1c20, 22, (x, y, 0), (x, y, 4.6), .075, .06, 6); tube(0x1c1c20, 22, (x, y, 4.6), (x, y - q * 1.5, 6), .06, .05, 6); e = E((x - .12, y - q * 1.5), (x + .12, y - q * 1.5)); e.box(0xfff0d0, 1, 0, .24, -.35, .35, 5.94, 6); b = E((x, y + .05), (x + .8, y + .05)); [E((x + (0 if s > 0 else .85), y + s * .02), (x + (.85 if s > 0 else 0), y + s * .02)).box(0xe0642a, 22, .08, .78, 0, .02, 2.7, 4.2) for s in (1,)]
    for s in (-1, 1): SIGNS.append((t, x + .43, y + s * .05, 3.45, 0, s, .42, 0xffffff))
    CIRC.append((x, y, .14)); light(x, y - q * 1.3, 9, (1, .84, .6), .62)
for i, x in enumerate((-46, -34.5, -14.4, -5, 4.5, 15.5, 27.5, 39.5, 66, 77, 88, 94, 106.5, 116)): tree(x + (3 if i == 2 else 0), Y0 - 1.25, R(.92, 1.1))
for x in (-42.5, -35, -26, -17, -4.8, 7.5, 20, 32, 44, 58.5, 67.5, 79, 91, 103, 118): tree(x, Y1 + 1.25, R(.92, 1.1))
for i, x in enumerate((-49, -27, -8, 10, 33, 61, 82, 107)): lamppost(x, Y0 - .8, -1, ('冬', '夜', '有', '光')[i % 4]); lamppost(x + 9, Y1 + .8, 1, ('街', '区', '圣', '诞')[i % 4])
for i in range(12):                                     # 跨街灯串与雪花，间距拉开，不挡立面
    x = -40 + i * 14.3; n = 58
    if min(abs(x - 52), abs(x - 110)) < 3.5: continue
    for j in range(n + 1): t = j / n; bulb(x, 13.8 + t * 16.8, 7.4 - 5.2 * t * (1 - t), .04, j % 2)
    for t in (.3, .5, .7):
        y, z, s = 13.8 + t * 16.8, 7.4 - 5.2 * t * (1 - t) - .6, .42
        for k in range(6): a = k * pi / 3; bulb(x, y, z, .05, 1); [bulb(x, y + cos(a) * s * q, z + sin(a) * s * q, .035, 1) for q in (.35, .65, 1)]; [bulb(x, y + cos(a + w) * s * .72, z + sin(a + w) * s * .72, .025, 1) for w in (-.3, .3)]
def hedge(x0, x1, y0, y1): e = E((x0, y0), (x1, y0)); e.box(0x4a4a4e, 0, 0, e.L, y0 - y1, 0, 0, .4); e.box(0x3f7a3a, 28, .05, e.L - .05, y0 - y1 + .05, -.05, .4, 1.3); SOLID.append((x0, y0, x1, y1, 1.3))
for q in ((-21.4, -16.7, 9.6, 10.6), (-15.8, -11.1, 31, 32), (55.1, 62, 31.4, 32.4), (-64, -44, 32, 33), (-65, -64, 9, 33), (171, 179, 13, 14), (178, 179, 13, 90), (108.4, 112.4, 32, 33), (118.6, 119.6, 69, 81)): hedge(*q)
# ====================== 水广场 ======================
px0, px1, py0, py1 = 137, 165, 44, 62; e = E((px0, py0), (px1, py0)); [flat(0x2a6070, 9, px0, px1, py0, py1, .1)]; [E(*q).box(0xd0ccc6, 0, 0, math.dist(*q), 0, .5, 0, .28) for q in (((px0, py0), (px1, py0)), ((px1, py0), (px1, py1)), ((px1, py1), (px0, py1)), ((px0, py1), (px0, py0)))]; SOLID.append((px0 - .4, py0 - .4, px1 + .4, py1 + .4, .3)); light(151, 53, 17, (.5, .85, 1), .7)
[flat(0xbdb9b2, 5, x, x + .5, 14, 80, .0375) for x in range(126, 178, 6)]
for x, y in ((128, 66), (128, 40), (172, 24), (172, 40), (172, 56), (150, 68), (163, 72), (140, 72)): tree(x, y, 1.25)
# 楼顶趴着的大雪熊（原创；实景这个位置是一座大型动物装置）
bx, by, bz = 120.6, 47, 21; wc = 0xf0f2f6; ball(wc, 22, bx - 2.4, by, bz + 2, 3.2, 3, 2.4, 16, 10); ball(wc, 22, bx + 1, by, bz + 3.3, 2, 2.1, 1.9, 16, 10); [ball(wc, 22, bx + .6, by + q * 1.6, bz + 5, .65, .5, .65, 10, 6) for q in (-1, 1)]; ball(0xe0e4ea, 22, bx + 2.7, by, bz + 2.8, .9, .95, .7, 12, 8); ball(0x23232a, 22, bx + 3.5, by, bz + 3.05, .28, .34, .24); [ball(0x23232a, 22, bx + 2.55, by + q * .85, bz + 3.95, .2, .2, .24) for q in (-1, 1)]; [ball(0xf0a0a0, 22, bx + 2.45, by + q * 1.35, bz + 3.2, .2, .32, .22) for q in (-1, 1)]
for q in (-1, 1): [ball(wc, 22, bx + 2.35, by + q * 2.3, bz + 1.1 - i * .85, .8, .75, .75, 10, 6) for i in range(5)]
tube(0xc8302a, 22, (bx + .1, by, bz + 1.6), (bx + 1.1, by, bz + 2), 2, 2, 16); [E((bx + 2.75, by - .4), (bx + 2.75, by + .4)).box(0xc8302a if i % 2 else 0xf0ece4, 22, 0, .8, -.2, .12, bz - 10 + i, bz - 9 + i) for i in range(11)]
e = E((122.87, 32.01), (122.54, 63.47)); e.box(0x14151a, 22, 17.5, 29.5, 0, .5, 8.8, 16.4); e.pane(0x4a7ad0, 27, 17.8, 29.2, .52, 9.1, 16.1); sign('水 广 场', e, 7, .3, 6.2, 1.3, 0xffe0a0); light(125, 48, 9, (1, .8, .6), .5)

exec(compile(open(os.path.join(HERE, 'mall.py'), encoding='utf8').read(), 'mall.py', 'exec'))
# ====================== 导出 ======================
mats = []; blob = bytearray(); tri = 0; UVK = (20, 21, 24, 25, 27, 28, 29)
for (rm, c, k), L in sorted(Q.items(), key=lambda q: q[0]):
    uv = k in UVK; mats.append([[round((c >> s & 255) / 255, 3) for s in (16, 8, 0)], k, int(uv), len(L), rm])
    for p, t in L:
        tri += 1 if p[2] == p[3] else 2
        o = [math.floor(min(a[i] for a in t) / 48) * 48 for i in (0, 1)]
        for (x, y, z), a in zip(p, t): blob += struct.pack('<3h', round(x * 80), round(z * 80), round(-y * 80)); uv and blob.extend(struct.pack('<2h', round((a[0] - o[0]) * 250), round((a[1] - o[1]) * 250)))
g = lambda *a: [round(c, 2) for c in a]; b64 = lambda b: base64.b64encode(b).decode(); col = lambda c: [round((c >> s & 255) / 255, 3) for s in (16, 8, 0)]
gb = b''.join(struct.pack('<3h', round(x * 80), round(z * 80), round(-y * 80)) for q in GL for x, y, z in q); bb = b''.join(struct.pack('<5h', round(x * 80), round(z * 80), round(-y * 80), round(r * 1000), w) for x, y, z, r, w in BULB)
out = dict(source='建筑轮廓 © OpenStreetMap contributors, ODbL', mats=mats, q=b64(blob), glass=b64(gb), bulbs=b64(bb), signs=[[t, *g(x, z, -y, nx, -ny, h), col(c)] for t, x, y, z, nx, ny, h, c in SIGNS], gsign=[[t, *g(x, -y, h), col(c)] for t, x, y, h, c in GSIGN], lights=[[*g(x, -y), r, c, i] for x, y, r, c, i in LIGHTS], circ=[g(x, -y, r, z) for x, y, r, z in CIRC], solid=[g(x0, -y1, x1, -y0, h, z) for x0, y0, x1, y1, h, z in SOLID], rooms=[[*g(x0, -y1, x1, -y0, h), n, *g(dx, -dy, nx, -ny, z, f)] for x0, y0, x1, y1, h, n, dx, dy, nx, ny, z, f in ROOMS], keep=[[n, t, *g(x, -y, h, z)] for n, t, x, y, h, z in KEEP], plat=[g(x0, -y1, x1, -y0, z) for x0, y0, x1, y1, z in PLAT if z > 1], ramp=[[*g(x0, -y1, x1, -y0), ax, *(g(a, b, v) if ax == 'x' else g(b, a, -v))] for x0, y0, x1, y1, ax, a, b, v in RAMP], vol=[g(x0, -y1, x1, -y0, a, b) for x0, y0, x1, y1, a, b in VOL], zone=[[*g(x0, -y1, x1, -y0, a, b), *c] for x0, y0, x1, y1, a, b, c in ZONE], group={k: g(x0, -y1, x1, -y0, a, b, d) for k, (x0, y0, x1, y1, a, b, d) in GROUP.items()}, tree=g(TX, -TY, TH_), sw=g(SW[0], -SW[1]), salute=g(SAL[0], -SAL[1]), lift=g(LIFT[0], -LIFT[1]), polys=[dict(p=[g(x, -y) for x, y in b['p']], h=b['h']) for b in ALL if b['base'] == 0], site=[g(x, -y) for x, y in S['site']], pool=g(px0, -py1, px1, -py0))
open(os.path.join(HERE, '..', 'game', 'street_public.js' if PUB else 'street.js'), 'w', encoding='utf8').write('window.STREET=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n')
print('店', len(ROOMS), '三角面', tri, '玻璃', len(GL), '灯泡', len(BULB), '招牌', len(SIGNS), '不同文字', len({s[0] for s in SIGNS}), '文件 %.1f MB' % (os.path.getsize(os.path.join(HERE, '..', 'game', 'street_public.js' if PUB else 'street.js')) / 1e6))
