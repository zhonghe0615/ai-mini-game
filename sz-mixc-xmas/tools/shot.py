import pathlib
import sys
from playwright.sync_api import sync_playwright
shots=[("menu",None,390,780),
("start","g.start();for(let i=0;i<30;i++)g.step(.033)",390,780),
("high","g.hero.x=-20;g.hero.z=38;g.setCam(Math.PI,.12)",1100,620),
("tree","g.hero.x=-17;g.hero.z=3;g.setCam(Math.PI+.1,-.08)",1100,620),
("lane","g.hero.x=-62;g.hero.z=40;g.setCam(Math.PI,.1)",1100,620),
("water","g.hero.x=28;g.hero.z=40;g.setCam(2.0,.15)",1100,620),
("art","g.hero.x=-52;g.hero.z=-38;g.setCam(-2.5,.12)",1100,620),
("lit","g.tree1?0:0;g.hero.x=-16;g.hero.z=6;g.hero.car=null;g.done.zhou=0;g.chat('zhou');while(g.dlg)g.nextD();for(const c of g.cores){g.hero.x=c.x;g.hero.z=c.z;g.step(.03)};g.hero.x=-19;g.hero.z=4;g.chat('zhou');while(g.dlg)g.nextD();for(let i=0;i<150;i++)g.step(.033);g.setCam(Math.PI+.05,-.12);",1100,620),
("scoot","const c=g.cars[6];g.hero.car=c;c.x=-62;c.z=30;c.h=Math.PI;g.setCam(Math.PI+.7,.12)",1100,620),
("talk","g.hero.car=null;g.hero.x=-60;g.hero.z=60.4;g.setCam(Math.PI+.3,.1);g.chat('li')",390,780),
("car","while(g.dlg)g.nextD();const c=g.cars[0];g.hero.car=c;c.v=0;c.x=-60;c.z=95;c.h=1.57;g.setCam(1.1,.2)",1100,620)]
def cu(n,x,z,yaw,js='',st=1):return (n,f"game.inp.st=1;{js};g.hero.car=null;g.hero.x={x};g.hero.z={z};g.setCam({yaw},.02);",760,760)
line="const W=[['li',-20.6],['chi',-19.6],['zhou',-18.6],['man',-17.7]];for(const [k,x] of W){g.who[k].x=x;g.who[k].z=33;g.who[k].h=0}g.puppy.x=-18.15;g.puppy.z=33.7;g.puppy.h=.3;for(const n of g.npcs){n.x=60;n.z=30;n.wait=99}g.inp.st=1;g.hero.car=null;g.hero.h=0;"
shots+=[("c1",line+"g.hero.x=-19.1;g.hero.z=33;g.setCam(Math.PI,.04);window.zoom=2.6",1240,700),
("c2","g.hero.x=-30+10.4;g.hero.z=34.2;g.hero.h=.25;g.setCam(Math.PI+.1,-.02);window.zoom=.95",620,620),
("c3","g.hero.x=-18.15;g.hero.z=34.0;g.hero.h=Math.PI;g.setCam(Math.PI+.02,.3);window.zoom=1.5",620,620),
("c4","g.npcs.slice(0,8).forEach((n,i)=>{n.x=-23+i*.95;n.z=24;n.h=0});g.hero.x=-19.7;g.hero.z=25.5;g.setCam(Math.PI,.04);window.zoom=2.4",1240,620)]
shots+=[("d1","g.puppy.x=-20;g.puppy.z=30;g.puppy.h=.5;g.hero.x=-20;g.hero.z=30.9;g.hero.h=0;g.setCam(Math.PI,.55);window.zoom=1.6;g.puppy.st=0;g.puppy.x=-20.5;g.puppy.z=29.6;g.hero.x=-19.8;g.hero.z=29.4;g.setCam(Math.PI,.5);window.zoom=1.7",620,620),
("d2","window.zoom=3;g.npcs.forEach(n=>{n.x=60});const c=g.cars[6];g.hero.car=c;c.x=-62;c.z=30;c.h=Math.PI;c.v=0;g.setCam(Math.PI+2.2,.1)",620,620)]
only=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":390,"height":780})
    pg.on("console",lambda m:print("C",m.text[:300])); pg.on("pageerror",lambda e:print("ERR",str(e)[:600]))
    pg.add_init_script("window.gameDebug=1")
    pg.goto(pathlib.Path(__file__).resolve().parent.parent.joinpath("game/index.html").as_uri(),wait_until="domcontentloaded"); pg.wait_for_timeout(500)
    print(pg.evaluate("window.game&&game.sN"))
    for n,js,w,h in shots:
        if only and n not in only and n!="start": continue
        pg.set_viewport_size({"width":w,"height":h})
        pg.evaluate("(js)=>{const g=game;if(js)eval(js);for(let i=0;i<25;i++)g.step(.033);g.render();g.hud()}",js)
        pg.screenshot(path=f"{n}.png",timeout=90000)
    b.close()
