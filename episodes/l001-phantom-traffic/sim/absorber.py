import numpy as np
def run(leo=None, vcmd=15.0, Tleo=3.0, N=150, vi=18.0):
    L=5.0;dt=0.05;tau=1.0;a=1.5;b=2.0;s0=2.0;v0=33.0
    T=np.full(N,1.5)
    if leo is not None: T[leo]=Tleo
    s_eq=(s0+vi*T)/np.sqrt(1-(vi/v0)**4)
    x=-np.concatenate([[0],np.cumsum(s_eq[1:]+L)]); v=np.full(N,vi)
    d=int(round(tau/dt)); hx=[x.copy()]*d; hv=[v.copy()]*d; minv=np.full(N,vi); mg=1e9
    for k in range(int(400/dt)):
        t=k*dt; xo=hx[0]; vo=hv[0]; acc=np.zeros(N)
        if 5<t<7: acc[0]=-2.5
        elif v[0]<vi: acc[0]=0.7
        gap=xo[:-1]-xo[1:]-L; dv=vo[1:]-vo[:-1]
        sstar=s0+np.maximum(0,vo[1:]*T[1:]+vo[1:]*dv/(2*np.sqrt(a*b)))
        acc[1:]=a*(1-(vo[1:]/v0)**4-(sstar/np.maximum(gap,0.1))**2)
        g=x[:-1]-x[1:]-L
        if leo is not None and t>5:
            # Leo: sees live, holds a steady speed slightly below average, only slows if gap gets short
            gl=g[leo-1]; target=min(vcmd, max(0,(gl-s0)/1.2))
            acc[leo]=np.clip(0.8*(target-v[leo]),-3,1.0)
        acc[1:]=np.where(g<s0+0.3*v[1:],-8,acc[1:]); acc=np.clip(acc,-8,a)
        v=np.maximum(v+acc*dt,0); x=x+v*dt; hx=hx[1:]+[x.copy()]; hv=hv[1:]+[v.copy()]
        minv=np.minimum(minv,v); mg=min(mg,g.min())
    return minv,mg,s_eq
for leo,vc,Tl in [(None,0,0),(10,15,3.0),(10,14,3.0),(10,15,4.0),(10,13,4.0)]:
    m,mg,se=run(leo,vc,Tl)
    print(leo,vc,Tl,"min km/h 5,9,10,11,20,50,100:",[round(m[i]*3.6) for i in [5,9,10,11,20,50,100]],"stopped",int(np.sum(m<0.5)),"stopped_behind_leo",int(np.sum(m[11:]<0.5)) if leo else '-',"mingap",round(mg,1),"leo gap",round(se[10]) if leo else '')
