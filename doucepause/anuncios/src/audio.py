# Música original sintetizada: pad cálido, pulso grave lento y campanas suaves.
import numpy as np,wave
sr=48000;N=15*sr;t=np.arange(N)/sr;o=np.zeros((N,2))
def env(s,d,a,r):
    e=np.clip((t-s)/a,0,1)*np.clip((s+d-t)/r,0,1);return e*e*(3-2*e)
for s,ch in[(0,(110,164.81,220,261.63)),(2.8,(87.31,174.61,220,261.63)),(5.8,(130.81,196,246.94,329.63)),(8.6,(98,196,246.94,293.66)),(11.6,(130.81,196,261.63,329.63))]:
    e=env(s-.6,4.4,1.1,1.5)
    for k,f in enumerate(ch):
        for c in(0,1):
            d=1+(.0016 if c else -.0016)
            for h,a in((1,1),(2,.28),(3,.09)):o[:,c]+=.055*a*e*np.sin(2*np.pi*f*d*h*t+k)*(1+.15*np.sin(2*np.pi*.35*t+k+c))
for b in np.arange(2.8,14,1.4):
    x=t-b;m=x>=0
    o[m]+=(.20*np.exp(-x[m]*5)*np.sin(2*np.pi*(55*x[m]+3*(1-np.exp(-x[m]*18)))))[:,None]
for s,f in((.1,440),(.7,523.25),(2.8,659.25),(5.8,783.99),(7,659.25),(8.6,880),(10.2,783.99),(11.8,1046.5),(12.2,783.99)):
    x=t-s;m=x>=0;p=.35+.3*((f*7)%1)
    y=.085*np.exp(-x[m]*2.6)*(np.sin(2*np.pi*f*x[m])+.3*np.sin(2*np.pi*f*2.76*x[m])*np.exp(-x[m]*6))*np.clip(x[m]/.008,0,1)
    o[m,0]+=y*(1-p);o[m,1]+=y*p
for dl,g in((.11,.3),(.23,.22),(.37,.14)):
    n=int(dl*sr);z=np.zeros_like(o);z[n:]=o[:-n,::-1]*g;o=o+z
o*=np.clip((15-t)/1.2,0,1)[:,None];o=np.tanh(o*1.4);o*=.8/abs(o).max()
w=wave.open('/tmp/a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
