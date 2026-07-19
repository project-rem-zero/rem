#!/usr/bin/env python3
"""License-free generated physics: driven damped-harmonic-oscillator model of a
Live2D pendulum/jiggle output (spring-damper). Sweep stiffness(omega) x damping(zeta)
to find the NATURAL / BOUNCY / GLITCHY numeric envelope, at the physics frame rate.
This is an APPROXIMATION of Cubism's internal solver (honest), but the spring-damper
is exactly the model the bouncy-vs-glitchy literature (jiggle/spring-bone) describes.
"""
import numpy as np

def simulate(drive, fps, omega, zeta, substeps=1):
    """Semi-implicit (symplectic) Euler on x''=-2*zeta*omega*x' - omega^2 (x-drive).
    Returns x(t) sampled at fps. substeps>1 = finer integration within each frame."""
    dt=1.0/(fps*substeps)
    n=len(drive)
    out=np.empty(n); x=drive[0]; v=0.0
    # upsample drive linearly across substeps
    for i in range(n):
        d0=drive[i]; d1=drive[min(i+1,n-1)]
        for s in range(substeps):
            dd=d0+(d1-d0)*(s/substeps)
            a=-2*zeta*omega*v - omega*omega*(x-dd)
            v+=a*dt; x+=v*dt
        out[i]=x
    return out

def metrics(x, drive, fps):
    """bounce-quality scorecard for a STEP response region."""
    final=drive[-1]
    span=abs(drive[-1]-drive[0]) or 1.0
    # overshoot
    over=(np.max(x)-final)/span if final>=drive[0] else (final-np.min(x))/span
    over=max(over,0.0)
    # ringing: count local maxima after the first peak
    dx=np.diff(x); sign=np.sign(dx); flips=np.sum(np.abs(np.diff(sign))>1)/2
    # settle time: last time |x-final|>2% span
    err=np.abs(x-final)/span
    idx=np.where(err>0.02)[0]
    settle=(idx[-1]/fps) if len(idx) else 0.0
    # buzz: high-freq jerk rms in last 30% (steady state)
    tail=x[int(len(x)*0.7):]
    jerk=np.diff(tail,3)*(fps**3) if len(tail)>3 else np.array([0.0])
    buzz=float(np.sqrt(np.mean(jerk**2)))
    explode=float(np.max(np.abs(x))/span)
    return dict(overshoot=round(float(over),3), peaks=int(flips), settle_s=round(float(settle),3),
                buzz=round(buzz,1), explode=round(explode,2), maxabs=round(float(np.max(np.abs(x))),3))

if __name__=="__main__":
    fps=30.0; T=4.0; n=int(T*fps)
    # step input at t=0.3s from 0 to 1
    drive=np.zeros(n); drive[int(0.3*fps):]=1.0
    print(f"# step response sweep @ {fps}fps (dt={1/fps:.4f}s).  omega in rad/s, zeta=damping ratio")
    print(f"{'omega':>6} {'fn_Hz':>6} {'zeta':>5} | {'over%':>6} {'peaks':>5} {'settle':>6} {'buzz':>9} {'explode':>7}  verdict")
    for omega in [3,6,10,15,20,30,45,60]:
        for zeta in [0.1,0.2,0.35,0.5,0.7,1.0]:
            x=simulate(drive,fps,omega,zeta,substeps=1)
            m=metrics(x,drive,fps)
            fn=omega/(2*np.pi)
            # classify
            if m["explode"]>5 or not np.isfinite(m["maxabs"]): verd="GLITCH:diverge"
            elif m["buzz"]>2000: verd="GLITCH:buzz"
            elif m["overshoot"]>0.6 or m["peaks"]>=6: verd="bouncy-cartoon"
            elif 0.05<=m["overshoot"]<=0.6: verd="BOUNCY-ok"
            elif m["overshoot"]<0.05 and m["settle_s"]<1.5: verd="NATURAL"
            else: verd="sluggish"
            print(f"{omega:6.0f} {fn:6.2f} {zeta:5.2f} | {m['overshoot']*100:6.1f} {m['peaks']:5d} {m['settle_s']:6.2f} {m['buzz']:9.1f} {m['explode']:7.2f}  {verd}")
