# 从 game/index.html 生成高街试玩页 game/street.html（只读原文件，不改它）
# 用法：python make_street_page.py    需要先跑 highstreet.py 导出 game/street.js
import os, re
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game'); s = open(os.path.join(G, 'index.html'), encoding='utf8').read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def cut(a, b, new):                                     # 替换从 a 到 b（不含 b）的一段
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
# ---------- 页面文字 ----------
r('<title>高街雪夜</title>', '<title>高街试玩</title>'); cut('<meta name="claude:search"', '<meta name="viewport"', '')
PUB = '--public' in __import__('sys').argv; JS = 'street_public.js' if PUB else 'street.js'   # 公开版：品牌只写文字
r('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=ZCOOL+QingKe+HuangYou&display=swap">', '<link rel="stylesheet" id="fl" media="print" onload="this.media=\'all\';this.ok=1" href="https://fonts.googleapis.com/css2?family=ZCOOL+QingKe+HuangYou&display=swap">')   # 字体连不上也不耽误打开
r("""document.fonts.load('80px "ZCOOL QingKe HuangYou"',signs.map(s=>s.t).join(''))""", """new Promise(q=>{const l=$('fl');l.ok?q():l.addEventListener('load',q)}).then(()=>document.fonts.load('80px "ZCOOL QingKe HuangYou"',signs.map(s=>s.t).join('')))""")
r('<script src="chars.js"></script>', '<script src="chars.js"></script><script src="' + JS + '"></script>')
r('<h1>高街雪夜</h1>', '<h1>高街</h1>'); cut('<p id="mp">', '<button id="go">', '<p id="mp">先去把广场上的圣诞树点亮。华为、优衣库、六层商场和北边的餐饮楼都能走进去，过街桥也能走。</p>\n'); r('>走进街区<', '>走进高街<')
cut('<small>灵感来自深圳', '</div>\n<script>', '<small>建筑轮廓和高度来自地图数据 © OpenStreetMap 贡献者（ODbL）。外墙和街面参考公开照片重新设计，灵感来自深圳万象天地，非官方、非实测 1:1；除华为、优衣库按实景位置和外形示意外，其余店铺、店名和装置均为虚构，与任何品牌无合作关系。</small>')
r("按钮对话或上下车。':'WASD 移动，鼠标拖动转视角，Shift 跑步，空格跳跃或刹车，E 对话或上下车，H 按喇叭。'", "按钮聊天、坐电梯、开关圣诞树。':'WASD 移动，鼠标拖动转视角，Shift 跑步，空格跳跃，E 聊天、坐电梯、开关圣诞树。'")
# ---------- 着色器 ----------
r('if(K<11&&K!=5&&K!=6&&dot(n,v)<0.)n=-n;', 'if((K<11||K>=20)&&K!=4&&K!=5&&K!=6&&dot(n,v)<0.)n=-n;'); r('W.y<.05||K==5', 'W.y<.07||K==5')
s = s.replace('/300.+.5', '/400.+vec2(.45,.5)')         # 光照图改为覆盖 x −180..220
r('else if(K==4){vec4 t', 'else if(K==4){if(dot(n,v)<0.)discard;vec4 t'); r('f=exp(-max(W.y-1.5,0.)/7.5)', 'f=exp(-max(W.y-1.5,0.)/11.)'); r('return vec3(.21,.18,.29)*(.72+.38*n.y)+', 'vec3 td=vec3(TREE)-W;float tq=dot(td,td);vec3 tw=tree*vec3(1.,.60,.27)*min(17./(9.+tq),.62)*(.65+.35*max(dot(n,td/sqrt(tq)),0.));vec3 zl=ZC*(.83+.13*n.y+.13*dot(n,vec3(.45,0.,.7)));return ZC.x>0.?zl:tw+vec3(.21,.18,.29)*(.72+.38*n.y)+')
r('void main(){\n if(mir>.5', 'void main(){ZC=zone(W);\n if(mir>.5')
r('vec3 light(vec3 n){', 'ZONES\nvec3 light(vec3 n){'); r('const FS=`', 'const FS=ZFIX(`'); r('b*=1.-fg;O=vec4(col,b);}`;', 'b*=1.-fg;O=vec4(col,b);}`);')
r('const VS=`#version', '''const ZFIX=s=>{const D=window.STREET,f=v=>v.toFixed(2);return s.replace('ZONES','vec3 ZC;float inb(vec3 p,vec3 a,vec3 b){vec3 q=step(a,p)*step(p,b);return q.x*q.y*q.z;}vec3 zone(vec3 p){vec3 z=vec3(0.);'+D.zone.map(q=>`z=max(z,inb(p,vec3(${f(q[0])},${f(q[4])},${f(q[1])}),vec3(${f(q[2])},${f(q[5])},${f(q[3])}))*vec3(${f(q[6])},${f(q[7])},${f(q[8])}));`).join('')+'return z;}').replace('vec3(TREE)',`vec3(${f(D.tree[0])},5.2,${f(D.tree[1])})`)};
const VS=`#version''')   # 招牌背面不透字；灯光照得更高
r(" else if(K==3){vec3 tg", """ else if(K==20){vec2 g=U/vec2(.24,.075);g.x+=.5*mod(floor(g.y),2.);vec2 f=abs(fract(g)-.5);float fd=smoothstep(26.,5.,dist);
  col*=mix(1.,.80+.34*h(floor(g)),fd);col=mix(col,vec3(.42,.38,.36),step(.46,max(f.x,f.y-.06))*fd*.7);col*=light(n);}
 else if(K==22)col=C*light(n)*1.12;
 else if(K==21){float e=smoothstep(0.,.06,U.x)*smoothstep(1.,.94,U.x);float lum=max(C.r,C.g);
  col=C*(.45+.5*smoothstep(.0,.9,U.y))*(.6+.4*e)*.8;float fz=pow(1.-max(dot(n,v),0.),4.);col=mix(col,sky(reflect(-v,n))+light(n)*.12,.08+.6*fz);b=lum>.4?.07:0.;}
 else if(K==24){float x=U.x/.16,i=floor(x),y=U.y/1.3+h(vec2(i,3.));float fd=smoothstep(24.,5.,dist);col*=mix(1.,.82+.3*h(vec2(i,floor(y)))+.08*sin(U.y*40.+ns(U*6.)*9.)*smoothstep(7.,2.,dist),fd);
  col*=1.-.45*fd*step(.47,max(abs(fract(x)-.5),step(.4965,abs(fract(y)-.5))*.5));col*=light(n)*1.1;}
 else if(K==25){vec2 g=U/.6,f=abs(fract(g)-.5);float fd=smoothstep(26.,5.,dist);col*=mix(1.,.94+.1*h(floor(g)),fd);col*=1.-.3*fd*step(.488,max(f.x,f.y));vec3 l=light(n);float fz=pow(1.-max(dot(n,v),0.),4.);col=col*l*1.1+l*fz*.28;}
 else if(K==26){vec3 tg=normalize(cross(vec3(0,1,0),n));vec2 q=vec2(dot(W,tg)/1.7,W.y/3.9),i=floor(q),f=fract(q);float r=h(floor(i/vec2(2.,1.))+floor(Q.r*97.));float on=step(.74,r*.75+h(vec2(i.y,7.))*.36);
  float fin=step(f.x,.13),sp=step(f.y,.16);vec3 gl=mix(C*.3,sky(reflect(-v,n)),.55);col=mix(gl,vec3(1.,.78,.5)*(.28+.4*h(i+3.)),on*(1.-sp));col=mix(col,vec3(.36,.36,.42),fin*smoothstep(200.,60.,dist)*.9);b=on*(1.-fin)*(1.-sp)*.1;}
 else if(K==27){vec2 q=U*vec2(2.4,1.);float a=T*.12;col=mix(C*.5,C*1.25,U.y+.25*sin(q.x*2.+T*.4));
  col=mix(col,C*.28,step(U.y,.22+.10*sin(q.x*3.2+1.)+.05*sin(q.x*7.)));col=mix(col,vec3(.92,.94,1.)*.8,step(U.y,.12+.07*sin(q.x*2.1+4.)));
  for(int i=0;i<3;i++){float s=7.+float(i)*5.;vec2 p=q*s+vec2(sin(T*.5+float(i))*.4,a*s);vec2 c=floor(p);float k=h(c+float(i)*17.);col+=vec3(.9)*step(.7,k)*smoothstep(.26,.10,length(fract(p)-.5));}
  float mo=length(q-vec2(1.75,.74));col=mix(col,vec3(1.,.93,.72),smoothstep(.125,.115,mo));col*=.85;b=.16;}
 else if(K==28){float a=ns(U*9.),d=ns(U*26.+4.);col=C*(.35+.9*a*d+.35*d);col=mix(col,vec3(.34,.42,.16),step(.62,ns(U*3.+7.))*.45);col*=light(n)*1.25;vec2 g=U*3.2,c=floor(g);float s=smoothstep(.13,.04,length(fract(g)-.3-.4*vec2(h(c),h(c+9.))));float t=.6+.4*sin(T*2.+h(c)*30.);col+=vec3(1.,.85,.55)*s*t*1.2;b=s*t*.5;}
 else if(K==29){vec2 q=vec2(U.x,abs(U.y-.5)*2.);float far=smoothstep(9.,26.,dist),env=smoothstep(-.02,.10,q.x)*pow(max(1.-q.x,0.),.42);if(q.y>env)discard;
  float t=abs(fract(q.x*15.-q.y*2.1*sign(U.y-.5)*0.-q.y*2.3)-.5),need=step(t,mix(.27,.52,far)*(1.15-q.y*.55)),stem=step(q.y,.07);if(need+stem<.5)discard;
  vec3 a=C*(.55+.75*q.y)*(.8+.4*h(floor(W.xz*7.)));if(stem>.5)a=vec3(.20,.13,.08);a=mix(a,vec3(.80,.85,.92),smoothstep(.62,.86,ns(W.xz*2.3+W.y*1.7))*.75*step(.2,q.y)*(1.-stem));
  col=a*(light(n)*1.15+vec3(.03,.035,.05));col+=C*tree*vec3(1.1,.62,.25)*.55*ns(W.xz*3.1+W.y*4.);}
 else if(K==31){float t=smoothstep(.9,1.,tree);col=C*mix(light(n)*.9,vec3(1.35),t);b=.85*t;}
 else if(K==3){vec3 tg""")
r("const P={main:prog(VS,FS)", """const LV=`#version 300 es
precision highp float;layout(location=0)in vec4 a;layout(location=1)in vec4 c;uniform mat4 VP;uniform float ph,T,mir,tree;out vec3 C;
void main(){vec4 q=VP*vec4(a.xyz,1.);q.z-=.012*q.w/max(q.w,1.);float s=a.w*7.*ph/max(q.w,.1),m=mir>.5?1.5:2.2;gl_PointSize=clamp(s,m,46.);float k=min(1.,s/m);C=c.rgb*k*(.72+.28*sin(T*2.2+a.x*9.+a.z*7.))*smoothstep(150.,60.,q.w);if(c.w>.5){float h=(a.y-1.)/12.6,o=smoothstep(h*.92,h*.92+.08,tree);C*=o*1.15;if(o<.01)q=vec4(0.,0.,-9.,1.);}gl_Position=q;}`;
const LF=`#version 300 es
precision highp float;in vec3 C;out vec4 O;void main(){float d=length(gl_PointCoord-.5)*2.;float g=smoothstep(.42,.22,d),h=pow(max(1.-d,0.),2.5);O=vec4(C*(g*1.1+h*.42),g*.35);}`;
const GV=`#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=1)in vec3 n;uniform mat4 VP;out vec3 W,N;void main(){W=p;N=n;gl_Position=VP*vec4(p,1.);}`;
const GF=`#version 300 es
precision highp float;in vec3 W,N;out vec4 O;uniform vec3 cam;uniform sampler2D lm;
void main(){vec3 v=normalize(cam-W),n=normalize(N);if(dot(n,v)<0.)n=-n;vec3 r=reflect(-v,n);float f=.03+.42*pow(1.-max(dot(n,v),0.),3.5);float y=max(r.y,0.);
vec3 e=mix(vec3(.27,.13,.21),vec3(.045,.04,.115),pow(clamp(y*1.7,0.,1.),.55))+texture(lm,(W.xz+r.xz*9.)/400.+vec2(.45,.5)).rgb*(1.-abs(r.y))*.7;O=vec4(e*f*.9,f*.6);}`;
const P={lp:prog(LV,LF),gs:prog(GV,GF),main:prog(VS,FS)""")
# 店里不下雪
r("uniform mat4 VP;uniform vec3 cam;uniform float T,ph,mode;out vec4 C;", "uniform mat4 VP;uniform vec3 cam;uniform float T,ph,mode;uniform vec4 rms[RN];uniform vec2 rmy[RN];out vec4 C;"); r("if(p.y<.05)p.y=-9.;", "if(p.y<.05)p.y=-9.;for(int i=0;i<RN;i++)if(p.y>rmy[i].x&&p.y<rmy[i].y&&p.x>rms[i].x&&p.x<rms[i].z&&p.z>rms[i].y&&p.z<rms[i].w)p.y=-9.;")
r('const PV=`', 'const RN=window.STREET.vol.length+window.STREET.rooms.filter(q=>!q[11]).length,PV=`'); s = s.replace('rms[RN]', 'rms[${RN}]').replace('rmy[RN]', 'rmy[${RN}]').replace('i<RN;', 'i<${RN};')
r("gl.uniform1f(u.mode,0);", "gl.uniform1f(u.mode,0);gl.uniform4fv(u['rms[0]'],RMU);gl.uniform2fv(u['rmy[0]'],RMY);")
# ---------- 世界：换成导出的街道 ----------
cut("{ // 地面\n", "const sv=gl.createVertexArray()", """const SD=window.STREET,rooms=SD.rooms,polys=SD.polys.map(q=>{const X=q.p.map(e=>e[0]),Z=q.p.map(e=>e[1]);return{p:q.p,h:q.h,b:[Math.min(...X),Math.min(...Z),Math.max(...X),Math.max(...Z)]}});delete window.STREET;
const VO=SD.vol,PL=SD.plat,RP=SD.ramp,TR=SD.tree,SWT=SD.sw,LF_=SD.lift,FZ=[0,5.4,10.2,15,19.8,24.6],SV0=VO.concat(rooms.filter(q=>!q[11]).map(q=>[q[0],q[1],q[2],q[3],-1,q[4]])),RMU=new Float32Array(SV0.flatMap(q=>q.slice(0,4))),RMY=new Float32Array(SV0.flatMap(q=>q.slice(4,6)));
const roomAt=(x,z,m=0,y=0)=>rooms.findIndex(q=>y>q[10]-.6&&y<q[4]&&x>q[0]+m&&x<q[2]-m&&z>q[1]+m&&z<q[3]-m),volAt=(x,z,y=0)=>VO.findIndex(q=>x>q[0]&&x<q[2]&&z>q[1]&&z<q[3]&&y>q[4]&&y<q[5]),inVol=(x,z,y=0)=>volAt(x,z,y)>=0||roomAt(x,z,0,y)>=0;
let onR=null;const groundAt=(x,z,y)=>{let g=0;onR=null;for(const p of PL)if(p[4]>g&&p[4]<=y+.55&&x>=p[0]&&x<=p[2]&&z>=p[1]&&z<=p[3])g=p[4];for(const p of RP)if(x>=p[0]&&x<=p[2]&&z>=p[1]&&z<=p[3]){const t=p[4]==='x'?(x-p[0])/(p[2]-p[0]):(z-p[1])/(p[3]-p[1]),q=p[5]+(p[6]-p[5])*t;if(q<=y+.55&&q>=g-.05){g=Math.max(q,g);onR=p}}return g};
const flr=y=>{let f=0;FZ.forEach((v,i)=>{if(y>v-1)f=i});return f},inMall=(x,z,y)=>volAt(x,z,y)===0;
const inPoly=(q,x,z)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const a=q[i],b=q[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c}return c};
const inWall=(x,z,y=1)=>!inVol(x,z,y)&&polys.some(q=>y<q.h&&inPoly(q.p,x,z));
const raw=t=>Uint8Array.from(atob(t),c=>c.charCodeAt(0));let bN=0,gN=0;const bV=gl.createVertexArray(),gV=gl.createVertexArray(),qV=gl.createVertexArray(),chunks={};
{ // 每个四边形四个点，1/80 米；带贴图坐标的再加两个数。街上一块，每间店的室内各一块
 flat(-420,-420,420,420,0,hex(0x4a4652),M.road);{const q=SD.site;for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length];w.tri([a[0],.012,a[1]],[b[0],.012,b[1]],[0,.012,0],[0,1,0],hex(0x8f8890),M.pave)}}
 for(const[t,x,y,z,nx,nz,h,c]of SD.signs){const H=h*1.25;sign(t,x,y-H/2,z,nx,nz,H*4,H,{fg:'#fff',c})}
 for(const[t,x,z,h,c]of SD.gsign){const n0=w.v.length,W=h*4,H=h*1.25;sign(t,0,0,0,0,1,1,1,{fg:'#fff'});const V=w.v,uv=[];for(let i=n0;i<V.length;i+=12)uv.push([V[i+10],V[i+11]]);V.length=n0;const p=(a,b)=>[x+b*H/2,.055,z+a*W/2];w.quad(p(-1,-1),p(1,-1),p(1,1),p(-1,1),[0,1,0],c.map(v=>v*.42),M.sign,[uv[0],uv[1],uv[2],uv[5]])}
 // 四边形：每点 32 字节（位置 f32x3，法线 i8x3，颜色 u8x3，材质和贴图 f32x3），共用一套索引
 const D=new DataView(raw(SD.q).buffer),NQ=SD.mats.reduce((a,q)=>a+q[3],0),VB=new ArrayBuffer(NQ*128),VF=new Float32Array(VB),VI=new Int8Array(VB),VU=new Uint8Array(VB);let o=0,qi=0;
 for(const[c,k,uv,n,rm]of SD.mats){(chunks[rm]||(chunks[rm]=[qi,0]))[1]+=n;for(let i=0;i<n;i++,qi++){const P=[];for(let j=0;j<4;j++){const f=(qi*4+j)*8;const p=[D.getInt16(o,true)/80,D.getInt16(o+2,true)/80,D.getInt16(o+4,true)/80];o+=6;P.push(p);VF[f]=p[0];VF[f+1]=p[1];VF[f+2]=p[2];VF[f+5]=k===23?22:k;if(uv){VF[f+6]=D.getInt16(o,true)/250;VF[f+7]=D.getInt16(o+2,true)/250;o+=4}}
  const[a,b,d,e]=P,u=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],t=e[0]===d[0]&&e[1]===d[1]&&e[2]===d[2],f=t?[b[0]-a[0],b[1]-a[1],b[2]-a[2]]:[e[0]-b[0],e[1]-b[1],e[2]-b[2]];let N=[u[1]*f[2]-u[2]*f[1],u[2]*f[0]-u[0]*f[2],u[0]*f[1]-u[1]*f[0]],l=hyp(...N)||1;N=N.map(v=>v/l);if((k===5||k===6)&&N[1]<0)N=[0,1,0];let s=1;
  if(k===23){s=.75+.5*rnd();N=[N[0]*.5,.85,N[2]*.5]}if(k===29||(k===12&&rm===916)){const x=d[0]-TR[0],z=d[2]-TR[1],q=hyp(x,z)||1;if(k===29)N=[x/q*.8,.55,z/q*.8]}
  for(let j=0;j<4;j++){const f=(qi*4+j)*32;let M=N;if(k===29)M=[N[0]+(j>1?.2:-.2)*N[2],N[1],N[2]-(j>1?.2:-.2)*N[0]];for(let m=0;m<3;m++){VI[f+12+m]=clamp(M[m],-1,1)*127;VU[f+16+m]=Math.min(255,c[m]*s*255)}}}}
 gl.bindVertexArray(qV);buf(VU);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,32,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.BYTE,true,32,12);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,3,gl.UNSIGNED_BYTE,true,32,16);gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,3,gl.FLOAT,false,32,20);
 const IX=new Uint32Array(NQ*6);for(let i=0;i<NQ;i++)IX.set([i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3],i*6);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,IX,gl.STATIC_DRAW);gl.bindVertexArray(null);
 for(const q of SD.lights)glow(...q);for(const c of SD.circ)circ.push(c);for(const b of SD.solid)boxes.push(b);
 const L=new Int16Array(raw(SD.bulbs).buffer);bN=L.length/5;const d=new Float32Array(bN*8);for(let i=0;i<bN;i++)d.set([L[i*5]/80,L[i*5+1]/80,L[i*5+2]/80,L[i*5+3]/1000,...[[1,.66,.30,0],[1,.90,.74,0],[1,.72,.36,1],[1,.42,.24,1]][L[i*5+4]]],i*8);
 gl.bindVertexArray(bV);buf(d);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,32,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.FLOAT,false,32,16);
 const S=new Int16Array(raw(SD.glass).buffer),G=[];for(let i=0;i<S.length;i+=12){const p=j=>[S[i+j*3]/80,S[i+j*3+1]/80,S[i+j*3+2]/80],a=p(0),b=p(1),x=b[0]-a[0],z=b[2]-a[2],l=hyp(x,z)||1;for(const j of[0,1,2,0,2,3])G.push(...p(j),-z/l,0,x/l)}gN=G.length/6;
 gl.bindVertexArray(gV);buf(new Float32Array(G));for(const i of[0,1]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.FLOAT,false,24,i*12)}gl.bindVertexArray(null);
}
""")
r("gl.drawArrays(gl.TRIANGLES,0,sN);", "gl.drawArrays(gl.TRIANGLES,0,sN);gl.bindVertexArray(qV);chunksDraw(mir);")
r("function geo(vp,mir){", """// 只画看得到的块：按距离、楼层和水平视野筛
const GRP=Object.entries(SD.group).map(([k,q])=>[+k,q]);let drawn=0;
function chunksDraw(mir){const cx=cam[0],cy=cam[1],cz=cam[2],iv=volAt(cx,cz,cy),mall=iv===0,A=Math.tan((RW<RH?1.18:1.02)/2)*RW/RH+.15,s=sin(yaw),c=cos(yaw),up=Math.abs(pitch)>.55;
 const see=(q,y0,y1,D)=>{const dx=cx-clamp(cx,q[0],q[2]),dz=cz-clamp(cz,q[1],q[3]),dy=cy-clamp(cy,y0,y1);if(hyp(dx,dz,dy*1.6)>D)return false;if((!dx&&!dz)||up)return true;let l=1,r=1,b=1;for(const x of[q[0],q[2]])for(const z of[q[1],q[3]]){const X=x-cx,Z=z-cz,f=X*s+Z*c,h=Z*s-X*c;if(f>0)b=0;if(h>-f*A-.5)l=0;if(h<f*A+.5)r=0}return!(l||r||b)};
 const go=k=>{const q=chunks[k];if(q){gl.drawElements(gl.TRIANGLES,q[1]*6,gl.UNSIGNED_INT,q[0]*24);if(!mir)drawn+=q[1]*2}};if(!mir)drawn=0;if(!mall||cz<15)go(0);
 for(const[k,q]of GRP){if(k<912&&!(mall||iv>=0||see(q,q[4],q[5],26)))continue;if(see(q,q[4],q[5],mir?Math.min(q[6],40):q[6]))go(k)}
 rooms.forEach((q,i)=>{if(q[11]===1&&iv<0)return;if(see(q,q[10],q[4],mir?14:q[11]===1?30:q[5].startsWith('华为')||q[5].startsWith('优衣')?60:46))go(i+1)})}
function geo(vp,mir){""")
r("const eV=gl.createVertexArray();", """const eV=gl.createVertexArray();
function glassP(vp){const u=P.gs.u;gl.useProgram(P.gs.p);gl.uniformMatrix4fv(u.VP,false,vp);gl.uniform3fv(u.cam,cam);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tL);gl.uniform1i(u.lm,0);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.bindVertexArray(gV);gl.drawArrays(gl.TRIANGLES,0,gN);gl.depthMask(true);gl.disable(gl.BLEND)}
function bulbs(vp,mir,h){const u=P.lp.u;gl.useProgram(P.lp.p);gl.uniformMatrix4fv(u.VP,false,vp);gl.uniform1f(u.ph,h);gl.uniform1f(u.T,T);gl.uniform1f(u.mir,mir);gl.uniform1f(u.tree,treeOn);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);gl.bindVertexArray(bV);gl.drawArrays(gl.POINTS,0,bN);gl.depthMask(true);gl.disable(gl.BLEND)}""")
r("geo(mv,1);sky(inv(mv));", "geo(mv,1);sky(inv(mv));bulbs(mv,1,fb.r.H/Math.tan(fov/2)*.5);"); r("geo(VP,0);sky(inv(VP));", "geo(VP,0);sky(inv(VP));glassP(VP);bulbs(VP,0,RH/Math.tan(fov/2)*.5);")
r('lc.width=lc.height=1024;', 'lc.width=lc.height=1536;'); r('S=1024/300;', 'S=1536/400;'); r('g.fillRect(0,0,1024,1024)', 'g.fillRect(0,0,1536,1536)'); r('X=(x+150)*S,Y=(z+150)*S', 'X=(x+180)*S,Y=(z+200)*S')
r('gl.uniform1f(w.refl,0);', 'gl.uniform1f(w.refl,0);gl.uniform1f(w.tree,treeOn);'); r('if(useR){gl.bindFramebuffer', 'if(useR&&volAt(cam[0],cam[2],cam[1])!==0){gl.bindFramebuffer')
# 招牌图集扩到 256 格
r('atl.width=2048;atl.height=2048;', 'atl.width=3072;atl.height=3072;'); r('u=(i%4)/4,v=(i>>2)/16,e=.002,', 'u=(i%8)/8,v=(i>>3)/32,e=.0008,'); r('c=[u+e,v+e,u+.25-e,v+.0625-e]', 'c=[u+e,v+e,u+.125-e,v+.03125-e]'); r('g.clearRect(0,0,2048,2048)', 'g.clearRect(0,0,3072,3072)'); r('x=i%4*512,y=(i>>2)*128;', 'x=i%8*384,y=(i>>3)*96;'); r('g.translate(x+256,y+68);let z=104;', 'g.translate(x+192,y+51);let z=78;'); r('.width>480)', '.width>360)')
# ---------- 起点、行人、店员；去掉车、任务、铃铛 ----------
r("yaw=PI,pitch=.2", "yaw=PI/2,pitch=.2"); r("hero={x:-16.6,z:71,y:0,vy:0,h:PI,", "hero={x:-41.5,z:47.5,y:0,vy:0,gr:1,h:PI/2,")
cut("addCar('car',-34", "// 环路车流", ""); r("i<12;i++){const d=i&1?1:-1;traf", "i<0;i++){const d=i&1?1:-1;traf")
cut("const zones=[", "for(let i=0;i<64", "const zones=[[-44,-25,30,-19.5],[20,-25,120,-19.5],[-14,-16,60,-14.3],[60,-16,118,-14.6],[-14,-30,50,-28.7],[62,-31,120,-28.7],[126,-80,135,-34],[126,-42,176,-34],[-62,20,-20,31],[-62,43,-20,49],[-160,37.5,-66,43],[-160,37.5,-66,43],...FZ.flatMap(y=>[[26,8.7,111,12.3,y],[26,30.7,111,34.3,y]]),[-9,-47,47,-43,5.4],[-9,-47,47,-43,10.2],[0,0,0,0]];\n"); r("i<64;i++){const q=zones", "i<66;i++){const q=zones")
r("npcs.push({x:rr(q[0],q[2]),", "npcs.push({y:q[4]||0,x:rr(q[0],q[2]),")
r("for(const[x,z]of[[-8,-19],[10,40]])guards", """rooms.forEach((q,i)=>{if(q[11]===1?i%3:i%2)return;const z=[q[0]+1,q[1]+1,q[2]-1,q[3]-1];npcs.push({y:q[10],x:q[6]-q[8]*1.6,z:q[7]-q[9]*1.6,q:z,tx:rr(z[0],z[2]),tz:rr(z[1],z[3]),h:0,ph:0,v:.8,mv:0,wait:rr(0,5),l:look1(i+40),jump:0,in:i})});   // 店里的顾客
for(const[x,z]of[])guards""")
cut("const who={", "const puppy=", "const who=Object.fromEntries(SD.keep.map(([n,t,x,z,h,y],i)=>['k'+i,{n,t,x,z,h,y,l:look1(i*3+2,{apron:i%3?1:0,hat:0,pack:0,...(/华为|优衣库/.test(n)?{coat:hex(0xc4202a),apron:0}:{})})}]));\n"); r("puppy={x:-46,z:-46.5", "puppy={x:9e3,z:9e3")
r("const done={zhou:0,li:0,chi:0,man:0};", "const done=Object.fromEntries(Object.keys(who).map(k=>[k,1]));"); r("function chat(k){const N=who[k],n=N.n;", "function chat(k){const N=who[k],n=N.n;return talk(n,[N.t]);")
r("for(const k in who){const N=who[k];if(vis(N.x,N.z,80)){", "for(const k in who){const N=who[k];if(Math.abs(N.y-hero.y)<3&&vis(N.x,N.z,22)){"); r("person(N.x,0,N.z,N.h,", "person(N.x,N.y,N.z,N.h,"); r("{wave:!done[k]&&!mi&&hyp(N.x-hero.x,N.z-hero.z)<14}", "{wave:!dlg&&hyp(N.x-hero.x,N.z-hero.z)<5&&hyp(N.x-hero.x,N.z-hero.z)>2.6}")
r("if(vis(n.x,n.z,55))person(n.x", "if(Math.abs(n.y-cam[1]+1.5)<6.5&&vis(n.x,n.z,n.in===undefined?(n.y?34:50):18))person(n.x"); r("sin(Math.min(1,n.jump)*PI)*.5,n.z", "n.y+sin(Math.min(1,n.jump)*PI)*.5,n.z"); r("trs(ID,x,.055,z,0,0,0,.46*S,1,.46*S)", "trs(ID,x,(a.gy===undefined?y:a.gy)+.055,z,0,0,0,.46*S,1,.46*S)"); r("arm:hero.box?-.95:hero.y>.1?-2:undefined,", "gy:groundAt(hero.x,hero.z,hero.y),arm:hero.box?-.95:!hero.gr?-2:undefined,"); r("if(hd<m&&hd>.01)", "if(hd<m&&hd>.01&&Math.abs(n.y-hero.y)<2)")
s = re.sub(r"const cores=\[\[.*?\]\]", "const cores=[]", s, count=1); s = re.sub(r"const bells=\[\[.*?\]\]", "const bells=[]", s, count=1)
r("localStorage.getItem('gjxy')", "null"); cut("const save=()=>", "\n", "const save=()=>{};")
r("if(hyp(hero.x-42,hero.z-32)<60&&parts.length<1500)for(let i=0;i<3;i++){const a=Math.random()*2*PI;parts.push({x:42,y:1.8,z:32,vx:cos(a)*1.7,vy:6+Math.random(),vz:sin(a)*1.7,", "if(hyp(hero.x-151,hero.z+53)<60&&parts.length<1500)for(let i=0;i<5;i++){const a=Math.random()*2*PI,j=i-2;parts.push({x:151+j*5,y:.2,z:-53,vx:cos(a)*.7,vy:6.6-Math.abs(j)*.9+Math.random(),vz:sin(a)*.7,")
# ---------- 碰撞：真实多边形；店铺范围内改由墙、门和家具碰撞 ----------
r("function push(o,r){let hit=0;", """function pushP(o,r,y=o.y||0){let hit=0;if(inVol(o.x,o.z,y+.1))return 0;for(const q of polys){const b=q.b;if(y>q.h||o.x<b[0]-r||o.x>b[2]+r||o.z<b[1]-r||o.z>b[3]+r)continue;let bd=1e9,bx=0,bz=0;const p=q.p;for(let i=0,j=p.length-1;i<p.length;j=i++){const a=p[j],e=p[i],ex=e[0]-a[0],ez=e[1]-a[1],t=clamp(((o.x-a[0])*ex+(o.z-a[1])*ez)/(ex*ex+ez*ez||1),0,1),x=a[0]+ex*t,z=a[1]+ez*t,d=(o.x-x)**2+(o.z-z)**2;if(d<bd){bd=d;bx=x;bz=z}}
  const I=inPoly(p,o.x,o.z);if(I||bd<r*r){hit=1;const l=Math.sqrt(bd)||1e-4,k=(I?-1:1)*r/l;const dx=o.x-bx,dz=o.z-bz;o.x=bx+dx*k;o.z=bz+dz*k}}return hit}
const BG=new Map(),bk=(x,z)=>Math.floor(x/6)*1000+Math.floor(z/6),bx=(x,z)=>BG.get(bk(x,z))||[];for(const b of boxes)for(let i=Math.floor((b[0]-1.5)/6);i<=Math.floor((b[2]+1.5)/6);i++)for(let j=Math.floor((b[1]-1.5)/6);j<=Math.floor((b[3]+1.5)/6);j++){const k=i*1000+j;BG.has(k)?BG.get(k).push(b):BG.set(k,[b])}
function push(o,r){const Y=o.y||0;let hit=pushP(o,r);""")
r('for(const b of boxes){const x=clamp(o.x,b[0],b[2])', 'for(const b of bx(o.x,o.z)){if(Y+1.6<b[5]||Y>Math.max(b[4]-.12,b[5]+2.2))continue;const x=clamp(o.x,b[0],b[2])'); r('for(const c of circ){const dx=o.x-c[0]', 'for(const c of circ){if(Y<c[3]-1.6||Y>c[3]+3.5)continue;const dx=o.x-c[0]')
r('hero.y+=hero.vy*dt;if(hero.y<0){hero.y=0;hero.vy=0}', 'hero.y+=hero.vy*dt;{const g=groundAt(hero.x,hero.z,hero.y+.25);if(hero.y<=g||(hero.vy<=0&&hero.gr&&hero.y-g<.5)){hero.y=g;hero.vy=0;hero.gr=1;if(onR&&onR[7])hero.z+=onR[7]*dt}else hero.gr=0}'); r('!hero.car&&hero.y===0)', '!hero.car&&hero.gr)')
r(" const ox=o.x,oz=o.z;o.x=clamp(o.x,-119,119);o.z=clamp(o.z,-101,113);", """ const ox=o.x,oz=o.z;o.x=clamp(o.x,-170,177);if(o.x>121)o.z=clamp(o.z,-84,-14.6);if(o===hero&&(ox!==o.x||oz!==o.z)&&T-lastEdge>4){lastEdge=T;toast('这边还没做好，先逛别处',1.8)}""")
r("const inWalk=", "let lastEdge=-9,lastRoom=-1;const inWalk=")
r("treeOn+=clamp(treeGoal", "{const i=roomAt(hero.x,hero.z,.6,hero.y+.1);if(i>=0&&i!==lastRoom&&playing)toast(rooms[i][5],1.6);lastRoom=i}treeOn+=clamp(treeGoal")
r("for(const b of boxes)if(y<b[4]&&x>", "for(const b of bx(x,z))if(y<b[4]&&y>b[5]-.05&&x>"); r("if(y<.2){D=s-.25;break}let h=0;", "if(y<.2){D=s-.25;break}let h=0;for(const p of PL)if(x>p[0]&&x<p[2]&&z>p[1]&&z<p[3]&&(camT[1]<p[4]?y>p[4]-.65:y<p[4]+.2)){h=1;break}")
r("{h=1;break}if(h){D=Math.max", "{h=1;break}if(!h){const L=lastRoom>=0&&rooms[lastRoom],m=L&&L[11]?0:.7,v=VO[cV_];if((L&&y>L[4]-.2&&x>L[0]+m&&x<L[2]-m&&z>L[1]+m&&z<L[3]-m)||(v&&y>v[5]-.35&&x>v[0]&&x<v[2]&&z>v[1]&&z<v[3])||(y<13&&hyp(x-TR[0],z-TR[1])<3.9*(1-(y-1)/12.4)+.1)||inWall(x,z,y)||inWall(x+.25,z,y)||inWall(x-.25,z,y)||inWall(x,z+.25,y)||inWall(x,z-.25,y))h=1}if(h){D=Math.max")
r("if(window.zoom)camD=window.zoom;", "const cV_=volAt(hero.x,hero.z,hero.y+.5);if(window.zoom)camD=window.zoom;"); r("ty+hero.y*.6,k)", "ty+hero.y,k)")
r("innerWidth<innerHeight?5:4.4;", "lastRoom>=0?3.1:innerWidth<innerHeight?5:4.4;")
r("if(!playing){yaw=PI+sin(T*.12)*.12", "if(!playing){yaw=3.72+sin(T*.12)*.08"); r("yaw=PI;pitch=.16;$('go').blur();toast('时光广场')", "yaw=3.72;pitch=-.03;$('go').blur();toast('旗舰广场')")
r(" if(eng&&ac){const v", " {const e={x:cam[0],z:cam[2]};pushP(e,.2,cam[1]);cam[0]=e.x;cam[2]=e.z}   // 贴墙时镜头沿墙滑开\n if(eng&&ac){const v")
r("else if(d<.6){n.wait", "else if(d<.6||(n.tt=(n.tt||0)+dt)>20){n.tt=0;n.wait")
i = s.index("const near=()=>{"); j = s.index("function action(){", i); s = s[:i] + '''const near=()=>{if(dlg||hero.car)return null;let b=null,d=2.6;for(const k in who){const N=who[k],q=hyp(N.x-hero.x,N.z-hero.z);if(q<d&&Math.abs(N.y-hero.y)<2){d=q;b={k,s:'聊聊'}}}
 if(hero.y<1){const q=Math.min(hyp(SWT[0]-hero.x,SWT[1]-hero.z)-.6,hyp(TR[0]-hero.x,TR[1]-hero.z)-3.9);if(q<2.6&&d>1.2)b={tree:1,s:treeGoal?'关灯':'点亮'}}
 if(!sal&&hyp(hero.x-SL[0],hero.z-SL[1])<2.2&&hero.y<1)b={salute:1,s:'敬礼'};if(sal>0)return null;
 if(inMall(hero.x,hero.z,hero.y+.5)&&hyp(LF_[0]-hero.x,LF_[1]-hero.z)<3)b={lift:1,s:'电梯去 '+((flr(hero.y)+1)%6+1)+'F'};return b};
function toggleTree(){treeGoal=treeGoal?0:1;if(jg){jg.gain.setTargetAtTime(0,ac.currentTime,.08);jg=null}if(!treeGoal)[4,2,0].forEach((p,i)=>ding(PENT[p]*.5,i*.14,.11,1.8));if(treeGoal){if(ac){jg=ac.createGain();jg.gain.value=1;jg.connect(mg);jingle(ac,jg,ac.currentTime+.08);nextN=ac.currentTime+11}toast('灯从树脚一圈圈亮上去',2.6);fw=treeSeen?0:7;treeSeen=1;npcs.forEach(n=>{if(!n.y&&hyp(n.x-TR[0],n.z-TR[1])<26)n.jump=1})}else toast('灯灭了，广场一下安静下来',2.4)}
// 《Jingle Bells》副歌，James Lord Pierpont 1857 年作，公有领域。自编 8 小节，约 10 秒
let jg=null;function jingle(c,out,t0){const B=60/192,hz=m=>440*2**((m-69)/12),nb=c.createBuffer(1,c.sampleRate*.2,c.sampleRate),nd=nb.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=rnd()*2-1;
 const osc=(ty,m,t,d,v,a=.004)=>{const o=c.createOscillator(),g=c.createGain();o.type=ty;o.frequency.value=hz(m);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(g).connect(out);o.start(t);o.stop(t+d+.02)};
 const bell=(m,t,v)=>{osc('sine',m,t,1.1,v);osc('sine',m+12,t,.7,v*.45);osc('sine',m+24.1,t,.3,v*.22);osc('triangle',m-12,t,.4,v*.35)};
 const sleigh=(t,v)=>{const n=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();n.buffer=nb;f.type='bandpass';f.frequency.value=7800;f.Q.value=2.2;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0001,t+.11);n.connect(f).connect(g).connect(out);n.start(t);n.stop(t+.12)};
 const M=[[76,1],[76,1],[76,2],[76,1],[76,1],[76,2],[76,1],[79,1],[72,1.5],[74,.5],[76,4],[77,1],[77,1],[77,1.5],[77,.5],[77,1],[76,1],[76,1],[76,.5],[76,.5],[79,1],[79,1],[77,1],[74,1],[72,4]];let b=0;for(const[m,l]of M){bell(m,t0+b*B,.16);if(b>=16)bell(m-(m===77||m===74?3:m===79?5:m===76?4:5),t0+b*B,.06);b+=l}
 [[48,64,67],[48,64,67],[48,64,67],[48,64,70],[53,65,69],[48,64,67],[43,65,71],[48,64,67]].forEach((h,i)=>{for(let j=0;j<4;j++){const t=t0+(i*4+j)*B;if(i===7&&j>1)continue;j%2?h.slice(1).forEach(m=>osc('triangle',m,t,.17,.07)):osc('triangle',j&&i<7?h[0]-5:h[0],t,.36,.24,.008);for(const q of[0,.5])sleigh(t+q*B,q?.10:j%2?.26:.16)}});
 [84,88,91,96].forEach((m,i)=>bell(m,t0+(28+i*.5)*B,.07));return 32*B}
// 敬礼：站到华为店朝广场一侧的亮圈里按 F，人面朝店，镜头在右后方，约 5 秒。号角曲是原创
const SL=SD.salute;let sal=0,inSL=0;const ss=u=>{u=clamp(u,0,1);return u*u*(3-2*u)},salW=()=>sal>0?ss((4.8-sal)/.35)*ss((sal-.05)/.4):0;
function doSalute(){if(sal>0||hero.car||dlg||!hero.gr)return;sal=5.4;hero.sp=0;tT=0;if(jg){jg.gain.setTargetAtTime(0,ac.currentTime,.08);jg=null}if(ac){fanfare(ac,mg,ac.currentTime+.35);nextN=ac.currentTime+6.5}}
function saluteStep(dt){const i=hyp(hero.x-SL[0],hero.z-SL[1])<2.2&&hero.y<1?1:0;if(i&&!inSL&&playing&&!sal)toast(touch?'面朝华为店，点“敬礼”':'面朝华为店，按 F 敬礼',3);inSL=i;if(sal>0){sal=Math.max(0,sal-dt);const k=1-Math.exp(-5*dt);hero.x=lerp(hero.x,SL[0],k);hero.z=lerp(hero.z,SL[1],k);hero.h+=angd(hero.h,PI)*k;yaw+=angd(yaw,PI+(innerWidth<innerHeight?.07:.40))*k;pitch=lerp(pitch,-.15,k);lastLook=T;if(!sal)toast('礼毕，圣诞快乐',2.2)}}
function fanfare(c,out,t0){const B=60/132,hz=m=>440*2**((m-69)/12),nb=c.createBuffer(1,c.sampleRate*.3,c.sampleRate),nd=nb.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=rnd()*2-1;
 const brass=(m,b,l,v)=>{const t=t0+b*B,d=l*B,f=c.createBiquadFilter(),g=c.createGain();f.type='lowpass';f.Q.value=.8;f.frequency.setValueAtTime(500,t);f.frequency.linearRampToValueAtTime(3400,t+.06);f.frequency.linearRampToValueAtTime(1900,t+d);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.025);g.gain.setValueAtTime(v*.85,t+Math.max(.03,d*.8));g.gain.linearRampToValueAtTime(0,t+d*.98);f.connect(g).connect(out);for(const q of[-5,5]){const o=c.createOscillator();o.type='sawtooth';o.frequency.value=hz(m);o.detune.value=q;o.connect(f);o.start(t);o.stop(t+d)}};
 const snare=(b,v)=>{const t=t0+b*B,n=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();n.buffer=nb;f.type='highpass';f.frequency.value=1500;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0001,t+.12);n.connect(f).connect(g).connect(out);n.start(t);n.stop(t+.13)};
 const timp=(m,b,v)=>{const t=t0+b*B,o=c.createOscillator(),g=c.createGain();o.frequency.setValueAtTime(hz(m)*1.25,t);o.frequency.exponentialRampToValueAtTime(hz(m),t+.05);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0001,t+.6);o.connect(g).connect(out);o.start(t);o.stop(t+.62)};
 const E=1/3;for(const[b,l,...n]of[[0,E,67,64],[E,E,67,64],[2*E,E,67,64],[1,1.5,72,67,64],[2.5,.5,67,64],[3,1.5,76,72,67],[4.5,.5,72,67],[5,E,77,72,69],[5+E,E,76,72,67],[5+2*E,E,77,74,71],[6,4.6,79,76,72,67,48]])n.forEach((m,i)=>brass(m,b,l,i?.075:.12));
 [1,3,5].forEach((b,i)=>brass([48,45,41][i],b,1.8,.10));[1,2.5,3,4.5,5,6,8,10].forEach((b,i)=>timp(i%2&&b<6?43:36,b,.42));for(let b=0;b<6;b+=.5){snare(b,.16);b%1&&snare(b+.25,.09)}for(let i=0;i<16;i++)snare(6+i*.25,.05+i*.009);snare(10,.28);return 10.6*B}
let treeSeen=0;
''' + s[j:]
r("const n=near();if(!n)return;if(n.k){", "const n=near();if(!n)return;if(n.salute)return doSalute();if(n.tree)return toggleTree();if(n.lift){const f=(flr(hero.y)+1)%6;hero.y=FZ[f];hero.vy=0;hero.gr=1;camT[1]=1.55+hero.y;ding(880,0,.1,.5);toast((f+1)+'F',1.4);return}if(n.k){")
r("boom(-20+rr(-35,35),rr(38,58),-60+rr(-25,25)", "boom(TR[0]+rr(-30,30),rr(34,50),TR[1]+rr(-22,10)")
r("cv.width=W;cv.height=H;", "cv.width=W;cv.height=H;", 1)
# ---------- 跑步：按真人步态的关节角度（度），p=0 是脚落地，约 0.36 蹬离，之后收腿、抬腿、腾空 ----------
r("function person(x,y,z,h,a,o,ph,mv,t){", """const GP=[0,.15,.36,.48,.66,.82,1],GK=[[32,14,-14,-8,34,50,32],[14,38,16,56,100,60,14],[-6,22,-22,-14,0,2,-6]];
const gk=(v,p)=>{p-=Math.floor(p);let i=0;while(p>=GP[i+1])i++;const n=6,X=k=>GP[((k%n)+n)%n]+Math.floor(k/n),V=k=>v[((k%n)+n)%n],m=k=>(V(k+1)-V(k-1))/(X(k+1)-X(k-1)),h=GP[i+1]-GP[i],u=(p-GP[i])/h;return(2*u**3-3*u*u+1)*V(i)+(u**3-2*u*u+u)*h*m(i)+(3*u*u-2*u**3)*V(i+1)+(u**3-u*u)*h*m(i+1)};
function gait(ph,k){const D=PI/180,F=.36,leg=p=>{const hp=gk(GK[0],p)*(.80+.28*k),kn=14+(gk(GK[1],p)-14)*(.78+.27*k),an=gk(GK[2],p),th=-hp*D+.07,sn=th+kn*D,ft=sn-an*D;return{p:p-Math.floor(p),hp:-hp*D,kn:Math.max(.03,kn*D),an:-an*D,e:.39*cos(th)+.37*cos(sn)+.10*cos(ft)+.13*Math.max(0,sin(ft))}},R=leg(ph/(2*PI)-.75),L=leg(ph/(2*PI)-.25);
 let e;if(R.p<F)e=R.e;else if(L.p<F)e=L.e;else{const u=(Math.min(R.p>=F?R.p:9,L.p>=F?L.p:9)-F)/(.5-F);e=lerp(leg(F).e,leg(0).e,u)+4*u*(1-u)*(.045+.025*k)}
 return{R,L,drop:.86-e,yaw:(R.hp-L.hp)}}
function person(x,y,z,h,a,o,ph,mv,t){""")
r("const drop=sit?0:.80*(1-cos(sw))*.92-run*.05*Math.abs(cos(ph));", "const W=sit?0:run*run*(3-2*run),K=clamp(((a.sp||4)-4)/3.4,0,1),G=W>0?gait(ph,K):null,mx=(u,v)=>G?lerp(u,v,W):u,drop=sit?0:mx(.80*(1-cos(sw))*.92,G&&G.drop);")
r("0,.93,0,sin(ph)*.13*mv,sit?0:.02*mv,sit?0:cos(ph)*.045*mv+sh*.03)", "0,.93,0,mx(sin(ph)*.13*mv,G&&G.yaw*.11),sit?0:mx(.02*mv,.07),sit?0:mx(cos(ph)*.045*mv,cos(ph)*.03)+sh*.03)")
r("-sin(ph)*.26*mv,(a.lean||0)+.05*mv+.16*run+br", "mx(-sin(ph)*.26*mv,G&&G.yaw*-.25),(a.lean||0)+mx(.05*mv+.16*run,.10+.07*K)+br")
r("(a.hy||0)+sin(ph)*.13*mv+", "(a.hy||0)+mx(sin(ph)*.13*mv,G&&G.yaw*.14)+"); r("-.04*mv-.10*run+sin(tt*.8)*.03", "mx(-.04*mv-.10*run,-.13-.06*K)+sin(tt*.8)*.03")
r("ln=sit?-1.38:s*sw+(run*-.12),kn=sit?1.32:Math.max(0,sc)*(.95*mv+.55*run)+.05+.10*mv;", "g_=G&&(s>0?G.R:G.L),ln=sit?-1.38:mx(s*sw+(run*-.12),g_&&g_.hp),kn=sit?1.32:mx(Math.max(0,sc)*(.95*mv+.55*run)+.05+.10*mv,g_&&g_.kn),aw=g_?cos(2*PI*(g_.p-.86)):0;")
r("sit?.06:-(ln+kn)*(sc>0?.55:.92)+Math.max(0,sp)*.30*mv)", "sit?.06:mx(-(ln+kn)*(sc>0?.55:.92)+Math.max(0,sp)*.30*mv,g_&&g_.an))")
r("wv?-2.5:-s*sw*(.85+.25*run)+.04,", "wv?-2.5:mx(-s*sw*(.85+.25*run)+.04,.18+(.62+.24*K)*aw),"); r(":.13+.05*run;", ":mx(.13+.05*run,.13);")
r("-(.22+.45*mv*(1+s*sin(ph)*.35)+run*.75);", "mx(-(.22+.45*mv*(1+s*sin(ph)*.35)+run*.75),-1.62+.24*aw);"); r("g=trs(j,0,0,0,0,bd,0)", "g=trs(j,0,0,0,G&&!up&&!wv?-s*W*(.20-.10*aw):0,bd,0)")
r("hero.ph+=hero.sp*dt*2.5;", "hero.ph+=lerp(hero.sp*2.5,2*PI*(1.08+.09*hero.sp),clamp((hero.mv-.62)*2.2,0,1))*dt;"); r("gy:groundAt(hero.x,hero.z,hero.y),", "sp:hero.sp,sal:salW(),gy:groundAt(hero.x,hero.z,hero.y),")
r("const fz=dlg||!playing;", "saluteStep(dt);const fz=dlg||!playing||sal>0;"); r("lastRoom>=0?3.1:innerWidth", "sal>0?(innerWidth<innerHeight?5.6:4.2):lastRoom>=0?3.1:innerWidth")
r("st($('hint'),'t','按 E '+s)", "st($('hint'),'t',(n&&n.salute?'按 F ':'按 E ')+s)"); r("if(k==='h')horn()", "if(k==='f'){const n=near();if(n&&n.salute)doSalute()}if(k==='h')horn()")
# 敬礼：照队列动作要领——大臂抬平、与两肩成一线，前臂和手腕伸直，五指并拢，中指触太阳穴、与眉同高，手心向下、略向外张约 20°
r("function person(x,y,z,h,a,o,ph,mv,t){", """const v3=(a,b,f)=>a.map((v,i)=>f(v,b[i])),dt3=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],nz3=a=>{const l=Math.sqrt(dt3(a,a))||1;return a.map(v=>v/l)},cr3=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],pp3=(a,n)=>{const d=dt3(a,n);return nz3(a.map((v,i)=>v-d*n[i]))};
function saluteArm(q,chest,w){const S=[-.165,1.355,-.005],E=[-.3675,1.1841,-.005],A=nz3(v3(E,S,(a,b)=>a-b)),L1=.265,L2=.405,mix=(a,b)=>v3(a,b,(u,v)=>lerp(u,v,w));
 const P0=[-.215,.715,.03],P1=[-.46,1.12,.30],P2=[-.152,1.668,.074];let T=P0.map((v,i)=>v*(1-w)*(1-w)+2*w*(1-w)*P1[i]+w*w*P2[i]),d=v3(T,S,(a,b)=>a-b),D=Math.min(Math.sqrt(dt3(d,d)),L1+L2-.003);const u=nz3(d),c=clamp((L1*L1+D*D-L2*L2)/(2*L1*D),-1,1),pl=pp3(mix([-.45,0,-1],[-1,0,0]),u),e=nz3(u.map((v,i)=>v*c+pl[i]*Math.sqrt(1-c*c))),el=S.map((v,i)=>v+e[i]*L1),f=nz3(S.map((v,i)=>v+u[i]*D-el[i]));
 const fw=pp3([0,0,1],f),dn=pp3([0,-1,-.001],f),out=nz3(dn.map((v,i)=>v*.94+fw[i]*.34)),palm=pp3(mix([1,0,0],out),f),h=f.map((v,i)=>v-dt3(f,e)*e[i]),hz=pp3(h.map((v,i)=>v+(i===2?.12:0)),e);
 const put=(b,ax,zz,piv,to)=>{const X=ax,Y=cr3(zz,ax),Z=zz,A2=cr3([0,0,1],A),m=new Float32Array(16);for(let r=0;r<3;r++)for(let k=0;k<3;k++)m[k*4+r]=X[r]*A[k]+Y[r]*A2[k]+Z[r]*(k===2?1:0);for(let r=0;r<3;r++)m[12+r]=to[r]-(m[r]*piv[0]+m[4+r]*piv[1]+m[8+r]*piv[2]);m[15]=1;const M=mul(chest,m,pool[pi=(pi+1)%4000]),k=clamp(w/.2,0,1);for(let i=0;i<16;i++)q.B[b*16+i]=lerp(q.B[b*16+i],M[i],k)};
 put(3,e,hz,S,S);put(5,f,cr3(f,palm),E,el)}
// 敬礼用的右手：手指并拢、伸直，拇指贴住食指
function flatHand(V){const d=new DataView(V.buffer),G=2.0479688/32767,A=[-.7642,-.6450],N=[-.6450,.7642];for(let i=0;i<V.length;i+=20){if(V[i+6]!==4)continue;let b=0;for(let k=1;k<4;k++)if(V[i+16+k]>V[i+16+b])b=k;if(V[i+12+b]!==5)continue;const x=d.getInt16(i,true)*G+.3675,y=d.getInt16(i+2,true)*G-1.1841;let z=d.getInt16(i+4,true)*G,t=x*A[0]+y*A[1],n=x*N[0]+y*N[1];const k=clamp((t-.29)/.05,0,1);if(z>.034)z=.034+(z-.034)*.18;z=lerp(z,-.003+(z+.003)*.66,k);n=lerp(n,n+clamp((t-.30)/.10,0,1)*.022,1);n=lerp(n,n*.8,k);d.setInt16(i,(-.3675+t*A[0]+n*N[0])/G,true);d.setInt16(i+2,(1.1841+t*A[1]+n*N[1])/G,true);d.setInt16(i+4,z/G,true)}}
function person(x,y,z,h,a,o,ph,mv,t){""")
r("const a=gl.createVertexArray();gl.bindVertexArray(a);buf(V);[[0,3,gl.SHORT,0]", "if(key==='heroS')flatHand(V);const a=gl.createVertexArray();gl.bindVertexArray(a);buf(V);[[0,3,gl.SHORT,0]"); r("q.m=o.mesh;q.P=palette(o);q.x=x;q.z=z;\n const tt", "q.m=a.sal>.3?skin('heroS',['hero']):o.mesh;q.P=palette(o);q.x=x;q.z=z;\n const tt")
r("sh=sin(tt*.55)*idle", "sh=sin(tt*.55)*idle*(1-(a.sal||0))"); r("sin(tt*.37)*.28*idle*(sit?0:1)", "sin(tt*.37)*.28*idle*(sit?0:1-(a.sal||0))")   # 敬礼时目视前方、身体不晃
r(" if(!sit)put('shade',trs(ID,x,(a.gy", " if(a.sal>0)saluteArm(q,chest,a.sal);\n if(!sit)put('shade',trs(ID,x,(a.gy")
# ---------- HUD ----------
r("areas=[['高街'", "areas=[['水广场',123,-99,200,-14],['旗舰广场',-190,12,-14,60],['旗舰广场',-190,-9,-51.5,60],['高街',-66,-33,123,-9],['街区',-999,-999,999,999],['高街'")
r("areas.find(a=>hero.x>=a[1]&&hero.x<=a[3]&&hero.z>=a[2]&&hero.z<=a[4])[0]", "(lastRoom>=0?(hero.y>1?(flr(hero.y)+1)+'F ':'')+rooms[lastRoom][5].replace(' 2F',''):(v=>v===0?'商场 '+(flr(hero.y)+1)+'F':v>0&&v<5?'过街桥':v>4&&v<7?'餐饮楼 '+(flr(hero.y)+1)+'F':v===7?'餐饮楼 1F':0)(volAt(hero.x,hero.z,hero.y+.5))||areas.find(a=>hero.x>=a[1]&&hero.x<=a[3]&&hero.z>=a[2]&&hero.z<=a[4])[0])")
cut("g.fillStyle='#6b5c69';g.fillRect(-97", "\n", "g.fillStyle='#8f7a80';g.beginPath();SD.site.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.fill();g.fillStyle='#e8d6c8';for(const q of polys){g.beginPath();q.p.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.closePath();g.fill()}g.fillStyle='#e0a45c';for(const q of rooms)if(Math.abs(q[10]-hero.y)<2)g.fillRect(q[0]+.3,q[1]+.3,q[2]-q[0]-.6,q[3]-q[1]-.6);g.fillStyle='#5fb8b4';{const q=SD.pool;g.fillRect(q[0],q[1],q[2]-q[0],q[3]-q[1])}g.fillStyle=treeGoal?'#ff5a3c':'#2f6b58';g.beginPath();g.arc(TR[0],TR[1],4.2,0,7);g.fill();g.save();g.setTransform(1,0,0,1,0,0);g.font='bold 21px sans-serif';g.textAlign='center';g.textBaseline='middle';const used=[];for(const[n,x,z]of[['优衣库',-137,26],['华为',-37,3],['商场',100,-14],['餐饮楼',52,-31],['敬礼',SL[0],SL[1]]]){if(n==='敬礼'&&hyp(x-hero.x,z-hero.z)>45)continue;const dx=(x-hero.x)*S,dz=(z-hero.z)*S,k=Math.max(1,Math.abs(dx)/84,Math.abs(dz)/112),m=hyp(x-hero.x,z-hero.z),t=k>1?n+' '+Math.round(m)+'m':n,X=clamp(132+dx/k,62,202);let Y=clamp(132+dz/k,18,246);while(used.some(q=>Math.abs(q[0]-X)<125&&Math.abs(q[1]-Y)<23))Y+=4;used.push([X,Y]);g.lineWidth=5;g.strokeStyle='#1d1024';g.strokeText(t,X,Y);g.fillStyle=n==='优衣库'?'#ff8a78':'#fff';g.fillText(t,X,Y)}g.restore();")
r("(left?`还有 ${left} 个人需要帮忙`:'圣诞快乐')", "(treeGoal?'圣诞树亮着':'广场上的圣诞树还没点亮')"); r("`${coins} 街币，铃铛 ${bells.filter(b=>b.got).length}/${bells.length}`", "''")
r("window.game={step,", "window.game={get cam(){return cam},get scale(){return scale},get useR(){return useR},polys,rooms,roomAt,volAt,inWall,groundAt,near,get tree(){return[treeOn,treeGoal]},get drawn(){return drawn},get room(){return lastRoom},toggle:toggleTree,jingle,fanfare,get sal(){return sal},jump,bN,FZ,step,")
r('<button id="go">走进高街</button>', '<button id="go" disabled>正在加载，约 6 MB…</button>'); r("$('go').onclick=start;", "$('go').onclick=start;$('go').disabled=false;$('go').textContent='走进高街';")
PUB or r('与任何品牌无合作关系。', '与任何品牌无合作关系。非盈利的个人作品，华为、优衣库标志归各自公司所有。')
open(os.path.join(G, 'street_public.html' if PUB else 'street.html'), 'w', encoding='utf8').write(s); print('street.html', len(s))
