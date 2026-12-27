"""Differential impedance of an edge-coupled outer-layer pair, 2D finite difference (run with /usr/bin/python3).
Odd mode: electric wall between the traces. Assumed JLC04161H-3313 build: 0.0994 mm prepreg, Er 4.1, 35 um copper, 15 um mask Er 3.8.
g = gap to a ground pour beside the pair (None: no pour)."""
import numpy as np,sys
def zdiff(w,s,h=.0994,er=4.1,t=.035,m=.015,em=3.8,d=.005,g=None):
    W=int(round((s/2+w+1.0)/d));H=int(round((h+t+.7)/d));x=(np.arange(W)+.5)*d;y=(np.arange(H)+.5)*d
    X,Y=np.meshgrid(x,y);e=np.where(Y<h,er,1.)
    tr=(Y>h)&(Y<h+t)&(X>s/2)&(X<s/2+w)
    gp=(Y>h)&(Y<h+t)&(X>s/2+w+g) if g else np.zeros_like(tr)
    mask=((Y>h)&(Y<h+m))|((Y>h)&(Y<h+t+m)&(X>s/2-m)&(X<s/2+w+m));e=np.where(mask&(Y>h),em,e)
    def cap(e):
        v=tr*1.;P=np.pad(e,1,mode='edge')
        aR=2*e*P[1:-1,2:]/(e+P[1:-1,2:]);aL=2*e*P[1:-1,:-2]/(e+P[1:-1,:-2]);aU=2*e*P[2:,1:-1]/(e+P[2:,1:-1]);aD=2*e*P[:-2,1:-1]/(e+P[:-2,1:-1])
        aL[:,0]=2*e[:,0];aD[0]=2*e[0];aR[:,-1]=0;aU[-1]=0;S=aR+aL+aU+aD   # x=0 and y=0 are 0 V walls half a cell away
        i,j=np.indices(e.shape);red=((i+j)%2==0)&~tr&~gp;blk=((i+j)%2==1)&~tr&~gp;om=1.985
        for k in range(4000):
            for c in (red,blk):
                q=np.zeros((H+2,W+2));q[1:-1,1:-1]=v
                n=(aR*q[1:-1,2:]+aL*q[1:-1,:-2]+aU*q[2:,1:-1]+aD*q[:-2,1:-1])/S;dv=n-v;v[c]+=om*dv[c]
            if k%50==0 and abs(dv[c]).max()<1e-6:break
        q=np.zeros((H+2,W+2));q[1:-1,1:-1]=v
        return 8.854e-12*np.sum(tr*(S*v-(aR*q[1:-1,2:]+aL*q[1:-1,:-2]+aU*q[2:,1:-1]+aD*q[:-2,1:-1])))
    C=cap(e);C0=cap(np.ones_like(e));return 2/(2.998e8*np.sqrt(C*C0))
if __name__=='__main__':
    for w,s in ((.12,.15),(.14,.15),(.16,.15),(.16,.2),(.18,.2),(.15,.15)):print(f'width {w} gap {s}: {zdiff(w,s):.1f} ohm, with ground pour 0.2 mm beside it {zdiff(w,s,g=.2):.1f} ohm')
