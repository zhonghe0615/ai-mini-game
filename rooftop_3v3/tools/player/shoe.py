# basketball shoe as a distance-like field, meshed with marching cubes
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter1d as g1
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def make(foot,leg):
    p=foot[foot[:,0]>0];z0,z1=p[:,2].min()-.012,p[:,2].max()+.012;zs=np.linspace(z0,z1,60);L=[];R=[]
    for z in zs:
        q=p[(abs(p[:,2]-np.clip(z,z0+.02,z1-.035))<.010)&(p[:,1]<.07)];L.append(q[:,0].min());R.append(q[:,0].max())
    L,R=g1(np.array(L),4),g1(np.array(R),4);m=(L+R)/2;h=np.maximum((R-L)/2,np.interp(zs,[z0,.0,.06],[.037,.037,.040]));L,R=m-h,m+h;k=ss(.075,.0,zs);L=np.minimum(L,L*(1-k)+(.121-.043)*k);R=np.maximum(R,R*(1-k)+(.121+.043)*k);print('foot',p.min(0).round(3),p.max(0).round(3),'w',(R-L).max().round(3))
    s=.0035;x=np.arange(p[:,0].min()-.04,p[:,0].max()+.045,s);y=np.arange(-.012,.185,s);z=np.arange(z0-.03,z1+.03,s);X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
    c=np.interp(Z,zs,(L+R)/2);w=np.interp(Z,zs,(R-L)/2)
    def plan(e): # signed distance to the footprint, rounded toe and heel
        zc=np.clip(Z,z0+.040,z1-.052);k=np.where(Z>zc,.052,.040);dz=(Z-zc)/k;ww=w+e
        d=np.sqrt(((X-c)/ww)**2+(np.sign(dz)*np.maximum(abs(dz),0)*k/(k+e))**2);return (d-1)*np.minimum(ww,.045)
    spring=.014*ss(z1-.09,z1,Z)**1.5+.004*ss(z0+.03,z0,Z)
    top=np.interp(Z,[z0,-.06,.0,.03,.07,.11,.15,z1],[.112,.120,.122,.112,.090,.070,.058,.046])+spring
    side=np.clip((Y-.02)/(top-.02),0,1.6);u=plan(.004)
    up=np.maximum(u+.018*side**2.2+.030*ss(.55,1.,side)*0,(Y-top)*.8);up=smin(up,up+.004,.01)
    # rounded upper: narrow towards the top
    uu=np.sqrt(np.maximum((plan(.004)/np.minimum(w+.004,.045)+1),0)**2.4+np.clip((Y-.015)/(top-.015),0,3)**2.6)-1;up=uu*.036
    q=leg[leg[:,0]>0];S=[]
    for h in(.10,.125,.15):
        a=q[abs(q[:,1]-h)<.008];lo,hi=a.min(0),a.max(0);S.append([(lo[0]+hi[0])/2,(lo[2]+hi[2])/2,(hi[0]-lo[0])/2,(hi[2]-lo[2])/2])
    S=np.array(S);print('ankle',S.round(3));ip=lambda k:np.interp(Y,[.10,.125,.15],S[:,k])
    def tube(e,ez):
        cx,cz,rx,rz=ip(0),ip(1),ip(2)+e,ip(3)+ez;return (np.sqrt((abs(X-cx)/rx)**2.3+(abs(Z-cz)/rz)**2.3)-1)*np.minimum(rx,rz)
    cz=ip(1);rim=.146-.009*np.cos((Z-cz)/.055*3.1)+.004*ss(.0,.04,Z-cz) # higher at the heel tab and the tongue
    col=np.maximum(tube(.0125,.014),np.maximum(Y-rim,.055-Y));f=smin(up,col,.030)
    pit=np.maximum(tube(.0045,.005),.112-Y);f=np.maximum(f,-pit)
    f=np.maximum(f,.02+spring-Y)
    waist=.006*np.exp(-((Z-.02)/.035)**2);sole=np.maximum(plan(.0085)+waist,np.maximum(spring-Y,Y-(.034+spring*1.1+.006*ss(-.02,-.09,Z))))
    groove=np.maximum(sole+.0,-(abs(Y-spring-.014)-.0012));sole=np.maximum(sole,-np.maximum(abs(Y-spring-.013)-.0016,-(sole+.0035)))
    f=np.minimum(f,sole);from scipy.ndimage import gaussian_filter;f=gaussian_filter(f,.7)
    v,t,_,_=marching_cubes(f,0);v=v*s+[x[0],y[0],z[0]];v[:,1]-=v[:,1].min();t=t[:,::-1] if 0 else t
    # weights: toes bend at the ball of the foot
    b=ss(.055,.115,v[:,2])*ss(.11,.07,v[:,1]);W=np.zeros((len(v),23));W[:,11]=1-b;W[:,21]=b
    v2=v*[-1,1,1];W2=np.zeros_like(W);W2[:,14]=W[:,11];W2[:,22]=W[:,21]
    return dict(shoe_v=np.concatenate([v,v2]),shoe_f=np.concatenate([t,t[:,::-1]+len(v)]),shoe_w=np.concatenate([W,W2]))
