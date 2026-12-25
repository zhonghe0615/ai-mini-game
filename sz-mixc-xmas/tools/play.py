import pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    c=b.new_context(viewport={"width":844,"height":390},has_touch=True,is_mobile=True);pg=c.new_page()
    pg.on("pageerror",lambda e:print("ERR",str(e)[:600])); pg.add_init_script("window.gameDebug=1")
    pg.goto(pathlib.Path(__file__).resolve().parent.parent.joinpath("game/index.html").as_uri(),wait_until="domcontentloaded")
    pg.tap("#go")
    print(pg.evaluate("""()=>{const g=game,o={};const T=()=>{while(g.dlg)g.nextD()};const at=(x,z)=>{g.hero.x=x;g.hero.z=z;g.step(.03)};
    // 可达性：目标点不应在障碍里
    const free=(x,z)=>{const q={x,z};g.push(q,.35);return Math.hypot(q.x-x,q.z-z)<.01};
    o.blocked=[...g.cores.map((c,i)=>['core'+i,c.x,c.z]),...g.drops.map((c,i)=>['drop'+i,c[0],c[1]]),...g.cps.map((c,i)=>['cp'+i,c[0],c[1]]),...Object.entries(g.who).map(([k,c])=>[k,c.x,c.z]),['dog',g.puppy.x,g.puppy.z],['start',g.hero.x,g.hero.z],...g.cars.map((c,i)=>['car'+i,c.x,c.z])].filter(e=>!free(e[1],e[2]));
    // 走路
    const z0=g.hero.z;g.inp.st=1;g.inp.y=1;for(let i=0;i<60;i++)g.step(.033);g.inp.y=0;o.walk=z0-g.hero.z;
    g.chat('li');T();for(const d of g.drops)at(d[0],d[1]);o.li=g.done.li;
    g.chat('man');T();at(g.puppy.x+1,g.puppy.z+1);o.dog=g.puppy.st;at(31,27);g.chat('man');T();o.man=g.done.man;
    // 点灯：捡齐八枚灯芯再回去找老周
    g.chat('zhou');T();for(const c of g.cores)at(c.x,c.z);o.cores=g.cores.filter(c=>c.got).length;at(g.who.zhou.x+1,g.who.zhou.z+1);g.chat('zhou');T();o.zhou=g.done.zhou;
    // 真实开车跑一圈
    g.chat('chi');T();const c=g.cars[0];g.hero.x=c.x;g.hero.z=c.z+2;g.action();let n=0,mx=0;
    while(g.mi&&n<2700){const t=g.cps[Math.max(0,g.mi.s)];
      // 沿环路前视点
      let bx=t[0],bz=t[1];const cx=c.x,cz=c.z;const E=105,S=95.5,N=-90.5,H=108;
      if(cz>80&&Math.abs(cx)<96){const d=Math.sign(t[0]-cx);if(Math.abs(t[1]-S)>8){bx=cx+0;}}
      let a=Math.atan2(bx-cx,bz-cz)-c.h;a=Math.atan2(Math.sin(a),Math.cos(a));g.inp.x=Math.max(-1,Math.min(1,-a*2));g.inp.y=Math.abs(a)>.6?.35:.8;g.step(.033);n++;mx=Math.max(mx,Math.abs(c.v))}
    o.chi=[g.done.chi,g.mi&&g.mi.s,n*.033,mx];g.inp.x=g.inp.y=0;
    // 保安
    if(g.mi){g.mi.t=-1;g.step(.03)}c.x=0;c.z=-19;c.v=0;c.h=0;for(let i=0;i<500&&!g.dlg;i++)g.step(.033);o.guard=g.dlg&&g.dlg.n;T();
    // 行人是否卡墙
    let mv=0;const p0=g.npcs.map(n=>[n.x,n.z]);for(let i=0;i<900;i++)g.step(.033);g.npcs.forEach((n,i)=>{if(Math.hypot(n.x-p0[i][0],n.z-p0[i][1])>1)mv++});o.npcMoving=mv+'/'+g.npcs.length;
    const t0=performance.now();for(let i=0;i<200;i++)g.step(.016);o.stepMs=(performance.now()-t0)/200;return JSON.stringify(o)}"""))
    pg.evaluate("()=>{game.hero.x=-20;game.hero.z=30;game.hero.car=null;game.setCam(Math.PI,.1);game.step(.03);game.render();game.hud()}")
    pg.screenshot(path="land.png");b.close()
