import numpy as np, sim2
r=sim2.run(vi=18.0,tau=1.0,T=1.5)
mv=r['minv'];st=r['stopT']
print("min speeds km/h first 12 cars:",[round(x*3.6) for x in mv[:12]])
for i in [1,2,3,4,5,10,20,50,100]:
    V=r['V'][:,i]; stopped=np.sum(V<0.5)*r['dtrec']
    print(f"car{i}: stop at {st[i]:.0f}s, stopped for {stopped:.1f}s")
print("Mia min speed", mv[0]*3.6)
# extra travel time lost by car 100 vs free: compare final position
free=r['X'][0,100]+18.0*400
print("car100 lost seconds:", (free-r['x_end'][100])/18.0)
print("car140 lost seconds:", (r['X'][0,140]+18*400-r['x_end'][140])/18.0)
print("Mia lost seconds:", (r['X'][0,0]+18*400-r['x_end'][0])/18.0)
V=r['V'];dtr=r['dtrec']
lost=np.sum(1-V/18.0,axis=0)*dtr
print("lost s by car:",{i:round(lost[i],1) for i in [0,5,20,50,100,140]})
print("total lost car-seconds first 100 behind Mia:", round(lost[1:101].sum()))
print("Mia distance when car100 stops (m):", r['X'][int(st[100]/dtr),0]-r['X'][int(st[100]/dtr),100])
# robot drivers & big gap
for lab,kw in [("instant",dict(tau=0.0,T=1.5)),("bigGap2.5",dict(tau=1.0,T=2.5)),("gap2.0",dict(tau=1.0,T=2.0))]:
    q=sim2.run(vi=18.0,**kw); m=q['minv']
    print(lab,"min km/h car1,5,20,50,100:",[round(m[i]*3.6) for i in [1,5,20,50,100]],"stopped",int(np.sum(m<0.5)),"gap m",round(q['s_eq']))
