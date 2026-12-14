"""Pixel diagnostics; the physical verdicts are visual reviews, not depth estimates."""
import cv2
import numpy as np
from run import OUT, CASES, write


def measure(key):
    path=OUT/key
    video=cv2.VideoCapture(str(path/'output.mp4'))
    assert video.get(cv2.CAP_PROP_FPS)==24
    data=[]
    while True:
        ok, frame=video.read()
        if not ok:
            break
        assert frame.shape[:2]==(704,1248)
        i=len(data)
        hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
        row=dict(frame=i,seconds=round(i/24,3))
        if key.startswith("doors"):
            # Use the strip below the lintel, above both actors, to follow the panels.
            for name,lo,hi in [('blue',(85,62,30),(117,255,255)),('orange',(3,120,80),(22,255,255))]:
                mask=cv2.inRange(hsv[40:83],lo,hi)
                x=np.flatnonzero((mask>0).mean(axis=0)>.55)
                x=x[(x>75)&(x<590)] if name=='blue' else x[(x>650)&(x<1170)]
                if len(x):
                    row[name]=[int(x.min()),int(x.max())]
        else:
            mask=cv2.inRange(hsv,(18,105,80),(39,255,255))
            mask[:110]=0
            mask[555:]=0
            _,_,stats,_=cv2.connectedComponentsWithStats(mask)
            row['yellow']=max(stats[1:].tolist(),key=lambda x:x[-1],default=[0]*5)
            # Crosswalk stripes have a light low-saturation surface and span the central lane.
            stripes=cv2.inRange(hsv[320:550,300:880],(0,0,150),(179,60,255))
            y=np.flatnonzero((stripes>0).mean(axis=1)>.32)
            if len(y):
                row['stripe_range']=[320+int(y.min()),320+int(y.max())]
        data.append(row)
    video.release()
    assert len(data)==121
    write(path/'pixels.json',data)
    print(key,[(r.get('blue'),r.get('orange')) if key.startswith('doors') else (r.get('stripe_range'),r['yellow']) for r in data[::12]])


if __name__=='__main__':
    for key in CASES:
        if (OUT/key/'output.mp4').exists():
            measure(key)
