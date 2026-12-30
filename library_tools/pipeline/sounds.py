# Every sound of Kawakib is made here from numbers, so there is no licence to follow.
import numpy as np, wave, os
from scipy.signal import butter, sosfilt, fftconvolve
R=32000; rng=np.random.default_rng(7); OUT='/home/user/world/sounds/'
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(R/2),b/(R/2)],'band',output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a/(R/2),output='sos'),x)
def save(n,x,peak=.8,ch=None):
    x=np.asarray(x,float); x=x/np.abs(x).max()*peak
    if x.ndim==1: x=x[:,None]
    w=wave.open(OUT+n+'.wav','wb'); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def loop(x,f=1.5):          # end melts into the start
    k=int(f*R); r=np.linspace(0,1,k); r=r[:,None] if x.ndim>1 else r
    y=x[:-k].copy(); y[:k]=x[:k]*np.sqrt(r)+x[-k:]*np.sqrt(1-r); return y
def slow(n,hz): 
    t=np.arange(n)/R; return sum(np.sin(2*np.pi*hz*f*t+rng.uniform(0,6.28))/i for i,f in enumerate((1,1.7,2.9),1))/1.8
def wind(sec,lo,hi):
    n=int(sec*R); out=[]
    for c in range(2):
        a=bp(rng.standard_normal(n),lo,hi); b=bp(rng.standard_normal(n),hi,hi*3.2)*.28
        g=.55+.45*slow(n,.09); out.append(a*g+b*g**2)
    return np.stack(out,1)
save('wind',loop(wind(13.5,90,420)),.5)
save('wind_dry',loop(wind(13.5,160,620)),.5)
# birds: short whistles that slide, each with its own habit, far away in a little room
def birds(sec):
    n=int(sec*R); m=np.zeros((n,2)); 
    for b in range(5):
        f0=rng.uniform(2300,4600); pan=rng.uniform(.15,.85); vol=rng.uniform(.25,1); t=rng.uniform(.3,3)
        pat=[(rng.uniform(.05,.14),rng.uniform(-.25,.3),rng.uniform(.9,1.25)) for _ in range(rng.integers(2,6))]
        while t<sec-2:
            u=t
            for d,s,k in pat:
                q=np.arange(int(d*R))/R; f=f0*k*(1+s*q/d+.02*np.sin(2*np.pi*38*q)); x=np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*q/d)**1.5*vol
                i=int(u*R); m[i:i+len(x),0]+=x*(1-pan); m[i:i+len(x),1]+=x*pan; u+=d+rng.uniform(.02,.06)
            t=u+rng.uniform(1.8,6.5)
    ir=rng.standard_normal((int(.7*R),2))*np.exp(-np.arange(int(.7*R))/R*7)[:,None]
    wet=np.stack([fftconvolve(m[:,c],ir[:,c])[:n] for c in range(2)],1); return m+wet/np.abs(wet).max()*.35
save('birds',loop(birds(25.5)),.45)
def night(sec):
    n=int(sec*R); t=np.arange(n)/R; m=np.zeros((n,2))
    for b in range(5):
        f=rng.uniform(3600,4700); r=rng.uniform(13,21); p=rng.uniform(.9,1.6); pan=rng.uniform(.1,.9)
        g=np.clip(np.sin(2*np.pi*r*t),0,1)**1.4*(np.sin(2*np.pi*t/p+rng.uniform(0,6))>-.15); g=lp(g,220)
        x=np.sin(2*np.pi*f*t)*g*rng.uniform(.3,1); m[:,0]+=x*(1-pan); m[:,1]+=x*pan
    return m
save('night',loop(night(13.5)),.28)
def pad(sec,notes):
    n=int(sec*R); t=np.arange(n)/R; m=np.zeros((n,2))
    for i,f in enumerate(notes):
        for d in (-.35,.4):
            ph=rng.uniform(0,6); x=(np.sin(2*np.pi*(f+d)*t+ph)+.25*np.sin(4*np.pi*(f+d)*t))*(.6+.4*np.sin(2*np.pi*t/(sec/(2+i%3))+i))
            m[:,0]+=x*(.5+.3*np.sin(i)); m[:,1]+=x*(.5-.3*np.sin(i))
    return lp(m.T,900).T
save('space',loop(pad(17.5,[65.4,98,130.8,164.8,196,293.7]),2.5),.5)
env=lambda n,a,d:np.minimum(1,np.arange(n)/R/a)*np.exp(-np.arange(n)/R/d)
for i in range(4):
    n=int(.16*R); x=bp(rng.standard_normal(n),700,5200)*env(n,.012,.028)*(.6+.4*np.abs(lp(rng.standard_normal(n),90)*8))+lp(rng.standard_normal(n),170)*env(n,.004,.022)*2.2; save(f'step_grass_{i}',x,.6)
    n=int(.13*R); x=bp(rng.standard_normal(n),350,2600)*env(n,.0015,.014)+lp(rng.standard_normal(n),240)*env(n,.002,.02)*2.4; save(f'step_stone_{i}',x,.6)
n=int(.3*R); save('land',lp(rng.standard_normal(n),260)*env(n,.003,.05)*3+bp(rng.standard_normal(n),500,3000)*env(n,.004,.04),.8)
n=int(.06*R); t=np.arange(n)/R; save('tap',np.sin(2*np.pi*1150*t)*env(n,.001,.009),.35)
n=int(.7*R); t=np.arange(n)/R; bell=lambda f,s:np.where(t>=s,np.sin(2*np.pi*f*(t-s))*np.exp(-np.clip(t-s,0,9)/.16)+.3*np.sin(2*np.pi*f*2.76*(t-s))*np.exp(-np.clip(t-s,0,9)/.05),0)
save('pick',bell(659.3,0)+bell(987.8,.09),.45); save('unpick',bell(659.3,0)+bell(493.9,.09),.35)
n=int(1.6*R); t=np.arange(n)/R; x=rng.standard_normal(n); y=np.zeros(n); k=int(.05*R)
for j in range(0,n-2*k,k):
    f=200*2**(4.2*np.sin(np.pi*j/n)); seg=bp(x[j:j+2*k],f,f*1.8,1)*np.hanning(2*k); y[j:j+2*k]+=seg
save('fly',y*np.sin(np.pi*t/1.6)**1.3,.6)
print(sorted(os.listdir(OUT)), sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))/1e6)
