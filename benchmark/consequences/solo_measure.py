"""Inspect upper panel motion above the actor, independent of the rewrite."""
import cv2
import numpy as np
from solo import OUT, read, write

RANGES = {'blue': ((85,62,30),(117,255,255)), 'orange': ((3,120,80),(22,255,255))}


def measure(key):
    folder=OUT/key
    video=cv2.VideoCapture(str(folder/'output.mp4'))
    assert video.get(cv2.CAP_PROP_FPS)==24
    bounds=RANGES[key.split('-')[0]]
    data=[]
    while True:
        ok,frame=video.read()
        if not ok:
            break
        assert frame.shape[:2]==(704,1248)
        mask=cv2.inRange(cv2.cvtColor(frame[:96],cv2.COLOR_BGR2HSV),*bounds)
        mask[:,:315]=mask[:,932:]=0
        # Use the widest contiguous group of colored columns. Edge-on
        # panels may drop below the minimum width; leave those missing.
        xs=np.flatnonzero(np.sum(mask[50:92]>0,axis=0)>18)
        row={'frame':len(data),'seconds':round(len(data)/24,3)}
        if xs.size:
            group=max(np.split(xs,np.flatnonzero(np.diff(xs)>3)+1),key=len)
            if len(group)>=9:
                y=np.argmax(mask[:,group]>0,axis=0)
                n=max(3,len(y)//8)
                row.update(left=int(group[0]),right=int(group[-1]),
                           top_left=int(np.median(y[:n])),top_right=int(np.median(y[-n:])))
        data.append(row)
    video.release()
    assert len(data)==121
    write(folder/'pixels.json',data)
    print(key,'(left, right, top left, top right)', [tuple(row.get(k) for k in ('left','right','top_left','top_right')) for row in data[::12]])


if __name__=='__main__':
    for key in read(OUT/'plan.json'):
        if (OUT/key/'output.mp4').exists():
            measure(key)
