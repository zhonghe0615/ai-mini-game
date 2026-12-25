# 试玩页自动测试。用法：python play_street.py [rooms|move|perf ...] 不带参数就全跑
#   rooms 每层每店：走进去、和店员说话、走出来；move 扶梯/楼梯/过桥/电梯/圣诞树/乱跑/行人；perf 帧率和真实按键
import pathlib, sys
from playwright.sync_api import sync_playwright
G = pathlib.Path(__file__).resolve().parent.parent / 'game'; OUT = G.parent / 'renders/street'; W = sys.argv[1:] or ['rooms', 'move', 'perf']
LIB = """const g=game,h=g.hero;g.inp.st=1;const put=(x,y,z)=>{h.x=x;h.y=y;h.z=z;h.vy=0;h.gr=1;h.sp=0};
const go=(tx,tz,n=90,d=.25)=>{for(let i=0;i<n;i++){const dx=tx-h.x,dz=tz-h.z;if(Math.hypot(dx,dz)<d)return true;g.setCam(Math.atan2(dx,dz),.1);g.inp.y=1;g.step(.033)}return Math.hypot(tx-h.x,tz-h.z)<d+.2};
const free=(x,z,y)=>{const q={x,z,y};g.push(q,.35);return Math.hypot(q.x-x,q.z-z)<.02&&Math.abs(g.groundAt(x,z,y+.25)-y)<.05};
const path=(q,tx,tz,y,R=2.4,m=4.4)=>{const s=.2,key=(i,j)=>i*4000+j,X=i=>q[0]-m+i*s,Z=j=>q[1]-m+j*s,I=Math.round((h.x-X(0))/s),J=Math.round((h.z-Z(0))/s),from=new Map([[key(I,J),null]]),Q=[[I,J]];for(let k=0;k<Q.length;k++){const[i,j]=Q[k];if(Math.hypot(X(i)-tx,Z(j)-tz)<R){const r=[];let c=[i,j];while(c){r.unshift([X(c[0]),Z(c[1])]);c=from.get(key(...c))}return r}for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const n=[i+a,j+b];if(from.has(key(...n))||X(n[0])<q[0]-m||X(n[0])>q[2]+m||Z(n[1])<q[1]-m||Z(n[1])>q[3]+m||!free(X(n[0]),Z(n[1]),y))continue;from.set(key(...n),[i,j]);Q.push(n)}}return null};
const walk=r=>{for(const c of r)go(c[0],c[1],20,.12);g.inp.y=0;g.step(.033)};const ghost=()=>g.npcs.forEach(n=>{n.x=n.z=9e3;n.tx=n.tz=9e3;n.wait=1e9});
"""
ROOMS = """([a,b])=>{%s const o={fail:[],enter:0,talk:0,leave:0,n:0};ghost();g.rooms.forEach((q,i)=>{if(i<a||i>=b||q[11]===2)return;o.n++;const[dx,dz,nx,nz,y]=q.slice(6);put(dx+nx*2.2,y,dz+nz*2.2);
 const w=g.who['k'+i]&&Math.abs(g.who['k'+i].y-y)<1?g.who['k'+i]:null;go(dx-nx*1.1,dz-nz*1.1,60);const inn=g.roomAt(h.x,h.z,.5,h.y+.1)===i;if(!inn){o.fail.push(q[5]+' 进不去 '+[h.x-dx,h.y-y,h.z-dz].map(v=>v.toFixed(1)));return}o.enter++;
 const k=Object.values(g.who).filter(w=>w.x>q[0]&&w.x<q[2]&&w.z>q[1]&&w.z<q[3]&&Math.abs(w.y-y)<1)[0],r=k&&path(q,k.x,k.z,y);if(r){walk(r);g.action();if(g.dlg){o.talk++;g.action()}else o.fail.push(q[5]+' 没说上话')}else o.fail.push(q[5]+' 走不到店员 '+!!k);
 const bk=path(q,dx+nx*2,dz+nz*2,y,.3);if(bk)walk(bk);if((h.x-dx)*nx+(h.z-dz)*nz>.3)o.leave++;else o.fail.push(q[5]+' 出不来')});return JSON.stringify(o)}""" % LIB
MOVE = """()=>{%s const o={};ghost();const at=()=>[h.x,h.y,h.z].map(v=>+v.toFixed(1));
 // 圣诞树：走到开关旁，点亮、等它亮完、再关掉
 put(-50.4,0,43.4);g.inp.y=0;for(let i=0;i<5;i++)g.step(.033);const L=[];L.push(g.near()&&g.near().s,g.tree[0]);g.action();for(let i=0;i<120;i++)g.step(.033);L.push(g.near()&&g.near().s,g.tree[0]);g.action();for(let i=0;i<120;i++)g.step(.033);L.push(g.near()&&g.near().s,g.tree[0]);o.tree=L;
 // 从起点一路走到优衣库里面
 put(-41.5,0,47.5);go(-60,44,200);go(-134,44,900);go(-136.6,30,150);{const i=g.roomAt(h.x,h.z,0,.1);o.walkUniqlo=i>=0?g.rooms[i][5]:at()}
 // 华为旁边敬礼：从起点走进亮圈，出现提示，敬礼约 5 秒后恢复
 put(-41.5,0,47.5);go(-37,30.5,260);g.inp.y=0;g.step(.033);{const n=g.near(),t=[n&&n.s];g.action();let k=0;while(g.sal>0&&k<400){g.step(.033);k++}t.push(+(k*.033).toFixed(1));go(-37,36,120);t.push(h.z>35);o.salute=t}
 // 从高街大门走进商场
 put(100,0,-16);go(100,-10,60);go(100,4,200);go(100,10,120);o.mallDoor=[g.volAt(h.x,h.z,h.y+.5)===0,...at()];
 // 六层：每层坐扶梯上去，再从六层坐下来
 const X=[41,53],F=g.FZ;o.up=[];for(let k=0;k<5;k++){const N=k%%2===0,x=X[k%%2]-.85,z0=N?11.6:31.4,z1=N?31.6:11.4;put(x,F[k],z0);go(x,z1,260,.4);o.up.push(Math.abs(h.y-F[k+1])<.05)}o.down=[];for(let k=4;k>=0;k--){const N=k%%2===0,x=X[k%%2]+.85,z0=N?31.4:11.6,z1=N?11.4:31.6;put(x,F[k+1],z0);go(x,z1,260,.4);o.down.push(Math.abs(h.y-F[k])<.05)}
 // 电梯转一圈
 put(68,0,19);g.inp.y=0;g.step(.033);o.lift=[];for(let i=0;i<6;i++){const n=g.near();if(!n||!n.lift){o.lift.push('没有电梯');break}g.action();g.step(.033);o.lift.push(+h.y.toFixed(1))}
 // 两座桥：从商场二层走到北边楼里；餐饮楼内楼梯 1→2→3；华为、优衣库上二楼
 put(52,F[1],10.5);go(52,-10,300);go(52,-36,300);go(49.4,-38,60);go(49.4,-45,90);go(20,-45,300);o.bridgeW=[g.volAt(h.x,h.z,h.y+.5)===5,...at()];
 put(110.4,F[1],10.5);go(110.4,-10,300);go(110.4,-36,300);o.bridgeE=[g.roomAt(h.x,h.z,0,h.y+.1)>=0&&g.rooms[g.roomAt(h.x,h.z,0,h.y+.1)][5],...at()];
 put(52.6,0,-29);go(52.6,-37,120);go(51.05,-39.3,60);go(51.05,-55.3,260);const y2=h.y;go(52.8,-55.3,60);go(52.8,-38.8,260);o.stairs=[+y2.toFixed(1),+h.y.toFixed(1)];
 put(-36.7,0,19);go(-36.7,14,60);const hin=g.roomAt(h.x,h.z,0,.1)>=0;go(-41.9,12.5,120);go(-41.9,-4.9+0,1,.2);put(-41.6,0,4.5);go(-29.4,4.5,260);o.huawei=[hin,+h.y.toFixed(1)];
 put(-136.6,0,36);go(-136.6,30,90);const uin=g.roomAt(h.x,h.z,0,.1)>=0;put(-161.5,0,17.2);go(-148,17.2,300);o.uniqlo=[uin,+h.y.toFixed(1)];
 // 乱跑：主角、镜头不能进墙，也不能掉出楼板
 let s=5;const r=()=>(s=s*16807%%2147483647)/2147483647;let hin2=0,cin=0,esc=0,N=0,fall=0;const S=[[-40,0,45],[-140,0,41],[-20,0,22],[60,0,22],[150,0,30],...F.map((y,i)=>[30+i*13,y,10.5]),...F.map((y,i)=>[100-i*11,y,32]),[20,5.4,-45],[20,10.2,-45],[100,5.4,-45],[-36,5.4,14],[-150,5.4,30],[52,5.4,-20]];
 for(let k=0;k<S.length*24;k++){const p=S[k%%S.length];put(...p);for(let j=0;j<4;j++){g.setCam(r()*6.28,r()*.6-.2);g.inp.y=1;g.inp.run=j%%2;if(j===2)g.jump();for(let i=0;i<12;i++){g.step(.033);N++;if(g.inWall(h.x,h.z,h.y+.1))hin2++;if(g.inWall(g.cam[0],g.cam[2],g.cam[1]))cin++;if(h.x<-170.1||h.x>177.1||h.z<-84.1||h.z>52)esc++}}if(p[1]>1&&h.y<p[1]-6)fall++}
 o.heroInWall=hin2+'/'+N;o.camInWall=cin+'/'+N;o.outside=esc;o.fell=fall;return JSON.stringify(o)}""" % LIB
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=metal", "--ignore-gpu-blocklist"])
    def page(**k): pg = b.new_page(viewport={"width": 1100, "height": 700}, **k); pg.on("pageerror", lambda e: print("ERR", str(e)[:400])); pg.add_init_script("window.gameDebug=1;localStorage.setItem('gjxy','keep')"); return pg
    if 'rooms' in W or 'move' in W:
        pg = page(); pg.goto((G / 'street.html').as_uri(), wait_until="domcontentloaded"); pg.keyboard.press('Enter')
        if 'rooms' in W: a = [int(x) for x in W if x.isdigit()] or [0, 999]; print(pg.evaluate(ROOMS, a[:2]))
        if 'move' in W: print(pg.evaluate(MOVE)); print('原存档', pg.evaluate("localStorage.getItem('gjxy')"))
        pg.close()
    if 'move' in W:
        pg = page(); pg.goto((G / 'street.html').as_uri(), wait_until="domcontentloaded")   # 点灯音乐：离线渲染，看长度、响度和主旋律
        print('音乐', pg.evaluate('''async()=>{const c=new OfflineAudioContext(1,44100*13,44100);const len=game.jingle(c,c.destination,0),d=(await c.startRendering()).getChannelData(0);let pk=0,end=0;d.forEach((v,i)=>{pk=Math.max(pk,Math.abs(v));if(Math.abs(v)>.003)end=i});
          const pw=(f,t)=>{let a=0,b=0;const s=Math.round(t*44100),n=5500;for(let i=0;i<n;i++){const w=2*Math.PI*f*i/44100;a+=d[s+i]*Math.cos(w);b+=d[s+i]*Math.sin(w)}return a*a+b*b},B=60/192;const on=[0,1,2,4,5,6,8,9,10,11.5,12,16,17,18,20,21,22,24,25,26,27,28],heard=on.map(b=>{let m=0,k=0;for(let q=71;q<=80;q++){const v=pw(440*2**((q-69)/12),b*B+.01);if(v>m){m=v;k=q}}return k});return JSON.stringify({秒:len,响到:+(end/44100).toFixed(1),峰值:+pk.toFixed(2),旋律:heard.join(' ')})}'''))
        print('号角', pg.evaluate('''async()=>{const c=new OfflineAudioContext(1,44100*8,44100),n=game.fanfare(c,c.destination,0),d=(await c.startRendering()).getChannelData(0);let pk=0,e=0;d.forEach((v,i)=>{pk=Math.max(pk,Math.abs(v));if(Math.abs(v)>.003)e=i});return n.toFixed(1)+' 秒，响到 '+(e/44100).toFixed(1)+'，峰值 '+pk.toFixed(2)}''')); pg.close()
        pg = page(); pg.goto((G / 'street.html').as_uri(), wait_until="domcontentloaded"); pg.keyboard.press('Enter')
        print(pg.evaluate("""()=>{const g=game;const p0=g.npcs.map(n=>[n.x,n.z]);for(let i=0;i<900;i++)g.step(.033);return '行人 '+g.npcs.filter((n,i)=>Math.hypot(n.x-p0[i][0],n.z-p0[i][1])>1).length+'/'+g.npcs.length+' 在走，进墙 '+g.npcs.filter(n=>g.inWall(n.x,n.z,n.y+.1)).length}""")); pg.close()
    if 'perf' in W:
        for n, f, q in (('现有游戏', 'index.html', (-19, 0, 33, 3.1416)), ('广场', 'street.html', (-41, 0, 47, 3.72)), ('高街', 'street.html', (45, 0, -22, 1.57)), ('商场1F', 'street.html', (76, 0, 16, .9)), ('餐饮2F', 'street.html', (40, 5.4, -45, -1.57)), ('优衣库', 'street.html', (-137, 0, 29, 3.3))):
            pg = page(device_scale_factor=2); pg.goto((G / f).as_uri(), wait_until="domcontentloaded"); pg.wait_for_timeout(300)
            print(n, pg.evaluate("""([x,y,z,a])=>{const g=game;g.start();while(g.dlg)g.nextD();Object.assign(g.hero,{x,y,z,gr:1});g.setCam(a,.05);for(let i=0;i<20;i++)g.step(.033);const gl=document.getElementById('c').getContext('webgl2'),px=new Uint8Array(4),t=[];for(let i=0;i<130;i++){const s=performance.now();g.step(.016);g.render();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);t.push(performance.now()-s)}t.sort((x,y)=>x-y);return '每帧 '+t[65].toFixed(1)+' ms，95% 在 '+t[123].toFixed(1)+' ms 内，建筑三角面 '+(g.drawn||'-')}""", list(q))); pg.close()
        for n, v, t in (('电脑', (1100, 700), False), ('手机', (390, 844), True)):   # 真实循环 + 真实按键：走到树下按 E 点灯
            c = b.new_context(viewport={"width": v[0], "height": v[1]}, has_touch=t, is_mobile=t, device_scale_factor=2); pg = c.new_page(); pg.on("pageerror", lambda e: print("ERR", str(e)[:400])); pg.goto((G / 'street.html').as_uri(), wait_until="domcontentloaded"); pg.wait_for_timeout(500)
            pg.tap('#go') if t else pg.click('#go'); x = pg.evaluate("[game.hero.x,game.hero.z]"); pg.keyboard.down('w'); pg.wait_for_timeout(1500); pg.keyboard.up('w'); y = pg.evaluate("[game.hero.x,game.hero.z]"); pg.evaluate("Object.assign(game.hero,{x:-49.2,z:44.2,h:3.75});game.setCam(3.75,-.16)"); pg.wait_for_timeout(500); lab = pg.evaluate("document.getElementById('bE').textContent"); pg.tap('#bE') if t else pg.keyboard.press('e'); pg.wait_for_timeout(3600)
            print(n, '按 W 1.5 秒走了 %.1f 米' % (((y[0] - x[0]) ** 2 + (y[1] - x[1]) ** 2) ** .5), '按钮', lab, '树', pg.evaluate("game.tree"), '清晰度', pg.evaluate("[game.scale,game.useR]")); pg.screenshot(path=str(OUT / f'试玩_{n}.jpg'), type='jpeg', quality=88); c.close()
    b.close()
