import numpy as np
L=5.0
def run(N=150, vi=18.0, tau=1.0, T=1.5, v0=33.0, a=1.5, b=2.0, s0=2.0, tap_dv=5.0, tap_dur=2.0, dt=0.05, tmax=400, leader_free=False):
    s_eq=(s0+vi*T)/np.sqrt(1-(vi/v0)**4)
    x=-np.arange(N)*(s_eq+L); v=np.full(N,vi)
    d=max(1,int(round(tau/dt)))
    hx=[x.copy()]*d; hv=[v.copy()]*d
    minv=np.full(N,vi); stopT=np.full(N,np.nan); slowT=np.full(N,np.nan)
    mingap=1e9; X=[];V=[]
    for k in range(int(tmax/dt)):
        t=k*dt
        xo=hx[0] if tau>0 else x; vo=hv[0] if tau>0 else v
        acc=np.zeros(N)
        if 5<t<5+tap_dur: acc[0]=-tap_dv/tap_dur
        elif v[0]<vi: acc[0]=0.7
        gap=xo[:-1]-xo[1:]-L; dv=vo[1:]-vo[:-1]
        sstar=s0+np.maximum(0,vo[1:]*T+vo[1:]*dv/(2*np.sqrt(a*b)))
        acc[1:]=a*(1-(vo[1:]/v0)**4-(sstar/np.maximum(gap,0.1))**2)
        # instinct: if the real current gap is tiny, slam brakes (no delay)
        g_now=x[:-1]-x[1:]-L
        emerg=g_now< (s0+0.3*v[1:])
        acc[1:]=np.where(emerg,-8.0,acc[1:])
        acc=np.clip(acc,-8.0,a)
        v=np.maximum(v+acc*dt,0); x=x+v*dt
        if tau>0: hx=hx[1:]+[x.copy()]; hv=hv[1:]+[v.copy()]
        mingap=min(mingap,np.min(x[:-1]-x[1:]-L))
        minv=np.minimum(minv,v)
        stopT[(v<0.5)&np.isnan(stopT)]=t
        slowT[(v<0.5*vi)&np.isnan(slowT)]=t
        if k%20==0: X.append(x.copy()); V.append(v.copy())
    return dict(minv=minv,stopT=stopT,slowT=slowT,mingap=mingap,s_eq=s_eq,X=np.array(X),V=np.array(V),dtrec=dt*20,vi=vi,x_end=x)
def summarize(r,label):
    mv=r['minv']; st=r['stopT']; idx=np.where(~np.isnan(st))[0]
    out=f"{label}: gap={r['s_eq']:.0f}m stopped={len(idx)} min_gap={r['mingap']:.1f}m"
    if len(idx)>5:
        # wave speed: stop position vs time for stopped cars
        i1,i2=idx[len(idx)//4],idx[3*len(idx)//4]
        # position of car when it stopped
        X=r['X'];k1=int(st[i1]/r['dtrec']);k2=int(st[i2]/r['dtrec'])
        p1=X[k1,i1];p2=X[k2,i2]
        ws=(p2-p1)/(st[i2]-st[i1])*3.6
        out+=f" wave_speed={ws:.1f}km/h first_stop_car={idx[0]} t_first_stop={st[idx[0]]:.0f}s"
    out+=f" minspeed car5={mv[5]*3.6:.0f} car20={mv[20]*3.6:.0f} car100={mv[100]*3.6:.0f}km/h"
    return out
if __name__=='__main__':
    for vi in [18.0]:
      for tau in [0.0,0.5,1.0,1.5]:
        for T in [1.0,1.5,2.0,2.5]:
            r=run(vi=vi,tau=tau,T=T); print(summarize(r,f"v={vi*3.6:.0f} tau={tau} T={T}"))
