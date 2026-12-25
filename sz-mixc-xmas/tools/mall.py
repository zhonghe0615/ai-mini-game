# 室内多层部分：六层商场、两条过街桥、北边餐饮楼、华为、优衣库、旗舰广场和圣诞树。
# 由 highstreet.py 在同一命名空间里执行（用它的 Edge / Room / shop / quad 等）。
# 商场结构照实景：东西两个中庭、三角格天窗、白色栏板、横跨中庭的扶梯。店名、店内和各层分布是虚构的。
FZ = [0, 5.4, 10.2, 15, 19.8, 24.6]                     # 每层地面高度
def plat(x0, y0, x1, y1, z): PLAT.append((x0, y0, x1, y1, z))
def ramp(x0, y0, x1, y1, ax, za, zb, v=0): RAMP.append((x0, y0, x1, y1, ax, za, zb, v))   # ax 'x'/'y'：沿哪个轴从小到大由 za 变到 zb；v 扶梯速度
def vol(x0, y0, x1, y1, z0, z1, snow=1): VOL.append((x0, y0, x1, y1, z0, z1))
def rect(c, k, x0, x1, y0, y1, z): quad(c, k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def rail(a, b, z, gaps=(), white=True):                 # 栏板 + 玻璃 + 扶手，gaps 是沿线的缺口
    e = Edge(a, b); s = 0; cuts = sorted(gaps) + [(e.L, e.L)]
    if white: e.box(0xf2efe9, 22, 0, e.L, -.02, .22, z - .6, z + .06); e.box(0xffdca0, 1, 0, e.L, .02, .16, z - .66, z - .61)
    for g0, g1 in cuts:
        if g0 - s > .15: GL.append([e.p(s, .06, z + .06 - ZO), e.p(g0, .06, z + .06 - ZO), e.p(g0, .06, z + 1.1 - ZO), e.p(s, .06, z + 1.1 - ZO)]); e.box(0xb8bcc0, 22, s, g0, .03, .1, z + 1.08, z + 1.14); xs = [e.p(q, 0, 0) for q in (s, g0)]; SOLID.append((min(p[0] for p in xs) - .08, min(p[1] for p in xs) - .08, max(p[0] for p in xs) + .08, max(p[1] for p in xs) + .08, z + 1.2 - ZO, z - ZO))
        s = g1
def stairs(x0, x1, y0, y1, ax, za, zb, c=0x55585e, glass=True, v=0, k=22, under=0x9a9ea4):
    """斜道：沿 ax 从 za 到 zb；台阶只是外观，碰撞用 ramp。"""
    A, B = (x0, x1) if ax == 'x' else (y0, y1); W = (y0, y1) if ax == 'x' else (x0, x1); n = max(6, round(abs(zb - za) / .3)); P = (lambda s, w, z: (s, w, z)) if ax == 'x' else (lambda s, w, z: (w, s, z)); f = lambda s: za + (zb - za) * (s - A) / (B - A)
    for i in range(n):
        s0, s1 = A + (B - A) * i / n, A + (B - A) * (i + 1) / n; z = max(f(s0), f(s1)); zl = min(f(s0), f(s1)); lo = s0 if zb > za else s1
        quad(c, k, [P(s0, W[0], z), P(s1, W[0], z), P(s1, W[1], z), P(s0, W[1], z)], [(s0, W[0]), (s1, W[0]), (s1, W[1]), (s0, W[1])]); quad(0xc8a040 if v else c, 22 if v else k, [P(lo, W[0], z - .05), P(lo, W[1], z - .05), P(lo, W[1], z), P(lo, W[0], z)]); quad(c, k, [P(lo, W[0], zl), P(lo, W[1], zl), P(lo, W[1], z - .05), P(lo, W[0], z - .05)], [(W[0], zl), (W[1], zl), (W[1], z), (W[0], z)])
    quad(under, 22, [P(A, W[0], f(A) - .5), P(B, W[0], f(B) - .5), P(B, W[1], f(B) - .5), P(A, W[1], f(A) - .5)]); m = (W[0] + W[1]) / 2
    for i in range(1, 5): s = A + (B - A) * i / 5; quad(0xf4f6ff, 1, [P(s - .06, W[0] + .15, f(s) - .53), P(s + .06, W[0] + .15, f(s) - .53), P(s + .06, W[1] - .15, f(s) - .53), P(s - .06, W[1] - .15, f(s) - .53)])
    for w in W:
        quad(under, 22, [P(A, w, f(A) - .5), P(B, w, f(B) - .5), P(B, w, f(B) + .12), P(A, w, f(A) + .12)]); glass and GL.append([P(A, w, f(A) + .12), P(B, w, f(B) + .12), P(B, w, f(B) + 1), P(A, w, f(A) + 1)]); tube(0x1c1d20, 22, P(A, w, f(A) + 1.02), P(B, w, f(B) + 1.02), .05, .05, 4)
        for i in range(8): s0, s1 = A + (B - A) * i / 8, A + (B - A) * (i + 1) / 8; q0, q1 = P(s0, w - .07, 0), P(s1, w + .07, 0); SOLID.append((min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1]), max(f(s0), f(s1)) + 1.1, min(f(s0), f(s1)) - .4))
    ramp(x0, y0, x1, y1, ax, za + ZO, zb + ZO, v)

# ====================== 新增室内 ======================
def seat(r, x, y, c, w=1.6, f=1): r.b(c, x, y, .04, w, .55, .42); r.b(c, x, y + .28 * f, .42, w, .14, .5, False)
def dish(r, x, y, z=.79): r.c(0xf4f0e8, x, y, z, z + .02, .12, n=10); r.o(pick((0xc8502a, 0x7a9a4a, 0xe0b060, 0x8a4a2a, 0xe8d8b8)), x, y, z + .04, .08, .08, .04, 7, 4)
def rtable(r, x, y, c=0x8a5c38, rad=.5, n=3, st=0x9a2a20): r.c(c, x, y, .72, .77, rad, n=16, solid=True); r.c(0x2a2527, x, y, .04, .72, .06); [r.stool(x + cos(a) * (rad + .35), y + sin(a) * (rad + .35), st) for a in (i * 2 * pi / n + .5 for i in range(n))]; [dish(r, x + cos(a) * rad * .5, y + sin(a) * rad * .5) for a in (i * 2 * pi / n + .5 for i in range(n))]
def lantern(r, x, y, z, c, s=.24): r.o(c, x, y, z, s, s, s * 1.2, 10, 6, 1); r.c(0x3a2218, x, y, z + s * 1.1, r.H, .012, n=4)
def grid_xy(r, dx, dy, y0=2, y1=None, x0=1.8): nx = max(1, int((r.w - 2 * x0) / dx)); ys = []; y = y0; y1 = y1 or r.D - 3; return [(x0 + (r.w - 2 * x0) * (i + .5) / nx, y0 + j * dy) for i in range(nx) for j in range(int((y1 - y0) / dy) + 1) if abs(x0 + (r.w - 2 * x0) * (i + .5) / nx - r.w / 2) > 1.1 or y0 + j * dy > 2.6]
def dine(tab, chair_c, lamp_c, prop, table='round', art=None):  # 餐厅：桌型、椅色、灯色、招牌装置各不相同
    def f(r):
        for i, (x, y) in enumerate(grid_xy(r, 3.1, 2.4)):
            if table == 'round': rtable(r, x, y, tab, .5, 3, chair_c)
            elif table == 'booth': r.table(x, y, 1.3, .7, tab); seat(r, x, y + .85, chair_c); seat(r, x, y - .85, chair_c, f=-1); [dish(r, x + q, y) for q in (-.35, .35)]
            elif table == 'long': r.table(x, y, 2.4, .8, tab); [r.stool(x + q, y + s, chair_c) for q in (-.8, 0, .8) for s in (-.65, .65)]; [dish(r, x + q, y) for q in (-.8, 0, .8)]
            else: r.table(x, y, .75, .75, tab); r.chair(x, y + .65, chair_c); r.chair(x, y - .65, chair_c, -1); dish(r, x, y)
            lamp_c is not None and (r.lamp(x, y, 2.3, lamp_c, .24) if i % 2 or table != 'round' else lantern(r, x, y, 2.6, lamp_c))
        art and [r.b(art[i % len(art)], .06, 1.6 + i * 1.5, 1.3, .05, 1.1, 1.2, False) for i in range(int((r.D - 2) / 1.5))]
        r.b(tab, r.w / 2, r.D - 1.9, .04, r.w * .42, .6, 1.05, True, 24); prop(r)
    return f
def p_tank(r):                                          # 海鲜缸
    for i in range(3): x = r.w * (.2 + .3 * i); r.b(0x2a3a44, x, r.D - .5, .04, 2.6, .8, .7); r.b(0x1e6a80, x, r.D - .2, .74, 2.5, .1, 1.1, False, 1); r.e.glass(x - 1.25, x + 1.25, -r.D + .9, .74, 1.84); [r.o(pick((0xe06a3a, 0xd8402a, 0xb8c0c8)), x + R(-1, 1), r.D - .5, R(.9, 1.7), .16, .05, .08, 7, 4) for _ in range(7)]
def p_oven(r): r.o(0xb8452a, r.w / 2, r.D - .9, 1.1, 1.3, .8, 1.1, 18, 9); r.o(0x201008, r.w / 2, r.D - 1.72, 1.1, .5, .06, .34, 12, 6); r.o(0xff8a30, r.w / 2, r.D - 1.76, 1, .38, .05, .16, 10, 5, 1); r.b(0x8a4a30, r.w / 2, r.D - .8, .04, 3, 1.4, .8, True, 20)
def p_duck(r): r.b(0x2a1a14, r.w / 2, r.D - .4, .9, 4.4, .5, 2, False); [r.o(0xb0501c, r.w / 2 - 1.7 + i * .56, r.D - .72, 1.95, .15, .12, .27, 8, 6) for i in range(7)]; r.b(0xffb050, r.w / 2, r.D - .66, 2.8, 4.2, .04, .05, False, 1)
def p_steam(r):
    for i in range(5):
        for j in range(3 + i % 3): r.c(0xd8b070, r.w / 2 - 2 + i, r.D - 1.9, 1.1 + j * .17, 1.25 + j * .17, .28, n=14)
def p_beer(r): [(r.c(0xc88a3a, r.w / 2 - 3 + i * 2, r.D - .8, .3, 2.7, .75, n=18, solid=True), r.o(0xd89a4a, r.w / 2 - 3 + i * 2, r.D - .8, 2.7, .75, .75, .4, 16, 6), r.c(0x3a3a3e, r.w / 2 - 3 + i * 2, r.D - 1.6, 1.2, 1.35, .1)) for i in range(4)]
def p_cactus(r): [(r.c(0x3f8a4a, x, 1.5, .5, 1.7, .16, .15, 8), r.c(0x3f8a4a, x + .28, 1.5, 1, 1.35, .08), r.line(0x3f8a4a, (x, 1.5, .95), (x + .28, 1.5, 1.02), .07), r.c(0xb8603a, x, 1.5, .04, .5, .22, .28, solid=True)) for x in (1, r.w - 1.3)]; [r.b(pick((0xe94f37, 0xf0b840, 0x3f9a7a, 0xd070a0, 0x4a7ad0)), .5 + i * .5, 4, 3.4, .36, .01, .3, False) for i in range(int(r.w * 2 - 1))]
def p_blossom(r):
    r.line(0x4a3020, (1.2, r.D - 1.2, .04), (2, r.D - 1.6, 2.2), .09); [r.line(0x4a3020, (2, r.D - 1.6, 2.2), (2 + cos(a) * 1.6, r.D - 2 + sin(a) * 1, 3 + R(0, .5)), .04) for a in (0, .9, 1.9, 3, 4.4)]; r.leafy(2.3, r.D - 1.9, 2.3, 1.5, 150, 0xf0a8b8)
def p_wok(r): r.b(0x9a9ea2, r.w / 2, r.D - .7, .04, 5, .8, .9); [(r.c(0x1c1c1e, r.w / 2 - 1.6 + i * 1.6, r.D - .7, .95, 1.12, .15, .4, 14), r.o(0xff7a20, r.w / 2 - 1.6 + i * 1.6, r.D - .7, 1.13, .28, .28, .1, 10, 5, 1)) for i in range(3)]; r.b(0xb8bcc0, r.w / 2, r.D - .6, 2.5, 5.2, 1.1, .5, False)
def p_belt(r):                                          # 回转寿司
    x, y = r.w / 2, r.D / 2 + .6; r.b(0xe8d8b8, x, y, .04, r.w * .55, 2.2, .85, True, 24); r.b(0x3a3a3e, x, y, .89, r.w * .55 + .1, 2.3, .05, False); r.b(0xc8a878, x, y, .9, r.w * .55 - 1.2, 1.1, .08, False, 24)
    n = 26; W, H_ = r.w * .55 / 2 - .3, .85
    for i in range(n): a = i / n * 2 * pi; X, Y = x + max(-W, min(W, cos(a) * W * 1.4)), y + max(-H_, min(H_, sin(a) * H_ * 1.4)); r.c(pick((0xd8402a, 0xf0b840, 0x3f7a9a, 0xf4f0e8)), X, Y, .94, .96, .13, n=10); r.o(pick((0xf08a5a, 0xe8504a, 0xf4f0e8, 0x3a5a3a)), X, Y, 1, .09, .05, .035, 7, 4)
    [r.stool(x - r.w * .25 + i * .8, y - 1.6, 0x2a2527, .6) for i in range(int(r.w * .5 / .8) + 1)]; [r.b(0xf4f0e8, 1.5 + i * 1.5, r.D - .06, 2, .9, .03, 1.5, False) for i in range(int((r.w - 2) / 1.5))]; [lantern(r, 1.5 + i * 2, 1.2, 3, 0xffe0b0, .2) for i in range(int(r.w / 2) - 1)]
def pub(neon, seat_c, top, feature):                    # 酒吧：吧台位置和主题装置不同
    def f(r):
        def bt(x, y, z): bottle(r, x, y, z, pick((0x8a4a1a, 0x2f6b48, 0xc8902a, 0x6a1a2a, 0x3a5a9a, 0xd8d8c8)), R(.28, .4)); return .16
        if feature == 'round':                          # 圆形中岛吧台
            x, y = r.w / 2, r.D / 2 + .6; r.c(0x2a2024, x, y, .04, 1.05, 1.7, n=28, solid=True); r.c(top, x, y, 1.05, 1.12, 1.95, n=28); r.c(0x3a3034, x, y, 1.12, 2.7, .35, n=12); [bottle(r, x + cos(a) * q, y + sin(a) * q, z, pick((0xc8902a, 0x2f6b48, 0x6a1a2a, 0xd8d8c8)), .32) for q, z in ((.5, 1.14), (.42, 1.9)) for a in (i * .42 for i in range(15))]; r.c(neon, x, y, 2.95, 3, 1.9, n=28, k=1); [r.stool(x + cos(a) * 2.45, y + sin(a) * 2.45, seat_c, .76) for a in (i * pi / 5 for i in range(10))]
        else:
            r.wallshelf(bt, (1.1, 1.55, 2, 2.45), 0x2a1a14); [r.b(neon, r.w / 2, r.D - .05, z, r.w - 1, .02, .05, False, 1) for z in (1.5, 1.95, 2.4)]; r.b(0x241a1c, r.w / 2 + .6, r.D - 1.9, .04, r.w - 3, .7, 1.08, True, 24); r.b(top, r.w / 2 + .6, r.D - 1.95, 1.12, r.w - 2.8, .85, .05, False); [r.stool(2.6 + i * .9, r.D - 2.8, seat_c, .76) for i in range(int((r.w - 3.4) / .9))]
        if feature == 'stage':
            r.b(0x4a3020, 2, 2, .04, 3, 2.6, .28, True, 24); r.b(0x14141a, 1, 2.9, .32, .7, .5, 1, False); r.c(0x9a9ea2, 2.4, 1.8, .32, 1.7, .015, n=4); r.o(0x2a2a2e, 2.4, 1.78, 1.76, .05, .05, .08, 7, 5); r.c(0xc8802a, 1.4, 1.6, .32, .5, .18, n=10); [r.o(c, .4, 1 + i * .7, 2.9, .13, n=8, m=5, k=1) for i, c in enumerate((0xff4a6a, 0x4a8aff, 0xffc040))]
        if feature == 'vinyl': [r.c(0x14141a, 1 + i * .9, .0 + r.D * .0 + .9, 2.4, 2.42, .3, n=16) for i in range(3)]; [(r.o(0x14141a, .1, 1.4 + i * .9, 1.8, .02, .34, .34, 16, 6), r.o(pick(MULTI), .13, 1.4 + i * .9, 1.8, .02, .12, .12, 10, 4)) for i in range(5)]
        if feature == 'darts': [(r.o(c, r.w - .1 - i * .012, 2.4, 1.75, .02, q, q, 18, 6)) for i, (c, q) in enumerate(((0x1c1c20, .45), (0xf0e8d0, .36), (0x2f7a4a, .26), (0xd8302a, .12)))]; r.b(0x2f7a4a, r.w - 3, 3.6, .7, 2.6, 1.4, .12); r.b(0x5a3a24, r.w - 3, 3.6, .64, 2.8, 1.6, .14, False); [r.b(0x5a3a24, r.w - 3 + a, 3.6 + b, .04, .16, .16, .62, False) for a in (-1.2, 1.2) for b in (-.6, .6)]; [r.o(pick(MULTI), r.w - 3 + R(-1.1, 1.1), 3.6 + R(-.5, .5), .86, .06, n=7, m=5) for _ in range(9)]
        if feature == 'plants': [r.leafy(R(.4, r.w - .4), R(.8, r.D - 1), r.H - 1, .5, 16) for _ in range(16)]; [r.pot(x, 1.2, 1.7, 0x3a3a3e) for x in (.8, r.w - .8)]
        for x in (2.2, r.w - 2.4):
            if feature in ('stage', 'darts') and (x < 3) == (feature == 'stage'): continue
            r.table(x, 3, .8, .8, 0x2a1a14); seat(r, x, 3.85, seat_c, 1.5); r.c(neon, x, 3, .8, .95, .05, n=8, k=1)
        if feature != 'round': [(r.c(top, x, y, 1, 1.05, .38, n=14, solid=True), r.c(0x2a2527, x, y, .04, 1, .05), r.c(neon, x, y, 1.05, 1.13, .05, n=8, k=1), [r.stool(x + q, y, seat_c, .72) for q in (-.62, .62)], bottle(r, x + .2, y + .1, 1.05, 0x2f6b48, .3)) for x, y in ((r.w * .3, 4.6), (r.w * .7, 4.6), (r.w * .36, 7), (r.w * .64, 7)) if y < r.D - 3.4]
        r.t({'plants': '今夜不散', 'stage': ('九点开唱', '蓝调之夜')[neon == 0x4a90ff], 'round': ('微醺', '绕一圈')[neon == 0xff5a8a], 'vinyl': '下一首点什么', 'darts': '一百八十', 'bar': '慢慢喝'}[feature], r.w / 2, r.D - .5 if feature != 'round' else r.D - .06, 3.25, .5, neon)
    return f
def fashion(pal, layout=0, wood=0xb08a50):               # 服装：四种陈列
    def f(r):
        dm = lambda x, y: r.dummy(x, y, pick(pal), pick(pal), pick(pal) if random.random() < .5 else None)
        if layout == 0: [r.rack(x, y, 2.6, pal) for x in (2.2, r.w - 2.2) for y in (3, 5, 7)]; r.b(wood, r.w / 2, 5, .04, 2.2, 2.2, .4, True, 24); [dm(r.w / 2 + a, 5 + b) for a, b in ((-.6, -.5), (.6, .4))]
        if layout == 1: [r.rack(1.6 + i * 2.9, r.D - 1, 2.4, pal) for i in range(int((r.w - 1) / 2.9))]; [dm(1.2 + i * 1.3, 1.2) for i in range(int(r.w / 1.3) - 1) if abs(1.2 + i * 1.3 - r.w / 2) > 1.6]; [r.table(x, 4.6, 2.2, 1.1, wood) or [r.b(pick(pal), x - .8 + i * .4, 4.6, .79, .32, .5, R(.05, .2), False) for i in range(5)] for x in (r.w * .28, r.w * .72)]
        if layout == 2:
            for i in range(12): a = i / 12 * 2 * pi; x, y = r.w / 2 + cos(a) * 2.6, 5 + sin(a) * 2; r.b(pick(pal), x, y, .7, .08, .5, .9, False); r.c(wood, x, y, 1.62, 1.66, .28, n=6)
            r.c(wood, r.w / 2, 5, .04, .35, 1.1, n=24, solid=True); dm(r.w / 2, 5); [r.wallshelf(lambda x, y, z: (r.b(pick(pal), x, y, z, .28, .26, R(.08, .22), False), .42)[1], (.6, 1.1, 1.6, 2.1), wood, q, 1.6) for q in ('left', 'right')]
        if layout == 3: [r.b(0xe8e2d6, x, r.D / 2, .04, .2, r.D - 4, 2.3) for x in (r.w * .33, r.w * .67)]; [r.rack(x, y, 2, pal, 1.6) for x in (r.w * .16, r.w * .84) for y in (3, 5.4)]; [dm(r.w * .5 + q, r.D - 1.4) for q in (-1.2, 0, 1.2)]; r.b(0xd8c8b0, r.w / 2, r.D - 3.4, .04, 1.8, .7, .45)
        r.b(wood, r.w - 1.6, r.D - 1.2, .04, 1.8, .6, 1, True, 24); r.pic(0xdfe8ea, r.w / 2 + 2, r.D - .06, .3, 1, 2.1)
    return f
def jewel(c, glow_c):                                   # 珠宝 / 腕表
    def f(r):
        for x, y in ((r.w * .25, 3), (r.w * .75, 3), (r.w * .25, 5.6), (r.w * .75, 5.6)): r.b(c, x, y, .04, 2.6, .8, .85); r.b(0xfff0d0, x, y, .9, 2.4, .6, .03, False, 1); [GL.append([r.e.p(x + a, -y + b, .92), r.e.p(x + a2, -y + b2, .92), r.e.p(x + a2, -y + b2, 1.2), r.e.p(x + a, -y + b, 1.2)]) for a, b, a2, b2 in ((-1.3, .4, 1.3, .4), (-1.3, -.4, 1.3, -.4), (-1.3, -.4, -1.3, .4), (1.3, -.4, 1.3, .4))]; [(r.c(0x2a2527, x - 1 + i * .4, y, .93, .99, .07), r.o(pick((0xf0c860, 0xe8f0ff, 0xf0a0b0, 0x70c0b0)), x - 1 + i * .4, y, 1.02, .035, .035, .05, 6, 4)) for i in range(6)]
        r.b(c, r.w / 2, r.D - .1, .3, 4, .1, 3, False); [r.o(glow_c, r.w / 2 + cos(i / 24 * 2 * pi) * 1, r.D - .2, 1.9 + sin(i / 24 * 2 * pi) * 1, .07, n=6, m=4, k=1) for i in range(24)]; [r.bulb(r.w / 2 + cos(i * 2.4) * i * .03, 4.3 + sin(i * 2.4) * i * .03, 3.9 - i * .028, .05) for i in range(44)]
    return f
def beauty(c):                                          # 彩妆：灯泡镜台
    def f(r):
        for i in range(int((r.w - 1.6) / 1.9)):
            x = 1.6 + i * 1.9; r.b(c, x, r.D - .4, .75, 1.6, .5, .08, False); r.b(0xdfe8ea, x, r.D - .08, 1.05, 1.1, .03, 1.2, False); [r.bulb(x + a, r.D - .14, 1.05 + b, .05) for a, b in ((-.6, .1), (-.6, .5), (-.6, .9), (.6, .1), (.6, .5), (.6, .9), (-.3, 1.28), (0, 1.28), (.3, 1.28))]; r.stool(x, r.D - 1.1, c)
        for x, y in ((r.w * .25, 3.4), (r.w * .75, 3.4)): r.b(0xf4f0ec, x, y, .04, 2.8, 1, .85); [r.c(pick((0xd83a5a, 0xf08a9a, 0xb83a4a, 0xe8b0a0, 0x8a2a3a)), x - 1.2 + j * .22, y + q, .89, 1.02, .035, n=6) for j in range(12) for q in (-.3, 0, .3)]
        r.wallshelf(lambda x, y, z: (bottle(r, x, y, z, pick((0xf0c0c8, 0xe8e0d0, 0xc8a0b0, 0xd8b060)), R(.14, .26), .05), .2)[1], (.9, 1.3, 1.7, 2.1), c, 'left', 1.4)
    return f
def i_home(r):                                          # 家居：客厅 + 卧室样板
    r.b(0xb8a890, 3.4, 3.8, .04, 4.4, 3.4, .015, False); r.b(0x5a7a78, 3.4, 5.4, .04, 2.8, .9, .45); r.b(0x5a7a78, 3.4, 5.8, .45, 2.8, .25, .5, False); [r.b(pick((0xd8a048, 0xe8dcc8, 0xb85a3a)), 3.4 + q, 5.5, .5, .45, .18, .4, False) for q in (-.9, .8)]; r.c(0x8a5c38, 3.4, 3.5, .3, .36, .6, n=18, solid=True); r.c(0x2a2527, 5.4, 5.4, .04, 1.7, .02, n=5); r.c(0xffe0b0, 5.4, 5.4, 1.65, 2, .28, .18, 12, k=1)
    x = r.w - 3; r.b(0x8a5c38, x, 6.2, .04, 2.2, 2.4, .3, True, 24); r.b(0xf0ece4, x, 6.2, .34, 2.1, 2.3, .22, False); r.b(0x8aa0b0, x, 5.6, .56, 2.14, 1.4, .06, False); [r.b(0xffffff, x + q, 7.1, .56, .8, .4, .16, False) for q in (-.5, .5)]; r.b(0x8a5c38, x, 7.45, .04, 2.3, .1, 1.2, False, 24)
    [r.lamp(1.4 + i * 1.3, 1.6, 2.4 + i % 3 * .3, pick(MULTI), .22) for i in range(int(r.w / 1.3) - 1)]; r.wallshelf(lambda a, y, z: (r.c(pick(MULTI), a, y, z, z + R(.12, .3), .06, .09), .3)[1], (.6, 1.1, 1.6, 2.1), 0xb08858, 'right', 1.2, 4.4)
def i_ballpit(r):                                       # 儿童乐园：海洋球池、滑梯
    x, y = r.w * .32, 5.2; [r.b(c, *q, .04, *d, .6) for c, q, d in ((0xf0b840, (x, y - 2), (5, .3)), (0x4a7ad0, (x, y + 2), (5, .3)), (0xe94f37, (x - 2.4, y), (.3, 4.2)), (0x3f9a7a, (x + 2.4, y), (.3, 4.2)))]; [r.o(pick((0xe94f37, 0xf0b840, 0x4a7ad0, 0x3f9a7a, 0xf4f0ec, 0xd070a0)), x + R(-2.2, 2.2), y + R(-1.8, 1.8), .42 + R(-.1, .12), .13, n=7, m=5) for _ in range(190)]
    X = r.w * .74; [r.c(0xe94f37, X + a, 6.5 + b, .04, 2.4, .07) for a in (-.6, .6) for b in (-.6, .6)]; r.b(0xf0b840, X, 6.5, 1.5, 1.4, 1.4, .1, False); quad(0x4a7ad0, 22, [r.e.p(X - .5, -5.8, 1.55), r.e.p(X + .5, -5.8, 1.55), r.e.p(X + .5, -3, .12), r.e.p(X - .5, -3, .12)]); r.e.solid(X - .7, X + .7, -7.2, -3, 2); r.c(0xe94f37, X, 6.5, 2.4, 3.3, 1.1, .05, 4); [r.o(c, 1 + i * 1.5, 1.2, 3.4, .28, .28, .34, 8, 6) for i, c in enumerate((0xe94f37, 0xf0b840, 0x4a7ad0, 0x3f9a7a, 0xd070a0, 0xe94f37, 0xf0b840, 0x4a7ad0)) if 1 + i * 1.5 < r.w]
def i_gym(r):                                           # 健身
    for i in range(int((r.w - 2) / 1.6)): x = 1.5 + i * 1.6; r.b(0x1e1f24, x, r.D - 1.6, .04, .8, 1.8, .18); [r.line(0x9a9ea2, (x + q, r.D - .9, .2), (x + q, r.D - .7, 1.3), .03) for q in (-.35, .35)]; r.b(0x1e1f24, x, r.D - .7, 1.2, .8, .1, .35, False); r.pic(0x40c0a0, x, r.D - .76, 1.26, .5, .22, 1); r.e.solid(x - .4, x + .4, -r.D + .6, -r.D + 2.5, 1)
    for i in range(3): x = 1.6 + i * 2; r.b(0xd8402a, x, 3.4, .4, .4, 1.4, .1); [r.c(0x2a2b30, x + q, 3.4, .04, .4, .04) for q in (-.12, .12)]; r.line(0xb8bcc0, (x - .9, 3.9, 1.05), (x + .9, 3.9, 1.05), .02); [r.b(0x1e1f24, x + q, 3.9, .8, .08, .5, .5, False) for q in (-.8, .8)]
    r.wallshelf(lambda x, y, z: (r.b(pick((0xe94f37, 0xf0b840, 0x40c0a0, 0x2a2b30)), x, y, z, .12, .3, .14, False), .3)[1], (.4, .8, 1.2), 0x3a3b40, 'right', 1.4, 6); r.b(0xff5030, r.w / 2, r.D - .05, 2.9, r.w - 2, .03, .08, False, 1)
def i_arcade(r):                                        # 电玩城
    for y in (3.4, 5.8):
        for i in range(int((r.w - 3) / 1.3)):
            x = 1.8 + i * 1.3
            if abs(x - r.w / 2) < .9: continue
            c = pick((0x5a2a8a, 0x2a4a9a, 0x9a2a5a, 0x1a7a7a)); r.b(c, x, y, .04, .9, .8, 1.9); r.pic(pick((0x40c0ff, 0xff60a0, 0xffd040, 0x60ff90)), x, y - .41, 1.05, .7, .55, 1); r.b(0x1a1a20, x, y - .5, .85, .85, .3, .12, False); [r.o(pick((0xff4040, 0xffe040, 0x40a0ff)), x + q, y - .55, 1, .04, n=6, m=4, k=1) for q in (-.2, .05, .25)]
    for i in range(3): x = r.w - 1.2 - i * 1.5; r.b(0xf070a0, x, r.D - .8, .04, 1.2, 1.1, .7); r.b(0xf070a0, x, r.D - .8, 2.2, 1.2, 1.1, .3, False); r.e.glass(x - .6, x + .6, -r.D + 1.35, .74, 2.2); [r.o(pick(MULTI), x + R(-.4, .4), r.D - .8 + R(-.3, .3), .85, .14, n=7, m=5) for _ in range(9)]
    r.t('开心一局', r.w * .3, r.D - .1, 2.9, .6, 0x60e0ff)
def i_auditorium(r, c=0x6a5ad0, sc=0x9a2430):             # 放映厅：座椅 + 大银幕
    r.e.pane(c, 27, .8, r.w - .8, -r.D + .08, .9, 3.9); r.b(0x1a1a20, r.w / 2, r.D - .5, .04, r.w - 1, .8, .3)
    for j in range(3):
        for i in range(int((r.w - 2) / .75)):
            x = 1.3 + i * .75
            if abs(x - r.w / 2) < .9: continue
            y = 2.4 + j * 1.45; r.b(sc, x, y, .3, .6, .5, .18); r.b(sc, x, y - .26, .4, .6, .14, .6, False)
    [r.b(0xffc060, q, 2 + i * 1.8, .3, .04, .3, .06, False, 1) for q in (.1, r.w - .1) for i in range(4)]
def i_rink(r):                                          # 冰场
    r.b(0xd8ecf4, r.w / 2, r.D / 2 + .7, .04, r.w - 1.4, r.D - 2.6, .012, False, 25); x0, x1, y0, y1 = .7, r.w - .7, 2.1, r.D - .6
    for a, b in (((x0, y0), (r.w / 2 - 1.5, y0)), ((r.w / 2 + 1.5, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))): X, Y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; r.b(0xf4f6f8, X, Y, .04, abs(b[0] - a[0]) + .1, abs(b[1] - a[1]) + .1, 1); r.b(0x3f7ad0, X, Y, 1.04, abs(b[0] - a[0]) + .14, abs(b[1] - a[1]) + .14, .08, False)
    [r.b(0x4a8ad8, r.w / 2 + cos(i / 30 * 2 * pi) * 1.6, r.D / 2 + .7 + sin(i / 30 * 2 * pi) * 1.6, .053, .3, .12, .006, False) for i in range(30)]; [r.b(0xd8402a, x, r.D / 2 + .7, .053, .1, r.D - 2.8, .006, False) for x in (r.w * .3, r.w * .7)]; [r.bulb(1 + i * .5, r.D - .2, 3.3 + .3 * sin(i), .05, i % 2) for i in range(int(r.w * 2) - 2)]; tree_s(r, 1.7, r.D - 1.7, 2.8); [r.o(0xf4f6fa, r.w - 2, r.D - 1.8, z, q) for z, q in ((.45, .45), (1.1, .33), (1.6, .24))]; r.c(0xf08030, r.w - 2, r.D - 2.1, 1.58, 1.62, .04)
def i_gadget(r):                                        # 智能小家电
    for x, y in ((r.w * .27, 3.4), (r.w * .73, 3.4), (r.w * .5, 6)): r.b(0xf4f2ee, x, y, .04, 2.6, 1.1, .8); [pick((lambda q: r.c(0x3a3b40, q, y, .84, 1.2, .12, n=12), lambda q: r.o(0xf4f2ee, q, y, 1, .16, n=12, m=7), lambda q: r.b(0xe8a030, q, y, .84, .3, .22, .24, False), lambda q: (r.c(0xb8bcc0, q, y, .84, 1.5, .02), r.o(0x40c0ff, q, y, 1.55, .18, .04, .18, 14, 6))))(x - .9 + i * .6) for i in range(4)]
    r.e.pane(0x2a8a9a, 27, r.w * .2, r.w * .8, -r.D + .07, 1, 3.4); [r.o(0x30d0c0, 1 + i * 1.1, r.D - .3, 3.8, .06, k=1, n=6, m=4) for i in range(int(r.w / 1.1))]
def i_pets(r):                                          # 宠物用品：猫爬架、鱼缸、窝
    for x in (1.6, r.w - 2): r.c(0xc8a878, x, 6.4, .04, 2.4, .1, solid=True); [r.c(0xe8dcc8, x + q * .35, 6.4, z, z + .08, .42, n=12) for q, z in ((-1, .7), (1, 1.4), (-1, 2.1))]; r.o(0xe08a3a, x - .35, 6.4, .95, .2, .28, .17, 9, 6); r.o(0xe08a3a, x - .35, 6.08, 1.08, .13, n=9, m=6); [r.c(0xe08a3a, x - .35 + q, 6.08, 1.17, 1.27, .045, .005, 4) for q in (-.07, .07)]
    [(r.o(c, r.w / 2 + q, 4, .16, .55, .45, .16, 14, 6), r.o(0xf4ead8, r.w / 2 + q, 4, .24, .4, .32, .1, 12, 5)) for q, c in ((-1.5, 0x5a7a9a), (0, 0xc86a5a), (1.5, 0x6a9a6a))]; r.wallshelf(lambda x, y, z: (r.b(pick(MULTI), x, y, z, .24, .16, R(.2, .32), False), .32)[1], (.5, 1, 1.5, 2), 0xb08858); r.b(0xb08858, r.w - 1.6, 1.4, .04, 1.6, .5, 1, True, 24)
def i_paper(r):                                         # 文具手账：彩铅墙
    for i in range(int((r.w - 1) / .07)): x = .5 + i * .07; a = i / ((r.w - 1) / .07); c = [int(127 + 110 * sin(6.28 * a + q)) for q in (0, 2.1, 4.2)]; r.b(c[0] << 16 | c[1] << 8 | c[2], x, r.D - .1, 1.4 + .3 * sin(i * .1), .05, .05, 1.1, False)
    for x in (r.w * .27, r.w * .73): r.b(0xd8b888, x, 4, .04, 2.8, 1.3, .8, True, 24); [r.b(pick(MULTI), x - 1.1 + i * .37, 4 + q, .84, .28, .4, R(.03, .16), False) for i in range(7) for q in (-.3, .3)]
    r.wallshelf(lambda x, y, z: (r.c(pick(MULTI), x, y, z, z + .16, .06), .2)[1], (.9, 1.3, 1.7), 0xd8b888, 'left', 1.4); r.b(0xd8b888, r.w / 2, 7, .04, 2.2, .6, .95, True, 24)
def i_foodhall(r):                                      # 食集：一圈档口 + 中间长桌
    N = ('牛杂', '煲仔饭', '咖喱', '炸鸡', '沙拉', '豆花', '烧腊', '米粉'); n = 8; w = (r.w - 2) / n
    for i in range(n):
        x = 1 + (i + .5) * w; c = MULTI[i]; r.b(c, x, r.D - 2.2, .04, w - .5, .7, 1.05, True, 25); r.b(c, x, r.D - 2.3, 2.7, w - .3, 1.2, .5, False); r.t(N[i], x, r.D - 2.95, 2.95, .42, 0xfff0d0); [dish(r, x + q, r.D - 2.3, 1.1) for q in (-1.6, -.8, 0, .8, 1.6)]; r.b(0x3a3034, x, r.D - .3, .9, w - .6, .4, 1.6, False); [r.lamp(x + q, r.D - 2.2, 2.2, 0xc8803a, .14) for q in (-1.2, 1.2)]
    for x in [4 + i * 6 for i in range(int((r.w - 6) / 6) + 1)]:
        for y in (5, 9.5, 14, 18):
            if r.w - 17 < x < r.w - 8 and y < 8: continue
            r.table(x, y, 3.4, .9, 0xa87446); [r.stool(x + q, y + s, pick((0x2f6b58, 0xd9a24a, 0xb83a2a)), .46) for q in (-1.2, -.4, .4, 1.2) for s in (-.75, .75)]; [dish(r, x + q, y) for q in (-1, 0, 1)]
    [lantern(r, 3 + i * 4, 7 + (i % 3) * 5, 3.3, pick((0xffb060, 0xff8a4a, 0xffd890)), .3) for i in range(int(r.w / 4))]

# ====================== 室内一间店（商场、餐饮楼用） ======================
def unit(e, z, D, name, inside, line, floor=(0xb89870, 24), wall=0xe8e0d4, lamp=(1, .95, .87), col=0x222226, sc=0xfff0d8, at=None, group=0, H=4.2, who='店员'):
    global RM, ZO, TINT
    ZO = z; RM = group; L = e.L; P = e.p; m = L / 2; g = 1.45; lum = sum((wall >> k & 255) + (floor[0] >> k & 255) for k in (0, 8, 16)) / 1530; q = 1.36 - .46 * lum; TINT = tuple(c * q for c in lamp)
    quad(floor[0], floor[1], [P(0, 0, .04), P(L, 0, .04), P(L, -D, .04), P(0, -D, .04)], [(0, 0), (L, 0), (L, D), (0, D)]); quad(0xcfc9c0 if lum > .3 else 0x2a2628, 22, [P(0, 0, H - .02), P(L, 0, H - .02), P(L, -D, H - .02), P(0, -D, H - .02)]); e.pane(wall, 22, 0, L, -D + .02, 0, H)
    for s in (.04, L - .04): quad(wall, 22, [P(s, 0, 0), P(s, -D, 0), P(s, -D, H), P(s, 0, H)])
    for i in range(max(1, round(L / 4))): [e.box(0xfff0d8, 1, (i + .5) * L / max(1, round(L / 4)) - .45, (i + .5) * L / max(1, round(L / 4)) + .45, -y - .06, -y + .06, H - .08, H - .03) for y in (2.4, 6.4)]
    TINT = (1, 1, 1); e.box(col, 22, 0, L, -.28, .08, 3.2, H); [e.box(col, 22, a, b, -.28, .08, 0, 3.2) for a, b in ((0, .3), (L - .3, L), (m - g - .14, m - g), (m + g, m + g + .14))]
    for a, b in ((.3, m - g - .14), (m + g + .14, L - .3)): e.glass(a, b, -.1, .1, 3.2); e.box(col, 22, a, b, -.2, .02, 0, .1)
    sign(name, e, m, .1, 3.7, .56, sc); e.solid(0, m - g, -.3, .08, H); e.solid(m + g, L, -.3, .08, H); e.solid(0, L, -D - .1, -D + .12, H); e.solid(-.1, .1, -D, 0, H); e.solid(L - .1, L + .1, -D, 0, H)
    plat(min(P(0, 0, 0)[0], P(L, 0, 0)[0]), min(P(0, 0, 0)[1], P(0, -D, 0)[1]), max(P(0, 0, 0)[0], P(L, 0, 0)[0]), max(P(0, 0, 0)[1], P(0, -D, 0)[1]), z)
    c = [P(s, d, 0) for s in (0, L) for d in (.1, -D)]; ROOMS.append((min(v[0] for v in c), min(v[1] for v in c), max(v[0] for v in c), max(v[1] for v in c), z + H, name, *P(m, 0, 0)[:2], *e.n, z, 1))
    RM = len(ROOMS); TINT = tuple(c * q for c in lamp); inside(Room(e, L, D, H)); TINT = (1, 1, 1); RM = group; sx, sy = at or (m, D - 1.1); X, Y, _ = P(sx, -sy, 0); KEEP.append((who, line, X, Y, atan2(e.n[0], -e.n[1]))); ZO = 0

# ====================== 商场 ======================
MX0, MX1, MY0, MY1 = 24, 113, -44, 1; NY, SY, VN, VS_ = -8, -35, -13, -30; VX = ((33, 64), (72, 104)); XA, XB = (41, 84), (53, 95)   # 两组扶梯的 x
G = lambda k: 901 + k
def esc_gaps(k, side):                                  # 第 k 层（0 起）某侧栏板上的扶梯口
    on = (k % 2 == 0) == (side == 'N')
    if not on: return []
    a = [(x, 'up') for x in (XA if k % 2 == 0 else XB)] if k < 5 else []
    return [x for x, _ in a] + ([x for x in (XB if k % 2 == 0 else XA)] if k > 0 else [])
WD = (0xb89870, 24); WT = (0xe4e0da, 25); GY = (0xa8a6a2, 25); DK = (0x3c3a40, 25); RD = (0x6a4030, 24); F_ = fashion
N6 = ((24, 37), (37, 50), (53.8, 66), (66, 78.5), (78.5, 91), (91, 108.5)); S6 = ((24, 39), (39, 53.5), (53.5, 68), (68, 83), (83, 98), (98, 113))
def U(n, f, line, **k): return (n, f, line, k)
B, Wt, Dk = 0x222226, 0xf0ede6, 0x2a2628
MALL = [
 dict(N=[U('月白珠宝', jewel(0x2a2a34, 0xffe0a0), '这枚叫“初雪”，灯下看最好。', floor=WT, wall=0xdad4cc, col=0xc8a050, sc=0x2a2018), U('唇色实验', beauty(0xd85a7a), '镜子前随便坐，灯够亮。', floor=WT, wall=0xf4d8d8, col=0xf0b0bc, sc=0xa02040), U('一寸时光', jewel(0x3a4a42, 0xc0ffe0), '这只表每天慢三秒，刚好够等一个人。', floor=DK, wall=0x4a544e, col=0x24382e), U('小满花店', i_flower, '冬青花环今天最后三个。', floor=GY, wall=0xdfe4d4, col=0x4a6a4a), U('雾色皮具', F_((0x8a5a3a, 0x3a2a24, 0xc89a6a, 0xe0d0b8), 3, 0x8a5c38), '皮子是越用越亮的那种。', floor=WD, wall=0xd8ccb8, col=0x5a3a28), None],
      S=[U('山系造物', F_((0x4a5a3a, 0xc8a878, 0x7a6a4a, 0xe8e0d0), 0), '这件外套是给风大的日子做的。', floor=WD, col=0x3a4632), U('蓝调丹宁', F_((0x2a4a7a, 0x4a6a9a, 0x1a2a4a, 0x8aa8c8), 1, 0x4a5a6a), '裤脚可以现场改，二十分钟。', floor=GY, wall=0xc8d0d8, col=0x1a2a4a), U('桂里咖啡', i_coffee, '桂花拿铁，少糖刚好。', floor=GY, wall=0xe0d6c4, col=0x3d5a50, at=(3.2, 6)), U('白噪女装', F_((0xf0ece4, 0xd8d0c4, 0xb8b0a8, 0x8a8480), 2, 0xd8d0c4), '全店只有四种颜色。', floor=WT, wall=0xf0ece4, col=Wt, sc=0x4a4440), U('轻装旅人', F_((0xe08a3a, 0x3a6a8a, 0xe8e0d0, 0x2a3a44), 3), '箱子能当凳子坐，试试。', floor=GY, col=0xe08a3a, sc=0xffffff), U('糖纸配饰', beauty(0x5a9a9a), '发夹买二送一，随便挑。', floor=WT, wall=0xd0e8e4, col=0x5ab0a8)]),
 dict(N=[U('疾风跑步', i_sneaker, '跑道是真的，跑两步？', floor=(0xc08a54, 24), wall=0x26262a, col=0xe94f37, sc=0xffffff, at=(10.5, 7.4)), U('北坡雪具', F_((0xe94f37, 0x2a5a9a, 0xf0b840, 0xf4f4f4), 1, 0x9ab0c0), '今年的雪季就差你了。', floor=GY, wall=0xd0dce4, col=0x2a5a9a), U('拍立得仓', i_camera, '拍一张？挂绳子上就算展出了。', floor=DK, wall=0x34363c, col=0xe0a820, sc=0x2a2018, at=(8, 7.6)), U('轮上生活', i_bikes, '折叠车能带进地铁。', floor=GY, wall=0xd8d4cc, at=(8.6, 5.2)), U('溪谷户外', i_outdoor, '岩壁别爬太高。', floor=WD, wall=0xc8bfa8, col=0x2f5a48, at=(8.6, 7)), U('极光数码', i_gadget, '那个球会自己转，别怕。', floor=WT, wall=0xe8eef0, col=0x1a5a6a)],
      S=[U('锐角男装', F_((0x2a2a30, 0x5a5a62, 0x8a8a90, 0x3a4a5a), 0, 0x5a5a62), '领带打法贴在镜子上。', floor=DK, wall=0x8a8a88, lamp=(1, .92, .84)), U('红线女装', F_((0xc8302a, 0x2a2024, 0xe8d8c8, 0x8a1a24), 2), '这个红只染了一批。', floor=WT, wall=0xf0dcd4, col=0xa82028), U('毛球毛衣', F_((0xd8a048, 0x7a9a7a, 0xc86a5a, 0xe8dcc8, 0x6a7a9a), 1), '摸摸看，不扎。', floor=WD, wall=0xe8dcc4, col=0xc86a5a), U('街角滑板', i_sneaker, '板子可以踩，摔了算你的。', floor=(0x6a6a70, 25), wall=0x3a4a3a, col=0x3fb07a, sc=0x14201a, at=(10.5, 7.4)), U('镜面眼镜', i_glasses, '框架比脸宽半指最好看。', floor=WT, wall=0xf4f2ee, col=0x9ab0c0, at=(5, 7.4)), U('旧码头', F_((0x3a5a7a, 0xf0ece4, 0xb84a3a, 0xc8b898), 3, 0x6a7a8a), '海魂衫，永远不过时。', floor=WD, wall=0xc8d4dc, col=0x24466a)]),
 dict(N=[U('蹦跳乐园', i_ballpit, '大朋友也能进，脱鞋就行。', floor=(0xf0d8a0, 24), wall=0xbfe0ea, col=0xf0b840, sc=0x7a2a1a), U('木马玩具', i_toys, '小火车今天歇着，大熊随便抱。', floor=(0xe0c890, 24), wall=0xf0e0c0, col=0xe94f37, at=(8.9, 2.1)), U('彩铅手账', i_paper, '一百二十色，少一支都不行。', floor=WD, wall=0xf4f0e6, col=0x3f7ad0, sc=0xffffff), U('毛茸茸', i_pets, '橘猫是店长，我只是店员。', floor=WD, wall=0xe4ead8, col=0x6a9a6a), U('睡袋小孩', F_((0xf0b8c0, 0xa8d0c8, 0xf0dc9a, 0xb8c0e0), 1, 0xe0c8a0), '袖口多留了一截，能穿两年。', floor=WD, wall=0xf4e8e0, col=0xf0b8c0, sc=0x7a3a4a), U('大象书屋', i_books, '绘本在左边，最底下一格。', floor=WD, wall=0x5a3a24, col=0x4a6a5a, at=(2, 1.9))],
      S=[U('住进来', i_home, '床可以躺，别真睡着。', floor=WD, wall=0xe8e2d8, col=0x8a7a68), U('捏泥巴', i_pottery, '烧好了给你寄过去。', floor=GY, wall=0xe0d4c0, col=0xb06a4a, at=(5.7, 6.9)), U('听筒唱片', i_record, '耳机在右手边。', floor=(0x7a5a40, 24), wall=0x3f4a4e, at=(2.4, 1.5)), U('六弦', i_music, '最便宜那把，音色其实最好。', floor=WD, wall=0xd8c4a8, col=0x5a2a1a, at=(9.5, 2.3)), U('小展厅', i_gallery, '这期展的都是没画完的画。', floor=GY, wall=0xf6f4f0, col=Wt, sc=0x2a2a2e, at=(10.7, 2.1)), U('温室一角', F_((0x6a9a5a, 0xe8e0c8, 0xb8c8a0, 0x4a6a4a), 2, 0xa88a5a), '这层最暖和的就是这里。', floor=GY, wall=0xdce4d0, col=0x4a7a4a)]),
 dict(N=[U('转转寿司', p_belt, '红盘十八，蓝盘二十八。', floor=WD, wall=0xf0e8d8, col=0xc8302a, sc=0xffffff), U('蒸笼记', dine(0x8a5c38, 0x3f7a5a, 0xffd890, p_steam, 'square'), '虾饺刚上笼，等三分钟。', floor=GY, wall=0xe4e0c8, col=0x2f5a48), U('麻辣一家', i_hotpot, '微辣也很辣，想好。', floor=(0x5a4038, 25), wall=0x7a3a2a, lamp=(1, .66, .42), col=0x8a1a14, sc=0xffc060, at=(1.6, 7.9)), U('炉边披萨', dine(0xb08050, 0x2f6b48, 0xb83a2a, p_oven, 'square'), '薄底，边会鼓起来。', floor=(0xb8603a, 25), wall=0xf0e0c4, lamp=(1, .82, .6), col=0x2f6b48), U('老街烧腊', dine(0x5a2a1a, 0xd8a048, 0xff6a3a, p_duck, 'round'), '叉烧要半肥瘦，听我的。', floor=(0x8a4a34, 25), wall=0xe8c890, lamp=(1, .8, .56), col=0xa82a1a, sc=0xffe080), U('大海碗', dine(0x4a6a7a, 0xe8e0d0, 0x3a7a9a, p_tank, 'long'), '缸里的随便挑，现捞。', floor=GY, wall=0xc8dce0, col=0x1a4a5a)],
      S=[U('热浪墨西哥', dine(0xe0a040, 0xd84a3a, 0xf08a3a, p_cactus, 'square'), '绿色那瓶才是最辣的。', floor=(0xd89a5a, 25), wall=0xf0c878, lamp=(1, .86, .62), col=0x2a8a7a), U('锅气小炒', dine(0x8a5c38, 0x9a2a20, 0xffb060, p_wok, 'round'), '火大，油香，三分钟一盘。', floor=GY, wall=0xe8dcc8, col=0x3a3a3e, sc=0xff9040), U('樱下居食', dine(0xc89a68, 0x3a3a44, 0xffe0d0, p_blossom, 'booth'), '花是假的，酒是真的。', floor=WD, wall=0xf0e4dc, col=0x5a4a48, sc=0xffc0c8), U('一碗云吞', dine(0x6a4a34, 0xc8a060, 0xffe0a0, p_steam, 'long'), '汤底熬了八个小时。', floor=(0x6a7a6a, 25), wall=0xd8d4b8, col=0x3a5a4a), U('甜口', i_dessert, '最上面那颗草莓归你。', floor=(0xf4dce0, 25), wall=0xfbeef0, col=0xf08aa8, sc=0xffffff, at=(7, 6.8)), U('二楼茶事', i_tea, '这是四楼，店名没改而已。', floor=(0x8a6a48, 24), wall=0xe4d8c0, col=0x5a4430, at=(8.4, 6.2))]),
 dict(N=[U('星幕影院', i_cinema, '进场请走里面，三号厅还有座。', floor=DK, wall=0x3a1a22, lamp=(1, .7, .54), col=0x14141a, sc=0xffd070, at=(4.4, 7.3)), U('一号厅', i_auditorium, '嘘，片头要开始了。', floor=(0x3a2028, 24), wall=0x2a1a2a, lamp=(.7, .56, .7), col=0x14141a, sc=0xc0a0ff, at=(1, 1.4)), U('三号厅', lambda r: i_auditorium(r, 0x8a8a8e, 0x2a4a7a), '这场放的是黑白老片。', floor=(0x20283a, 24), wall=0x1a2030, lamp=(.56, .6, .8), col=0x14141a, sc=0x80c0ff, at=(1, 1.4)), U('电玩仓', i_arcade, '抓娃娃的诀窍是放弃。', floor=(0x2a2040, 25), wall=0x241a3a, lamp=(.86, .7, 1), col=0x5a2a8a, sc=0x60e0ff), U('爆浆烤肉', dine(0x2a2527, 0x8a3a2a, 0xc8803a, p_wok, 'booth'), '五花肉别翻太勤。', floor=DK, wall=0x4a3a34, lamp=(1, .72, .5), col=0x6a1a14), U('夜读书房', i_books, '开到凌晨，灯给你留着。', floor=WD, wall=0x3a2a20, lamp=(1, .8, .56), at=(2, 1.9))],
      S=[U('深海餐厅', i_aqua, '吃饭别盯着鱼看。', floor=(0x22343e, 25), wall=0x1a2a34, lamp=(.36, .74, 1), col=0x0e2430, sc=0x80e8ff, at=(6, 6.6)), U('铁锅炖', dine(0x5a3a24, 0xb83a2a, 0xff8a40, p_wok, 'round'), '锅盖掀开那一下最香。', floor=(0x6a5040, 25), wall=0xc8a070, lamp=(1, .78, .54), col=0x4a2a1a), U('番茄意面', dine(0xe8e0d4, 0xc8402a, 0xf0e8d8, p_oven, 'square'), '面要弹牙，不是没熟。', floor=WT, wall=0xf0d8c8, col=0xd84a30, sc=0xffffff), U('窑鸡先生', dine(0x8a6a48, 0xe0a030, 0xffc060, p_duck, 'booth'), '手撕，别讲究。', floor=GY, wall=0xe0c898, col=0xc87a20), U('面包巷', i_bakery, '栗子包今天多烤了一炉。', floor=(0xc8b090, 25), wall=0xf0e4cc, col=0x8a5c38, at=(5, 6.4)), U('奶茶研究所', i_coffee, '珍珠是早上现煮的。', floor=WT, wall=0xe8d8e8, col=0x7a5a9a, at=(3.2, 6))]),
 dict(N=[U('练到位', i_gym, '跑步机对着窗，雪天最好跑。', floor=DK, wall=0x4a4c52, col=0xd8402a, sc=0xffffff), U('静水瑜伽', F_((0xa8c0b0, 0xe8e0d0, 0xc8b8a0, 0x7a9a90), 2, 0xc8b090), '先把手机放进篮子里。', floor=WD, wall=0xe0e4d8, col=0x7a9a90), U('云端酒廊', pub(0xc080ff, 0x4a3a6a, 0x6a5a8a, 'round'), '窗外就是高街的灯。', floor=DK, wall=0x2a2438, lamp=(.86, .72, 1), sc=0xd0a0ff), U('天台火锅', i_hotpot, '最高的一口锅。', floor=(0x4a4448, 25), wall=0x4a2a34, lamp=(1, .68, .5), sc=0xffb060, at=(1.6, 7.9)), U('海胆与光', dine(0x3a4a5a, 0xe8c070, 0xffe8c0, p_tank, 'booth'), '今天只剩两份了。', floor=DK, wall=0x4a5a64, col=0x2a3a44, sc=0xffd880), U('星空咖啡', i_coffee, '坐靠窗那排，能看到圣诞树。', floor=DK, wall=0x34405a, lamp=(.9, .86, 1), col=0x24304a, at=(3.2, 6))],
      S=[(24, 68, U('冰面', i_rink, '鞋在门口换，摔了自己爬起来。', floor=(0xb8c4cc, 25), wall=0xd8e4ec, col=0x3f7ad0, sc=0xffffff, at=(20, 1))), U('滑手补给站', F_((0x3f7ad0, 0xf4f4f8, 0xe94f37, 0x2a2a3a), 1, 0x9ab0c0), '冰刀磨一次三十。', floor=GY, wall=0xd0dce4, col=0x24466a), U('热可可站', i_dessert, '滑完来一杯，加棉花糖。', floor=(0xe0d0c0, 25), wall=0xf0dcc8, col=0x6a3a24, at=(7, 6.8)), U('大排练室', i_music, '楼下听不见，放心弹。', floor=WD, wall=0x5a4a44, at=(9.5, 2.3))])]
for k, z in enumerate(FZ):
    RM = G(k); ZO = 0; TH = 4.3 if k < 5 else 4.2; e_ = z + TH; INDOOR = True; fc = (0xdcd6cc, 0xe0dcd4, 0xd8d2c6, 0xcfc8ba, 0xb8b2ac, 0xd8dce0)[k]
    ring = [(MX0, MX1, VN, NY), (MX0, MX1, SY, VS_), (MX0, VX[0][0], VS_, VN), (VX[1][1], MX1, VS_, VN), (VX[0][1], VX[1][0], VS_, VN)]
    if k == 0: ring += [(a, b, VS_, VN) for a, b in VX]
    for x0, x1, y0, y1 in ring: rect(fc, 25, x0, x1, y0, y1, z + .0375); plat(x0, y0, x1, y1, z)
    for x0, x1, y0, y1 in ring[:5]:
        rect(0xf0ece4, 22, x0, x1, y0, y1, e_); nx, ny = max(1, round((x1 - x0) / 4.4)), max(1, round((y1 - y0) / 4.4)); [rect(0xffecc8, 1, x0 + (i + .5) * (x1 - x0) / nx - .5, x0 + (i + .5) * (x1 - x0) / nx + .5, y0 + (j + .5) * (y1 - y0) / ny - .07, y0 + (j + .5) * (y1 - y0) / ny + .07, e_ - .02) for i in range(nx) for j in range(ny)]
    for x, n in ((MX0, 1), (MX1, -1)):                  # 东西端墙：星灯幕墙
        e = Edge((x, VN + 5 if n < 0 else SY), (x, SY if n < 0 else NY)) if n < 0 else Edge((x, NY), (x, SY)); e = Edge((x, NY), (x, SY)) if n > 0 else Edge((x, SY), (x, NY)); e = e if e.n[0] * n > 0 else Edge(e.p(e.L, 0, 0)[:2], e.a); e.pane(0xd8d2c4, 22, 0, e.L, .05, z, e_); [bulb(*e.p(R(.4, e.L - .4), .12, z + R(.5, 4)), .035, 0) for _ in range(46)]; [e.box(0xb8b2a4, 22, s, s + .06, .05, .1, z, e_) for s in range(0, int(e.L), 3)]; SOLID.append((x - .15, SY, x + .15, NY, e_, z)); sign('%dF' % (k + 1), e, e.L / 2, .14, z + 2.6, 1.1, 0x8a7a60)
    gN, gS = esc_gaps(k, 'N'), esc_gaps(k, 'S')
    if k:
        for a, b in VX: rail((b, VN), (a, VN), z, [(b - x - 1.75, b - x + 1.75) for x in gN if a < x < b]); rail((a, VS_), (b, VS_), z, [(x - a - 1.75, x - a + 1.75) for x in gS if a < x < b])
        for x, y0, y1 in ((VX[0][0], VS_, VN), (VX[1][1], VN, VS_), (VX[0][1], VN, VS_), (VX[1][0], VS_, VN)): rail((x, y1), (x, y0), z) if x in (VX[0][0], VX[1][0]) else rail((x, y1), (x, y0), z)
    if k < 5:                                           # 横跨中庭的扶梯，奇偶层交错方向
        for x in (XA if k % 2 == 0 else XB):
            ya, yb = (VN, VS_) if k % 2 == 0 else (VS_, VN); z1 = FZ[k + 1]; lo, hi = (z1, z) if k % 2 == 0 else (z, z1); d = 1 if hi > lo else -1
            stairs(x - 1.65, x - .05, VS_, VN, 'y', lo, hi, 0x4a4c52, v=1.0 * d); stairs(x + .05, x + 1.65, VS_, VN, 'y', lo, hi, 0x4a4c52, v=-1.0 * d)
    # 北侧通道口：二层通过街桥，其余层封墙；一层东头是临街大门
    for x0, x1 in ((50, 53.8), (108.5, 113)):
        if k == 1: rect(fc, 25, x0, x1, NY, MY1, z + .0375); rect(0xf0ece4, 22, x0, x1, NY, MY1, z + 3.8); plat(x0, NY, x1, MY1, z); [quad(0xe8e2d6, 22, [(x, NY, z), (x, MY1, z), (x, MY1, z + 4), (x, NY, z + 4)]) for x in (x0 + .02, x1 - .02)]; E((x0, NY), (x1, NY)).box(0x222226, 22, 0, x1 - x0, -.2, .08, z + 3.2, e_); sign('过街桥', E((x0, NY), (x1, NY)), (x1 - x0) / 2, .1, z + 3.7, .5, 0xffe0a0)
        elif not (k == 0 and x0 > 100): e = E((x0, NY), (x1, NY)); e.pane(0xd8d2c4, 22, 0, e.L, 0, z, e_); e.pane(pick((0xb8404a, 0x2f6b78, 0xc88a3a)), 27, .6, e.L - .6, .05, z + .5, z + 3); SOLID.append((x0, NY - .1, x1, NY + .2, e_, z))
        else: rect(fc, 25, x0, x1, NY, MY1, z + .0375); e = E((x0, NY), (x1, NY)); e.pane(0xd8d2c4, 22, 0, e.L, 0, z, e_); SOLID.append((x0, NY - .1, x1, NY + .2, e_, z))
    # 店铺
    for i, u in enumerate(MALL[k]['N']):
        if u: a, b = N6[i]; unit(E((a, NY), (b, NY)), z, MY1 - NY, *u[:3], group=G(k), **u[3])
    i = 0
    for u in MALL[k]['S']:
        if len(u) == 3: a, b, u = u; i += 3
        else: a, b = S6[i]; i += 1
        unit(E((b, SY), (a, SY)), z, SY - MY0, *u[:3], group=G(k), **u[3])
    GROUP[G(k)] = (MX0, MY0, MX1, MY1 + 13, z, z + 4.8, 70)
RM = 911; GROUP[911] = (MX0, MY0, MX1, MY1, 0, 29, 60)   # 中庭里的共用部分
for a, b in VX:                                         # 三角格天窗
    nx, ny = round((b - a) / 3.4), 5; P = lambda i, j: (a + (b - a) * i / nx, VS_ + (VN - VS_) * j / ny, 28.35 + .5 * sin(j / ny * pi)); rect(0x10162e, 1, a, b, VS_, VN, 28.9)
    for i in range(nx + 1):
        for j in range(ny + 1): i < nx and tube(0xe8eaee, 22, P(i, j), P(i + 1, j), .07, .07, 4); j < ny and tube(0xe8eaee, 22, P(i, j), P(i, j + 1), .07, .07, 4); i < nx and j < ny and tube(0xe8eaee, 22, P(i + (i + j) % 2, j), P(i + 1 - (i + j) % 2, j + 1), .06, .06, 4)
    for x in (a, b): E((x, VS_), (x, VN)).pane(0xf0ece4, 22, 0, VN - VS_, 0, 28.3, 28.9)
    for i in range(7): x = a + 3 + i * (b - a - 6) / 6; c = MULTI[(i * 2 + int(a)) % 8]; y = -21.5 + (i % 2) * 5 - 2.5; h0, h1 = 13 + (i * 5 % 7), 24; e = E((x - .7, y), (x + .7, y)); any(abs(x - q) < 2.6 for q in XA + XB) or (e.box(c, 22, 0, 1.4, -.02, .02, h0, h1), [sign(t, E(*q), .7, .04, h1 - 2, .62, 0xffffff) for t, q in (('冬日限定', ((x - .7, y), (x + .7, y))), ('冬日限定', ((x + .7, y), (x - .7, y))))])
    for i in range(140): bulb(a + 2 + R(0, b - a - 4), VS_ + 2 + R(0, 13), 28 - R(0, 1) ** 2 * 12, .045, i % 2)
e = E((72.3, VS_ + 1.5), (72.3, VN - 1.5)); e.box(0x14151a, 22, 0, e.L, -.3, 0, 15.8, 23.6); e.pane(0x9a3a5a, 27, .2, e.L - .2, .03, 16, 23.4)   # 东中庭大屏
for x, y, t in ((57.5, -21.5, '圣诞快闪'), (99.5, -21.5, '冬日市集')): e = E((x - 3, y - 2.6), (x + 3, y - 2.6)); r = Room(E((x - 3, y - 2.6), (x + 3, y - 2.6)), 6, 5, 4); r.b(0xf4f2ee, 3, 2.6, .04, 6, 4.4, .22); r.b(0xf4f2ee, 3, 4.6, .26, 5, .3, 2.6); r.t(t, 3, 4.4, 2.2, .6, 0xc8302a); [r.dummy(1.2 + i * 1.2, 2.4 + i % 2 * .8, pick(MULTI), pick(MULTI), 0xc8302a) for i in range(4)] if x < 70 else [(r.b(MULTI[i], 1 + i * 2, 2.4, .26, 1.5, 1, .9), r.b(MULTI[i + 2], 1 + i * 2, 2.4, 2.1, 1.8, 1.3, .1, False), [r.c(0x5a3a24, 1 + i * 2 + q, 2.9, .26, 2.1, .03, n=4) for q in (-.7, .7)]) for i in range(3)]
for x, y in ((36, -26), (36, -17), (47, -26), (60.5, -27.5), (76, -17), (76, -27), (90, -26), (89.5, -16.5)): seat(Room(E((x - 1, y), (x + 1, y)), 2, 2, 4), 1, .5, 0x8a7a68, 2); r = Room(E((x - 1, y), (x + 1, y)), 2, 2, 4); r.pot(2.5, .5, 1.6, 0xf0eeea)
r = Room(E((66, -26), (70, -26)), 4, 4, 4); r.b(0xf4f2ee, 2, .8, .04, 3.4, .8, 1.05); r.t('问询', 2, .36, .75, .4, 0x8a6a30); KEEP_EXTRA = ('服务台', '一共六层：一二层逛，三层带娃，四五层吃和看电影，六层滑冰。坐电梯最快。', 68, -25.9)
for q in ((66.7, -22.8, 69.3, -22.8), (69.3, -22.8, 69.3, -20.2), (69.3, -20.2, 66.7, -20.2), (66.7, -20.2, 66.7, -22.8)): e = E(q[:2], q[2:]); GL.append([e.p(0, 0, 0), e.p(e.L, 0, 0), e.p(e.L, 0, 28), e.p(0, 0, 28)]); e.box(0xb8bcc0, 22, -.08, .08, -.08, .08, 0, 28); [e.box(0xb8bcc0, 22, 0, e.L, -.06, .06, z - .5, z + .1) for z in FZ]
SOLID.append((66.6, -22.9, 69.4, -20.1, 29, 0)); LIFT = (68, -21.5)
for z in FZ: E((66.7, -22.85), (69.3, -22.85)).box(0xffd890, 1, 1.1, 1.5, 0, .05, z + 1.5, z + 1.7); E((69.3, -20.15), (66.7, -20.15)).box(0xffd890, 1, 1.1, 1.5, 0, .05, z + 1.5, z + 1.7)
RM = 0; INDOOR = False; vol(MX0, MY0, MX1, MY1, 0, 28.9); ZONE.append((MX0, MY0, MX1, MY1 + .02, -.5, 29.2, (1.10, 1.05, .98)))

# ====================== 过街桥与通道（2F） ======================
RM = 912; GROUP[912] = (49, 0, 123, 60, 0, 15, 60); z = FZ[1]
def tunnel(x0, x1, y0, y1, H=3.8):
    rect(0xd8d2c6, 25, x0, x1, y0, y1, z + .0375); rect(0xe8e4dc, 22, x0, x1, y0, y1, z + H); plat(x0 - .3, y0 - .3, x1 + .3, y1 + .3, z); vol(x0, y0 - .6, x1, y1 + .6, z - .3, z + H + .3); ZONE.append((x0 - .05, y0, x1 + .05, y1, z - .1, z + H + .1, (.92, .82, .68)))
    for x in (x0, x1): SOLID.append((x - .1, y0, x + .1, y1, z + H, z))
    for i in range(int((y1 - y0) / 2.5)): rect(0xffe6b8, 1, (x0 + x1) / 2 - .5, (x0 + x1) / 2 + .5, y0 + 1 + i * 2.5, y0 + 1.1 + i * 2.5, z + H - .02)
for x0, x1, yb in ((50.15, 53.65, 13.43), (108.65, 112.2, 13.86)):
    tunnel(x0, x1, MY1, yb); [quad(0xd8cfc0, 22, [(x, MY1, z), (x, yb, z), (x, yb, z + 3.8), (x, MY1, z + 3.8)]) for x in (x0, x1)]; tunnel(x0, x1, yb, 31.0 if x0 < 60 else 31.9)
    [bulb(x, yb + j * .35, z + 3.5 - .25 * abs(sin(j * .5)), .035, j % 2) for x in (x0 + .1, x1 - .1) for j in range(50)]

# ====================== 北边三层餐饮楼 ======================
LX0, LX1 = 50.2, 55.1; NX0 = -10.8; ZONE.append((NX0 - .1, 31.05, 55.1, 59.4, 5.3, 15, (.80, .70, .60))); ZONE.append((LX0, 31.05, 55.1, 59.4, -.1, 5.35, (.92, .78, .6)))
FB = [dict(S=[U('半盏酒馆', pub(0xffb050, 0x2f5a48, 0xc8a050, 'plants'), '热红酒，加肉桂和橙片。', floor=RD, wall=0x3a2620, lamp=(1, .72, .48), sc=0xffc070), U('麦芽工厂', dine(0x8a5c38, 0x3a3a3e, 0xc8803a, p_beer, 'long'), '缸里都是自己酿的。', floor=GY, wall=0x8a6a4a, lamp=(1, .8, .56), col=0x2a2a2e, sc=0xffb040), U('串起来', dine(0x3a2a20, 0xb83a2a, 0xff6a3a, p_wok, 'long'), '先来二十串？', floor=DK, wall=0x5a3a30, lamp=(1, .72, .5), col=0x7a1a14, sc=0xffd060), U('橘灯食堂', dine(0xa87446, 0xd87a2a, 0xffa040, p_steam, 'square'), '家常菜，米饭管够。', floor=WD, wall=0xe8cfa0, lamp=(1, .84, .6), col=0xc86a1a, sc=0xffffff)],
           N=[U('月台小酒', pub(0x60d0ff, 0x24466a, 0x3a5a7a, 'stage'), '九点有人唱歌，今天唱老歌。', floor=DK, wall=0x24303e, lamp=(.72, .84, 1), sc=0x80d8ff), U('砂锅与星', dine(0x5a4434, 0x5a7a4a, 0xffd080, p_steam, 'round'), '锅边那圈焦饭最好吃。', floor=(0x7a6a58, 25), wall=0xd0c0a0, col=0x3a4a3a), U('花间串烧', dine(0xc89a68, 0x7a3550, 0xffb0c0, p_blossom, 'booth'), '一杯梅酒，两串鸡皮。', floor=WD, wall=0xe8d4cc, lamp=(1, .82, .72), col=0x5a2a3a, sc=0xffc0d0), U('团团生煎', dine(0xb08050, 0x3f7a9a, 0xffe0b0, p_steam, 'square'), '先咬小口，汤会烫。', floor=GY, wall=0xdce0d0, col=0x24566a)]),
      dict(S=[U('圆环', pub(0xff5a8a, 0x7a2a4a, 0x3a2030, 'round'), '坐哪儿都是正对面。', floor=DK, wall=0x34202c, lamp=(1, .66, .76), sc=0xff80a8), U('夜航精酿', dine(0x4a3a30, 0x24466a, 0x4a8ab0, p_beer, 'round'), '这桶叫“首班车”。', floor=DK, wall=0x3a4650, lamp=(.86, .84, .9), sc=0x90d0ff), U('黑胶夜', pub(0xa070ff, 0x3a2a5a, 0x5a4a7a, 'vinyl'), '点歌写纸条，压在杯子底下。', floor=RD, wall=0x2a2034, lamp=(.86, .7, 1), sc=0xc0a0ff), U('露台餐吧', dine(0x8a8a80, 0x4a7a5a, 0xffe8c0, p_cactus, 'square'), '晚一点能听见楼下的歌。', floor=WD, wall=0xc8ccb4, col=0x3a5a40)],
           N=[U('飞镖俱乐部', pub(0x60ff90, 0x2f5a3a, 0x4a3a24, 'darts'), '输的人请下一轮。', floor=RD, wall=0x2a3a2c, lamp=(.92, .92, .7), sc=0x90ffb0), U('一口威士忌', pub(0xffa040, 0x6a3a1a, 0xa87446, 'bar'), '不加冰，先闻一下。', floor=RD, wall=0x3a2618, lamp=(1, .74, .46), sc=0xffc060), U('深夜面档', dine(0x5a3a24, 0xc8302a, 0xff5a30, p_wok, 'long'), '最后一碗永远留给晚归的人。', floor=GY, wall=0xb89a78, lamp=(1, .78, .54), col=0x8a1a14, sc=0xffe0a0), U('银河爵士', pub(0x4a90ff, 0x1a2a5a, 0x24304a, 'stage'), '萨克斯手堵在路上，先放唱片。', floor=DK, wall=0x141c34, lamp=(.66, .78, 1.05), sc=0x80b0ff)])]
for k in (1, 2):
    z = FZ[k]; RM = 920 + k; GROUP[RM] = (NX0, 31, 55.2, 59.5, z, z + 4.8, 55); hx = (LX0, LX0 + 1.7) if k == 1 else (LX0 + 1.75, LX0 + 3.4); hy = (40, 54)
    fl = [(NX0, 48.4, 42.5, 47.5), (48.4, LX1, 31.05, hy[0]), (48.4, LX1, hy[1], 59.3), (48.4, hx[0], *hy), (hx[1], LX1, *hy)]
    for x0, x1, y0, y1 in fl:
        if x1 - x0 > .05: rect(0x7a6450, 24, x0, x1, y0, y1, z + .0375); plat(x0, y0, x1, y1, z)
    rect(0x3a3430, 22, NX0, 48.4, 42.5, 47.5, z + 4.2); rect(0x3a3430, 22, 48.4, LX1, 31.05, 59.3, z + 4.2 if k == 2 else z + 4.25) if k == 2 else [rect(0x3a3430, 22, x0, x1, y0, y1, z + 4.25) for x0, x1, y0, y1 in ((48.4, LX1, 31.05, 40), (48.4, LX1, 54, 59.3), (48.4, LX0 + 1.75, 40, 54), (LX0 + 3.4, LX1, 40, 54))]
    [lantern(Room(E((x, 45), (x + 1, 45)), 1, 1, z + 4.2), 0, 0, z + 3.3, pick((0xff8a40, 0xffb060, 0xff6a4a)), .2) for x in range(-8, 48, 4)]; [bulb(NX0 + i * .5, y, z + 3.9 - .2 * abs(sin(i * .7)), .035, i % 2) for i in range(118) for y in (42.8, 47.2)]
    for x0, y0, x1, y1 in ((NX0, 42.5, NX0, 47.5), (48.4, 47.5, 48.4, 59.3), (48.4, 31.05, 48.4, 42.5), (LX1, 31.05, LX1, 59.3), (48.4, 59.3, LX1, 59.3), (53.75, 31.1, LX1, 31.1), (48.4, 31.1, 50.1, 31.1)): quad(0x6a4a3a, 20, [(x0, y0, z), (x1, y1, z), (x1, y1, z + 4.25), (x0, y0, z + 4.25)], [(x0 + y0, z), (x1 + y1, z), (x1 + y1, z + 4.25), (x0 + y0, z + 4.25)]); SOLID.append((min(x0, x1) - .12, min(y0, y1) - .12, max(x0, x1) + .12, max(y0, y1) + .12, z + 4.2, z))
    if k == 2: E((LX1, 31.12), (48.4, 31.12)).pane(0x6a4a3a, 20, 0, LX1 - 48.4, 0, z, z + 4.2); SOLID.append((48.4, 31, LX1, 31.25, z + 4.2, z))
    rail((hx[0], hy[0]), (hx[0], hy[1]), z, white=False); rail((hx[1], hy[0]), (hx[1], hy[1]), z, white=False); rail((hx[0], hy[0]), (hx[1], hy[0]), z, white=False) if k == 1 else rail((hx[0], hy[1]), (hx[1], hy[1]), z, white=False)
    for i in range(4): a, b = NX0 + i * 14.8, NX0 + (i + 1) * 14.8; u = FB[k - 1]['S'][i]; unit(E((b, 42.5), (a, 42.5)), z, 11, *u[:3], group=RM, **u[3]); u = FB[k - 1]['N'][i]; unit(E((a, 47.5), (b, 47.5)), z, 11.6, *u[:3], group=RM, **u[3])
    vol(NX0 - .1, 31.05, LX1 + .1, 59.4, z - .2, z + 4.7); sign('%dF 食与酒' % (k + 1), E((LX1, 59.2), (48.4, 59.2)), 3.3, .1, z + 2.9, .7, 0xffc070)
# 一层门厅和楼梯
RM = 920; GROUP[920] = (LX0, 31, LX1, 59.4, 0, 5.4, 60); vol(LX0 - .1, 30.2, LX1 + .1, 59.4, -1, 5.3); rect(0x7a6450, 24, LX0 - .1, LX1, 31, 59.3, .0375); rect(0x3a3430, 22, LX0 + 1.7, LX1, 31.05, 59.3, 5.1); rect(0x3a3430, 22, LX0, LX0 + 1.7, 31.05, 40, 5.1); rect(0x3a3430, 22, LX0, LX0 + 1.7, 54, 59.3, 5.1)
for x, y0, y1 in ((LX0, 31, 59.3), (LX1, 31, 59.3)): quad(0x9a5540, 20, [(x, y0, 0), (x, y1, 0), (x, y1, 5.3), (x, y0, 5.3)], [(y0, 0), (y1, 0), (y1, 5.3), (y0, 5.3)]); SOLID.append((x - .12, y0, x + .12, y1, 5.1, 0))
quad(0x9a5540, 20, [(LX0, 59.2, 0), (LX1, 59.2, 0), (LX1, 59.2, 5.3), (LX0, 59.2, 5.3)], [(LX0, 0), (LX1, 0), (LX1, 5.3), (LX0, 5.3)]); SOLID.append((LX0, 59.1, LX1, 59.4, 5, 0)); [bulb(x, 31.5 + i * .4, 4.7 - .2 * abs(sin(i * .6)), .035) for x in (LX0 + .2, LX1 - .2) for i in range(68)]
stairs(LX0 + .08, LX0 + 1.62, 40, 54, 'y', 0, FZ[1], 0x8a6a4a, k=24, under=0x3a3430); stairs(LX0 + 1.83, LX0 + 3.32, 40, 54, 'y', FZ[2], FZ[1], 0x8a6a4a, k=24, under=0x3a3430)
RM = 0; e = E((50.11, 30.98), (55.19, 31.02)); [e.box(0x3a2a22, 22, *q) for q in ((0, .3, -.3, .15, 0, 4.7), (e.L - .3, e.L, -.3, .15, 0, 4.7), (0, e.L, -.3, .7, 3.6, 4.7))]; sign('食与酒 上楼', e, e.L / 2, .74, 4.15, .72, 0xffc070); [e.box(c, 27 if 0 else 22, .5 + i * 1.45, 1.6 + i * 1.45, .7, .74, 3.62, 3.7) for i, c in enumerate((0xffb050, 0xffb050, 0xffb050))]; light(*e.p(e.L / 2, 1.5, 0)[:2], 7, (1, .7, .4), .6)
def gate(a, b, s0, s1, c, h, H=4.7):                     # 桥洞两侧的外墙
    e = E(a, b); [e.pane(c, 10, *q) for q in ((0, s0, 0, H, h), (s1, e.L, 0, H, h), (s0, s1, 0, 9.35, h), (s0, s1, 0, H, 5.1)) if q[1] - q[0] > .02]
gate((50.11, 30.98), (55.19, 31.02), .04, 3.55, 0x6a4a3a, 16)
# 东边楼二层：食集
z = FZ[1]; RM = 930; GROUP[930] = (63, 32, 122.5, 58, z, z + 4.6, 60); ZO = z; TINT = (1, .92, .8); e = E((121.6, 32.4), (63.5, 32.0)); fe = Edge((63.5, 57.8), (121.6, 57.8)); r = Room(E((63.5, 32.3), (121.6, 32.3)), 58.1, 25.5, 4.6)
rect(0xb8a48a, 25, 63.5, 121.6, 32.3, 57.8, .0375); rect(0x7a7066, 22, 63.5, 121.6, 32.3, 57.8, 4.5); [quad(0xc8b090, 22, [(*a, 0), (*b, 0), (*b, 4.5), (*a, 4.5)]) for a, b in (((63.5, 32.3), (63.5, 57.8)), ((121.6, 32.3), (121.6, 57.8)), ((63.5, 57.8), (121.6, 57.8)), ((63.5, 32.3), (108.6, 32.3)), ((112.2, 32.3), (121.6, 32.3)))]
[SOLID.append(q) for q in ((63.4, 32, 63.7, 58, 4.5), (121.4, 32, 121.8, 58, 4.5), (63, 57.6, 122, 58, 4.5), (63, 32.1, 108.6, 32.4, 4.5), (112.2, 32.1, 122, 32.4, 4.5))]; plat(63.5, 31.7, 121.6, 57.8, z); ROOMS.append((63.5, 32.2, 121.6, 57.8, z + 4.5, '水边食集', 110.4, 32.3, 0, -1, z, 1)); RM = len(ROOMS); i_foodhall(r); RM = 0; KEEP.append(('食集经理', '八个档口随便点，端到长桌上一起吃。', 104, 47, 0)); ZO = 0; TINT = (1, 1, 1)
vol(63.4, 31.6, 121.7, 57.9, z - .2, z + 4.6); ZONE.append((63.4, 32.2, 121.7, 57.9, z - .1, z + 4.6, (.95, .84, .7)))
gate((108.47, 31.86), (112.17, 31.9), .1, 3.62, 0xc4a478, 21, 0); [E(*q).pane(0xc4a478, 10, 0, 3.7, .01, 0, 5.1) for q in (((108.47, 31.86), (112.17, 31.9)), ((112.33, 13.87), (108.63, 13.84)))]; gate((112.33, 13.87), (108.63, 13.84), .1, 3.62, 0xb8b4ac, 43, 0)

# ====================== 临街商场大门（1F） ======================
e = E((108.63, 13.84), (91.15, 13.71)); D = 12.8; RM = 913; GROUP[913] = (91, 0, 109, 14, 0, 9, 80); front(e, 8.4, '', '', 0, e.L / 2); [rect(c, k, 91.2, 108.55, MY1 - .1, 13.75, h) for c, k, h in ((0xdcd6cc, 25, .0375),)]; rect(0xf0ece4, 22, 91.2, 108.55, MY1, 13.75, 5.2)
[rect(0xffecc8, 1, 94 + i * 4, 95 + i * 4, 3 + j * 4, 3.15 + j * 4, 5.18) for i in range(4) for j in range(3)]; [(quad(0xe8e2d6, 22, [(x, MY1 - .2, 0), (x, 13.7, 0), (x, 13.7, 5.3), (x, MY1 - .2, 5.3)]), SOLID.append((x - .12, MY1 - .2, x + .12, 13.7, 5.2, 0))) for x in (91.22, 108.5)]; rect(0xdcd6cc, 25, 91, 108.5, NY, MY1, .0375); rect(0xf0ece4, 22, 91, 108.5, NY, MY1, 4.28)
[(quad(0xe8e2d6, 22, [(x, NY, 0), (x, MY1, 0), (x, MY1, 4.3), (x, NY, 4.3)]), SOLID.append((x - .12, NY, x + .12, MY1, 4.3, 0))) for x in (91.05, 108.48)]; E((91, MY1 + .01), (108.5, MY1 + .01)).pane(0xf0ece4, 22, 0, 17.5, 0, 4.28, 5.2)
r = Room(E((108.5, 6), (91.2, 6)), 17.3, 5, 5); tree_s(r, 2.4, 3, 3.6); tree_s(r, 14.9, 3, 3.6); sign('万象冬夜', E((91, 1.2), (108.5, 1.2)), 8.75, .1, 4.75, .8, 0xc8302a); vol(91.1, MY1 - .2, 108.6, 14.5, -1, 5.3); ZONE.append((91.1, MY1 - .1, 108.6, 13.6, -.1, 5.4, (.98, .9, .8)))
RM = 0; UP['stone'](e, 8.4, 43, None); sign('商场入口', e, e.L / 2, .72, 8.65, .9, 0xffe0b0); light(100, 16, 9, (1, .86, .62), .6)

# ====================== 华为：两层通透玻璃，石阶大楼梯 ======================
hx0, hx1, hy0, hy1 = -50.3, -23.2, -17.6, 11.7; z2 = FZ[1]; HO = (-42, -30.5, -9.5, -3)                       # 二层洞口
ribb = [tuple(a) for b in S['buildings'] if b['id'] == 782886841 for a in b['p']]
RM = 914; GROUP[914] = (-52, -18, -21, 12, 0, 11, 80); T_ = tris(ribb)
for t in T_: quad(0xd8d8d6, 25, [(*t[0], .0375), (*t[1], .0375), (*t[2], .0375), (*t[2], .0375)], [t[0], t[1], t[2], t[2]]); quad(0xf4f6f8, 22, [(*t[0], 9.75), (*t[1], 9.75), (*t[2], 9.75), (*t[2], 9.75)])
xa, xb, ya, yb = HO; X0, X1, Y0_, Y1_ = -51.4, -21.9, -17.3, 11.2
for q in ((X0, X1, Y0_, ya), (X0, X1, yb, Y1_), (X0, xa, ya, yb), (xb, X1, ya, yb)): rect(0xe0e0de, 25, *q, z2 + .0375); rect(0xf4f6f8, 22, *q, 4.75); plat(q[0], q[2], q[1], q[3], z2)
for a, b in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))): Edge(a, b).box(0x8f8a86, 22, 0, math.dist(a, b), -.02, .2, 4.7, z2 + .05)
rail((xa, ya), (xb, ya), z2, white=False); rail((xb, yb), (xa, yb), z2, white=False); rail((xa, yb), (xa, ya), z2, white=False) if 0 else None
stairs(xa + 1.4, xb, yb - 3, yb - .1, 'x', 0, z2, 0xb8b0a4, k=25, under=0x8f8a86); rail((xb, yb - 3), (xb, ya), z2, white=False); rail((xa, yb), (xa, ya), z2, white=False)
for i in range(6): s0, s1 = xa + 1.4 + i * 1.6, xa + 3 + i * 1.6; E((s0, ya + .2), (s1, ya + .2)).box(0xb8b0a4, 25, 0, 1.6, -(yb - 3 - ya - .3), 0, 0, .55 + i * .8); SOLID.append((s0, ya + .2, s1, yb - 3.1, 4, 0)); i % 2 and E((s0 + .4, ya + 1), (s0 + 1.2, ya + 1)).box(0xc79a66, 24, 0, .5, -.5, 0, 1.0 + i * .8, 1.05 + i * .8)
for x in (-47.5, -26):
    for y in (-13.5, -1, 7.5): cyl(0x8a8684, 22, x, y, 0, 4.75, .42, n=16); cyl(0x8a8684, 22, x, y, z2, 9.75, .42, n=16); CIRC.append((x, y, .45, 0)); CIRC.append((x, y, .45, z2))
for lv, zz in ((0, 4.72), (1, 9.72)):
    for x in range(-49, -23, 4):
        for y in (-15, -11.5, 0, 3.5, 7): rect(0xaaa79c, 1, x, x + 3.4, y, y + 1.6, zz)
for lv in (0, 1):
    ZO = z2 * lv; r = Room(E((hx1, hy1), (hx0, hy1)), 27.1, 29.3, 4.6)
    for x in (4.2, 10.4, 16.7, 22.9):
        for y in ((4, 7.6, 24.6) if lv == 0 else (3.6, 24.8)):
            if lv == 0 and y > 20 and 9 < x < 18: continue
            r.b(0xc79a66, x, y, .76, 3.8, 1.3, .09, True, 24); r.e.solid(x - 1.9, x + 1.9, -y - .65, -y + .65, .85); [r.b(0xdedcd8, x + q, y, .04, .12, 1.2, .72, False) for q in (-1.7, 1.7)]; [(r.b(0x14161a, x - 1.5 + i * .5, y + q, .86, .2 if i % 3 else .4, .02, .3 if i % 3 else .28, False), r.pic(pick((0x5fa8e0, 0xe88a5a, 0x7fd0b0, 0xd070a0, 0xf0d070)), x - 1.5 + i * .5, y + q - .014, .88, .16 if i % 3 else .36, .24, 1)) for i in range(7) for q in (-.3, .35)]
    [r.pot(x, y, 2.2, 0x9a9690) for x, y in ((1.2, 1.6), (25.9, 1.6), (25.9, 27.2))]
ZO = 0; e = E((-28, -15.6), (-24.2, -15.6)); e.box(0x1a1a1e, 22, 0, 3.8, -.2, 0, .3, 3.6); e.pane(0xc84a7a, 27, .1, 3.7, .02, .4, 3.5); SOLID.append((-28, -15.6, -24.2, -15.4, 3.6, 0))
ne, se = E((-23.16, -17.37)[::1], (-50.35, -17.81)), E((-50.35, -17.81), (-23.16, -17.37)); nf = E((-23.36, 11.84), (-50.25, 11.45))
[front(q, 4.75, 'white', '', 0, q.L / 2) for q in (nf, se)]
for x in (hx0 - 1.15, hx1 + 1.45): SOLID.append((x - .1, hy0, x + .1, hy1, 4.7, 0)); SOLID.append((x - .1, hy0, x + .1, hy1, 9.7, z2))
for x, y in ((-51, -16.9), (-51, 10.8), (-22.2, -16.6), (-22.2, 11)): SOLID.append((x - .7, y - .7, x + .7, y + .7, 9.7, 0))
for y in (-17.45, 11.5): SOLID.append((-51.5, y - .1, -21.6, y + .1, 9.7, z2))
def petals(e, s, z, R_, d=.22):                          # 花瓣标志（简化手绘）：八片，左右对称，越往下越小
    for sg in (-1, 1):
        for a, l, w in ((13, 1, .30), (38, .97, .30), (64, .86, .27), (91, .68, .20)):
            a = math.radians(a) * sg; pt = lambda u, v: e.p(s + (sin(a) * u + cos(a) * v) * R_, d, z + (cos(a) * u - sin(a) * v) * R_); pr = [(.16, .02), (.40, .55), (.62, .95), (.80, 1), (.93, .72), (1, .12)]
            for (u0, w0), (u1, w1) in zip(pr, pr[1:]): quad(0xd8142c, 1, [pt(u0 * l, -w0 * w / 2), pt(u0 * l, w0 * w / 2), pt(u1 * l, w1 * w / 2), pt(u1 * l, -w1 * w / 2)])
RM = 0; sh = 1.3 if LOGO else 0; [(q.box(0x2c3036, 22, q.L / 2 - 5, q.L / 2 + 5, .08, .16, 6.75, 9.05), sign('HUAWEI', q, q.L / 2 + sh, .2, 7.9, 1.75, 0xffffff), LOGO and petals(q, q.L / 2 - 3.5, 7.45, 1.15)) for q in (nf, se)]
ROOMS.append((-51.4, -18.3, -21.9, 12.4, 4.7, '华为旗舰店', *nf.p(nf.L / 2, 0, 0)[:2], *nf.n, 0, 0)); ROOMS.append((-51.4, -18.3, -21.9, 12.4, 9.7, '华为旗舰店 2F', -30.4, -4.4, -1, 0, z2, 2)); KEEP.append(('华为店员', '桌上的都是真机，随便玩。二楼从石阶上去，坐台阶上歇会儿也行。', -36, 1.5, pi)); ZO = z2; KEEP.append(('华为店员', '楼上看得到广场那棵圣诞树，亮灯的时候最好看。', -33, -13.2, 0)); ZO = 0
vol(-51.7, -17.9, -21.6, 11.7, -1, 9.8); ZONE.append((-51.75, -17.75, -21.55, 11.8, -.1, 9.9, (.94, .92, .88))); [light(x, y, 9, (1, .96, .88), .42) for x in (-45, -36.5, -28) for y in (-12, -3, 6)]
[[E((a, b), (c, b)).box(0xb8b4ae, 0, 0, c - a, -1.7, 0, 0, .28 + i * .3) for i, (a, c) in enumerate(((-20.6 + j * .5, -16.8) for j in range(7)))] for b in (-17, -15.2, -13.4)]; SOLID.append((-20.8, -17.2, -16.6, -11.4, 3, 0))   # 商场侧的台阶
e = E((-44, -8), (-29, -8)); quad(0xf4f5f6, 22, [(-46, -11, 11.05), (-27, -11, 11.05), (-27, 5, 11.05), (-46, 5, 11.05)]); [E(*q).glass(0, math.dist(*q), 0, 11, 13.2) for q in (((-44, -9), (-29, -9)), ((-29, -9), (-29, 3)), ((-29, 3), (-44, 3)), ((-44, 3), (-44, -9)))]; [quad(0xf6f5f2, 22, [(-46, -11, h), (-27, -11, h), (-27, 5, h), (-46, 5, h)]) for h in (13.2, 13.5)]; [E(*q).box(0xf6f5f2, 22, 0, math.dist(*q), -.05, .05, 13.2, 13.5) for q in (((-46, -11), (-27, -11)), ((-27, -11), (-27, 5)), ((-27, 5), (-46, 5)), ((-46, 5), (-46, -11)))]

# ====================== 优衣库：一高一低两个深色框玻璃盒，每层窗边一排模特 ======================
UL, UM, UR = (-166.93, -144.57), (-144.57, -128.69), (-128.69, -119.98); ub = -13.5; RM = 915; GROUP[915] = (-167, -37, -119, -6, 0, 17, 110)
def man(x, y, z, c, d): cyl(d, 22, x - .08, y, z + .05, z + .9, .06, .09, 5, False); cyl(d, 22, x + .08, y, z + .05, z + .9, .06, .09, 5, False); cyl(c, 22, x, y, z + .8, z + 1.45, .2, .19, 7); ball(0xf0ece4, 22, x, y, z + 1.7, .11, .11, .14, 6, 5)
UC = (0xd83a34, 0xf4f2ee, 0x2a2a30, 0x3a5a8a, 0xe0b040, 0x5a7a5a, 0xc8b8a0, 0xe88a9a)
def ubox(a, b, lv, h, back=2.4, door=False):                         # 立面：a→b 朝外，lv 各层地面高度
    e = E(a, b); L = e.L; n = round(L / 1.15); fr = 0x1e2126
    gap = lambda q: door and abs(q - L / 2) < 1.36
    for i in range(n + 1): e.box(fr, 22, L * i / n - .05, L * i / n + .05, -.02, .3, 3 if gap(L * i / n) else 0, h, False)
    for q in ((0, L, -.1, .45, h - .35, h), (0, .28, -.1, .45, 0, h), (L - .28, L, -.1, .45, 0, h)): e.box(fr, 22, *q)
    for j, z in enumerate(lv):
        top = lv[j + 1] - .5 if j + 1 < len(lv) else h - .35
        if j: e.box(fr, 22, 0, L, -.2, .32, z - .5, z + .05)
        [e.glass(*q, 0, *w) for q, w in ((((0, L / 2 - 1.4), (.05, top)), ((L / 2 + 1.4, L), (.05, top)), ((L / 2 - 1.4, L / 2 + 1.4), (3, top))) if door and not j else (((0, L), (z + .05, top)),))]
        if j == 2: e.pane(0xf0dcb4, 21, 0, L, -back, z, top); [quad(0xe8e4dc, 22, [e.p(0, 0, q), e.p(L, 0, q), e.p(L, -back, q), e.p(0, -back, q)]) for q in (z + .02, top)]
        for i in range(n): m = L * (i + .5) / n; x, y, _ = e.p(m, -.8, 0); j and man(x, y, z, UC[(i * 3 + j) % 8], UC[(i * 5 + j * 2) % 8])
        j and e.box(0xfff0d0, 1, .3, L - .3, -1.2, -1.1, top - .08, top - .03)
LV = [0, 5.4, 10.8]
ubox((UL[0], -36.24), (UL[1], -36.2), LV, 16); ubox((UM[0], -32.5), (UM[1], -32.46), LV[:2] + [10.4], 13.6, door=True)
for a, b, h in (((UL[1], -36.2), (UL[1], -32.5), 16), ((UM[1], -32.46), (UM[1], -16.05), 13.6), ((-128.71, -16.05), (-119.98, -16.04), 12), ((-119.98, -16.04), (-120, -6.63), 12), ((-120, -6.63), (-138.65, -6.67), 13.6), ((-138.65, -6.67), (-138.65, -10.12), 13.6), ((-138.65, -10.12), (-155.59, -10.15), 13.6), ((-155.59, -10.15), (-155.59, -13.33), 13.6), ((-155.59, -13.33), (-166.97, -13.35), 16), ((-166.97, -13.35), (-166.93, -36.24), 16)): e = E(a, b); e.pane(0x2c3036, 10, 0, e.L, .08, 0, h); fins(e, 0x1e2126, 0, e.L, 0, h, 1.2, .02, .25); e.L > 6 and [wins(e, .6, e.L - .6, q + 1, q + 4, round(e.L / 1.2), 1, .01) for q in (0, 5.4)]
[rect(0x3a3d42, 0, *q) for q in ((UL[0], UL[1], -36.2, ub, 16), (UM[0], UM[1], -32.5, -10, 13.6), (-138.6, -120, -16, -6.7, 13.6))]
def usq(e, s, z, h, d=.55): e.box(0xa01018, 1, s - h / 2, s + h / 2, d - .12, d, z - h / 2, z + h / 2); e.box(0xd8202a, 1, s - h / 2 + .02, s + h / 2 - .02, d, d + .01, z - h / 2 + .02, z + h / 2 - .02)  if 0 else None; blocks(e, s, z, h, d + .04) if LOGO else sign('优衣库', e, s, d + .01, z, h * .3, 0xffffff)
def blocks(e, s, z, h, d):                               # 红底白字两行方块字母（简化手绘）
    G_ = dict(U=((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 1, 1)), N=((0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)), I=((.5, 0, .5, 1),), Q=((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0), (.6, .35, 1.12, -.12)), L=((0, 1, 0, 0), (0, 0, 1, 0)), O=((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)))
    cw, ch, t = .17 * h, .27 * h, .032 * h
    for row, w in enumerate(('UNI', 'QLO')):
        for i, c in enumerate(w):
            for x0, y0, x1, y1 in G_[c]:
                X0, X1 = s + (i - 1) * .285 * h + (x0 - .5) * cw, s + (i - 1) * .285 * h + (x1 - .5) * cw; Z0, Z1 = z + (.07 - .41 * row) * h + y0 * ch, z + (.07 - .41 * row) * h + y1 * ch; m = math.hypot(X1 - X0, Z1 - Z0); ux, uz = (X1 - X0) / m * t, (Z1 - Z0) / m * t
                quad(0xffffff, 1, [e.p(X0 - ux + uz, d, Z0 - uz - ux), e.p(X1 + ux + uz, d, Z1 + uz - ux), e.p(X1 + ux - uz, d, Z1 + uz + ux), e.p(X0 - ux - uz, d, Z0 - uz + ux)])
um, ul = E((UM[0], -32.5), (UM[1], -32.46)), E((UL[0], -36.24), (UL[1], -36.2)); RM = 0; usq(um, 12.6, 12, 2.2); usq(um, 7.9, 4.6, 1.1); usq(ul, .9, 4.9, 1.2); light(-137, -36, 13, (1, .86, .66), .7); light(-156, -39.5, 12, (1, .86, .66), .7)
usq(E((-128.6, -35.7), (-128.6, -33.1)), 1.3, 8.2, 2.4, .12); usq(E((-128.6, -33.1), (-128.6, -35.7)), 1.3, 8.2, 2.4, .12)   # 东南角挑出的灯箱，从广场就能看见
e = E((-43.8, -41.4), (-41.5, -40.95)); cyl(0x2a2527, 22, *e.p(1.17, -.12, 0)[:2], 0, 3.3, .06); CIRC.append((*e.p(1.17, -.12, 0)[:2], .2, 0))   # 指路牌
for i, (t, c) in enumerate((('← 优衣库 90米', 0xb01a20), ('华为 40米 →', 0x2c3036), ('商场 · 餐饮 →', 0x2f5a48), ('敬礼 18米 →', 0xb8862a))): e.box(c, 22, .05, 2.3, -.06, 0, 2.72 - i * .52, 3.16 - i * .52); sign(t, e, 1.17, .02, 2.94 - i * .52, .36, 0xffffff)
SAL = (-37, -29.5)                                      # 敬礼的位置：地上一圈暖光和一颗星
for i in range(40): a, b = i * pi / 20, (i + 1) * pi / 20; [quad(c, 1, [(SAL[0] + cos(q) * R_, SAL[1] + sin(q) * R_, .0625) for q, R_ in ((a, r0), (b, r0), (b, r1), (a, r1))]) for r0, r1, c in ((1.5, 1.62, 0xffc850), (1.8, 1.84, 0xb8862a))]
for i in range(10): a, b = i * pi / 5, (i + 1) * pi / 5; quad(0x9a7024, 1, [(*SAL, .0625), (*SAL, .0625), (SAL[0] + cos(a) * (1.2, .5)[i % 2], SAL[1] + sin(a) * (1.2, .5)[i % 2], .0625), (SAL[0] + cos(b) * (.5, 1.2)[i % 2], SAL[1] + sin(b) * (.5, 1.2)[i % 2], .0625)])
def ufloor(lv, z):
    global RM, ZO
    RM = 915; hole = (-160, -149, -18.6, -15.9)
    Fl = [(UL[0], UL[1], -36.1, hole[2]), (UL[0], hole[0], hole[2], ub), (hole[1], UL[1], hole[2], ub), (hole[0], hole[1], hole[3], ub), (UM[0], UM[1], -32.4, -16.1)] if lv else [(UL[0], UL[1], -36.1, ub), (UM[0], UM[1], -32.4, -16.1)]
    for q in Fl: rect(0xc8a880, 24, *q, z + .0375); lv and plat(q[0], q[2], q[1], q[3], z)
    for q in ([(UL[0], UL[1], -36.1, hole[2]), (UL[0], hole[0], hole[2], ub), (hole[1], UL[1], hole[2], ub), (hole[0], hole[1], hole[3], ub), (UM[0], UM[1], -32.4, -16.1)] if not lv else [(UL[0], UL[1], -36.1, ub), (UM[0], UM[1], -32.4, -16.1)]): rect(0xf4f0e8, 22, *q, z + 4.8); [rect(0xfff0d0, 1, x, x + 1.6, y, y + .16, z + 4.78) for x in range(int(q[0]) + 1, int(q[1]) - 1, 4) for y in range(int(q[2]) + 1, int(q[3]), 4)]
    for a, b in (((UL[0], ub), (UL[1], ub)), ((UL[0], -36), (UL[0], ub)), ((UL[1], ub), (UL[1], -16.1)), ((UM[0], -16.1), (UM[1], -16.1)), ((UM[1], -16.1), (UM[1], -32.4)), ((UL[1], -32.4), (UL[1], -36))): quad(0xf4efe6, 22, [(*a, z), (*b, z), (*b, z + 4.8), (*a, z + 4.8)]); SOLID.append((min(a[0], b[0]) - .12, min(a[1], b[1]) - .12, max(a[0], b[0]) + .12, max(a[1], b[1]) + .12, z + 4.8, z))
    lv and [rail(a, b, z, white=False) for a, b in (((hole[0], hole[3]), (hole[1], hole[3])), ((hole[1], hole[2]), (hole[0], hole[2])), ((hole[0], hole[2]), (hole[0], hole[3])))]
    ZO = z; SOLID.append((UL[0], -36.4, UL[1], -34.9 if lv else -36, 4.8)); lv and SOLID.append((UM[0], -32.6, UM[1], -31.2, 4.8))
    rows = ((0xd83a34, 0xe88a4a, 0xe0b040), (0x3a5a8a, 0x5a8ab0, 0x2a3a5a), (0x5a7a5a, 0x8aa07a, 0xc8b8a0), (0xf4f2ee, 0xb8b4b0, 0x2a2a30), (0xe88a9a, 0xc86a8a, 0x7a4a6a))
    for ri, (x0, y0, w, D, seedn) in enumerate(((UL[1], -34.6, 22.3, 21, 0), (UM[1], -30.6, 15.8, 14.4, 1))):
        e = E((UL[0], y0), (UL[1], y0)) if ri == 0 else E((UM[0], y0), (UM[1], y0)); r = Room(e, e.L, D, 4.6)
        ROOMS.append((e.a[0], y0 - (1.2 if ri == 0 else 2.6), e.a[0] + e.L, y0 + D, z + 4.7, '优衣库' + (' 2F' if lv else ''), *((UL[1], -25, 1, 0) if ri == 0 else ((*um.p(um.L / 2, 0, 0)[:2], 0, -1) if not lv else (UL[1], -25, -1, 0))), z, 0 if ri and not lv else 2)); RM = len(ROOMS)
        for i in range(4 if ri == 0 else 3):
            for j in range(2):
                x, y = 2.8 + i * 4.8, 3.4 + j * 4.6 + (1 if ri else 0)
                if ri == 1 and not lv and j == 0 and i == 1: continue
                if (i + j + lv) % 2: r.b(0xd8b888, x, y, .04, 2.6, 1.4, .72, True, 24); [r.b(pick(rows[(i + lv) % 5]), x - 1 + a * .5, y + b, .76, .4, .55, .1 + .05 * ((a * 3 + b * 10) % 4), False) for a in range(5) for b in (-.34, .34)]
                else: r.rack(x, y - .5, 2.8, rows[(i + j) % 5]); r.rack(x, y + .7, 2.8, rows[(i + j + 2) % 5])
        fold = lambda x, y, z_: (r.b(rows[int(x * .6 + z_ * 1.3) % 5][int(z_ * 2) % 3], x, y, z_, .34, .28, .2, False), .4)[1]
        if ri == 0: r.wallshelf(fold, (.3, .7, 1.1, 1.5, 1.9, 2.3), 0xf0ece4, 'left', 1, 14) if True else 0
        else: r.wallshelf(fold, (.3, .7, 1.1, 1.5, 1.9, 2.3), 0xf0ece4, 'back'); r.wallshelf(lambda x, y, z_: (r.c(rows[int(y) % 5][int(z_ * 2) % 3], x, y, z_, z_ + .3, .1, n=8), .27)[1], (.4, .85, 1.3, 1.75, 2.2), 0xf0ece4, 'right', 1.6)
        if ri == 0: [r.dummy(9.5 + i * 1.1, 12.2, UC[i], UC[(i + 3) % 8]) for i in range(4)]; r.b(0xf4f0e8, 11.2, 12.2, .04, 5.6, 1.4, .12, False); r.b(0xf4f0e8, 19, 13.4, .04, 5, .7, 1, True); r.t('收银', 19, 12.9, .62, .4, 0xc4141c)
        if ri == 0 and lv: [(r.c(0x9a9ea2, 4 + i * 2.6, 14.4, .04, .8, .42, n=18, solid=True), r.c(0x9a9ea2, 4 + i * 2.6, 14.4, 2.3, 2.55, .42, n=18), r.b(UC[i], 4 + i * 2.6, 14.4, 1.2, .5, .06, .7, False), [GL.append([r.e.p(4 + i * 2.6 + cos(a) * .4, -14.4 + sin(a) * .4, .8), r.e.p(4 + i * 2.6 + cos(a + .63) * .4, -14.4 + sin(a + .63) * .4, .8), r.e.p(4 + i * 2.6 + cos(a + .63) * .4, -14.4 + sin(a + .63) * .4, 2.3), r.e.p(4 + i * 2.6 + cos(a) * .4, -14.4 + sin(a) * .4, 2.3)]) for a in (j * .628 for j in range(10))]) for i in range(5)]
        KEEP.append((*('优衣库店员', ('楼上还有一层，从里面的楼梯上去。', '试衣间在后面，衣服随便拿。')[ri] if not lv else ('玻璃筒里那几件是展品，不卖。', '摇粒绒按颜色排，找起来快。')[ri]), *r.e.p(*((19, -14.4 + .0) if ri == 0 else (7.9, -12.6)), 0)[:2], pi if 0 else 0)); ZO = z
    ZO = 0; RM = 0
for lv in (0, 1): ufloor(lv, LV[lv])
RM = 915; stairs(-160, -149, -18.5, -16, 'x', 0, LV[1], 0xc8a880, k=24, under=0xe8e4dc); RM = 0
RM = 915; m = um.L / 2; [E((UM[0], -32.5), (UM[1], -32.46)).box(0x1e2126, 22, *q) for q in ((m - 1.5, m - 1.38, -.1, .3, 0, 3), (m + 1.38, m + 1.5, -.1, .3, 0, 3))]; SOLID.append((UM[0], -32.65, UM[0] + m - 1.4, -32.35, 4.8, 0)); SOLID.append((UM[0] + m + 1.4, -32.65, UM[1], -32.35, 4.8, 0)); RM = 0
vol(UL[0], -36.2, UL[1], ub, -1, 10.5); vol(UM[0] - .2, -33.2, UM[1], -16.1, -1, 10.5); ZONE.append((UL[0], -36.22, UL[1], ub, -.1, 16, (1.04, .97, .86))); ZONE.append((UM[0] - .01, -32.5, UM[1], -16.1, -.1, 13.6, (1.04, .97, .86)))

# ====================== 旗舰广场 ======================
flat(0x9c9a98, 5, -171, -16.5, -50.6, 9, .025); flat(0x9c9a98, 5, -64, -16.5, -52, -50, .025)
for i in range(5): flat(0xdedbd4, 22, -44 + i * .0, -18, -45.5 + i * 2.1, -44 + i * 2.1, .0375)
flat(0x8ab0b4, 25, -62, -18, -34.6, -33.2, .0375); [flat(0x6a8a90, 22, -62 + i * 2.9, -61.9 + i * 2.9, -34.6, -33.2, .05) for i in range(16)]
for x, y, s in ((-150, -41, 1.05), (-121.5, -30, 1.15), (-111, -43, 1), (-97, -31, 1.1), (-86, -41, 1), (-60, -14, 1.05), (-60, 1, 1.05), (-25, -47, 1.1)): tree(x, y, s)
for x, y, q, t in ((-140, -43, 1, '旗'), (-116, -36, 1, '舰'), (-92, -43.5, 1, '广'), (-64.6, -30.5, -1, '场'), (-58, -5, 1, '冬'), (-33, -48.6, 1, '夜')): lamppost(x, y, q, t); light(x, y, 12, (1, .84, .6), .4)
[light(x, -38, 15, (1, .82, .6), .32) for x in (-160, -146, -132, -118, -104, -90, -76)]; [light(x, y, 15, (1, .84, .64), .34) for x, y in ((-58, -22), (-30, -28), (-24, -42), (-57, -46))]
for q in ((-120, -108, -17.5, -16.5), (-131.6, -114, -47, -46), (-172, -171, -47, -12), (-172, -167, -14, -13), (-66, -63.9, 8.2, 9.2), (-64.4, -63.4, -52, -50), (-17, -15.9, -53, -50)): hedge(*q)
for x, y in ((-104, -36), (-82, -36), (-126, -37), (-30, -38.5), (-23, -31)): e = E((x - 1.2, y - .3), (x + 1.2, y - .3)); e.box(0x8a5c38, 24, 0, 2.4, -.6, 0, .4, .48); [e.box(0x3a3a3e, 22, q, q + .12, -.55, -.05, 0, .4) for q in (.2, 2.1)]; SOLID.append((x - 1.2, y - .3, x + 1.2, y + .3, .5))

# ====================== 圣诞树：真枝条、针叶、可开关的灯 ======================
TX, TY, TH_ = -53.5, -38, 12.6; RM = 916; GROUP[916] = (TX - 5, TY - 5, TX + 5, TY + 5, 0, 15, 400); rnd_ = random.Random(11); tr = lambda a, b: rnd_.uniform(a, b)
tube(0x4a382c, 22, (TX, TY, 0), (TX, TY, TH_ - .8), .3, .05, 10); GRN = ((0x16382a, 0x1b4630, 0x24583a), (0x1a4030, 0x215238, 0x2d6644))
prof = lambda t: 4.15 * (1 - t) ** .82 * (1 - .10 * sin(t * 40)) + .12   # t：0 底 1 顶
def card(p, d, n, l, w, sh):                              # 一片针叶：p 起点，d 方向，n 大致法线
    s = (d[1] * n[2] - d[2] * n[1], d[2] * n[0] - d[0] * n[2], d[0] * n[1] - d[1] * n[0]); m = math.sqrt(sum(q * q for q in s)) or 1; s = [q / m * w / 2 for q in s]; e = [p[i] + d[i] * l for i in range(3)]; quad(rnd_.choice(GRN)[sh], 29, [tuple(p[i] - s[i] for i in range(3)), tuple(e[i] - s[i] for i in range(3)), tuple(e[i] + s[i] for i in range(3)), tuple(p[i] + s[i] for i in range(3))], [(0, 0), (1, 0), (1, 1), (0, 1)])
z = 1.15; w = 0; tips_ = []
while z < TH_ - .35:
    t = (z - 1.15) / (TH_ - 1.15); Rr = prof(t); nb = max(5, round(6 + 13 * (1 - t))); w += 1
    for i in range(nb):
        a = (i + w * .5 + tr(-.18, .18)) / nb * 2 * pi; L = Rr * tr(.86, 1.08); ca, sa = cos(a), sin(a); dz0 = tr(-.05, .06); pts = []
        for j in range(5): q = j / 4; pts.append((TX + ca * L * q, TY + sa * L * q, z + dz0 * q * L - .30 * L * q * (1 - q) * 1.2 - .14 * L * q))
        [tube(0x4a382c, 22, pts[j], pts[j + 1], .04 * (1 - j / 5) + .008, .04 * (1 - (j + 1) / 5) + .008, 3) for j in range(3)] if L > 1.2 else None
        steps = max(2, round(L / .34))
        for j in range(steps):
            q = (j + 1) / steps
            if q < .3 and L > 1.4: continue
            v = q * 4; k = min(3, int(v)); f = v - k; p = [pts[k][m] + (pts[k + 1][m] - pts[k][m]) * f for m in range(3)]; sh = 0 if q < .55 else 1 if q < .85 else 2
            for sd in (-1, 1): b = a + sd * tr(.55, .95); card(p, (cos(b) * .96, sin(b) * .96, tr(-.22, .1)), (ca * .25, sa * .25, 1), tr(.5, .78) * (1.05 - .25 * t), tr(.30, .40), sh)
        card(pts[3], (ca * .97, sa * .97, tr(-.1, .16)), (0, 0, 1), L * .25 + .34, .42, 2); card(pts[4], (ca * .9, sa * .9, .3), (-sa, ca, .3), .42, .36, 2); tips_.append((pts[4], a, t))
    z += .30 + .10 * (1 - t)
for i in range(8): a = i * .785; card((TX, TY, TH_ - .75), (cos(a) * .35, sin(a) * .35, .87), (ca, sa, .2), .75, .34, 2)
cyl(0x0c2018, 22, TX, TY, 1.2, TH_ - 1.2, 2.3, .1, 16, False); cyl(0x0c2018, 22, TX, TY, 1.15, 1.2, .3, 2.3, 16, False)
ORN = (0xb01a20, 0xd8a038, 0xe8dcc8, 0xb01a20, 0x8a1a24, 0xc88830)
for i, (p, a, t) in enumerate(tips_):                    # 彩球挂在枝头下
    if i % 2 == 0: q = .17 - .05 * t + (i % 6 == 0) * .05; x, y = TX + (p[0] - TX) * .93, TY + (p[1] - TY) * .93; ball(ORN[i % 6], 12, x, y, p[2] - .12 - q, q, n=9, m=6); cyl(0xc8a050, 22, x, y, p[2] - .13, p[2] - .07, .03, n=5)
n = 300; pr = None                                        # 螺旋缎带
for i in range(n): t = i / n * .93; a = t * 6.5 * 2 * pi; q = prof(t) * .97 + .05; zz = 1.3 + t * (TH_ - 1.5) + .07 * sin(i * 1.1); c = (TX + cos(a) * q, TY + sin(a) * q, zz); (pr and quad(0xa81820 if i % 2 else 0xb82028, 22, [(*pr[:2], pr[2] - .1), (*c[:2], c[2] - .1), (*c[:2], c[2] + .1), (*pr[:2], pr[2] + .1)])); pr = c
for i in range(1500): t = (i / 1500) ** 1.25; a = i * 2.39996; q = prof(t) * tr(.86, 1.03); BULB.append((TX + cos(a) * q, TY + sin(a) * q, 1.25 + t * (TH_ - 1.5) - .12 * q * .4, .042 + .02 * (i % 7 == 0), 3 if i % 9 == 0 else 2))
for k in range(5):                                       # 立体星
    for sg in (-1, 1):
        a0, a1, a2 = (pi / 2 + k * 2 * pi / 5 + d for d in (-pi / 5, 0, pi / 5)); S_ = lambda a, q: (TX + cos(a) * q, TY, TH_ + .55 + sin(a) * q); [quad(0xffc850, 31, [S_(u, q0), S_(v, q1), (TX, TY + sg * .2, TH_ + .55), (TX, TY + sg * .2, TH_ + .55)]) for u, q0, v, q1 in ((a0, .32, a1, .85), (a1, .85, a2, .32))]
cyl(0x8a8078, 10, TX, TY, 0, .42, 3.5, n=32); cyl(0x6a4a34, 24, TX, TY, .42, .95, 1.05, .95, 14); [ball(0xf0f2f6, 22, TX + cos(a) * tr(1.4, 3), TY + sin(a) * tr(1.4, 3), .4, tr(.4, .8), tr(.4, .8), .12, 8, 4) for a in (i * .5 for i in range(13))]
for i in range(16):                                      # 礼物盒和蝴蝶结
    a = i / 16 * 2 * pi + .1; q = 2.55 + (i % 3) * .28; s = tr(.45, .85); hh = s * tr(.6, 1.1); x, y = TX + cos(a) * q, TY + sin(a) * q; c = (0x9a1a22, 0x1f4a3a, 0xe4d8c0, 0xb8862a, 0x2a3f5a)[i % 5]; rb = 0xd8a840 if i % 5 != 3 else 0xe8e0d0; e = E((x - s / 2, y - s / 2), (x + s / 2, y - s / 2)); e.box(c, 22, 0, s, -s, 0, .42, .42 + hh); e.box(rb, 22, s * .43, s * .57, -s - .006, .006, .42, .426 + hh); e.box(rb, 22, -.006, s + .006, -s * .57, -s * .43, .42, .426 + hh); [ball(rb, 22, x + d * .1, y, .5 + hh, .11, .05, .07, 7, 4) for d in (-1, 1)]
CIRC.append((TX, TY, 3.6, 0)); SW = (TX + 3.1, TY - 3.6)                                                      # 拉杆开关
cyl(0x3a2a22, 22, *SW, 0, .95, .22, .17, 10); cyl(0xc8a050, 22, *SW, .95, 1.02, .24, n=12); CIRC.append((*SW, .28, 0)); e = E((SW[0] - .55, SW[1] + .35), (SW[0] + .55, SW[1] + .35)); e.box(0x5a3a28, 24, 0, 1.1, -.06, 0, 1.35, 1.8); [e.box(0x5a3a28, 24, q, q + .07, -.06, 0, 0, 1.4) for q in (.1, .93)]; sign('拉一下', e, .55, .01, 1.575, .26, 0xffe0a0)
RM = 0
KEEP.append((KEEP_EXTRA[0], KEEP_EXTRA[1], KEEP_EXTRA[2], KEEP_EXTRA[3], 0)); KEEP.append(('点灯人', '这棵树的灯归你管。拉一下亮，再拉一下灭。', SW[0] + 3.3, SW[1] + .3, pi / 2 * .2))
