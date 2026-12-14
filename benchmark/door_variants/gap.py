"""Measure the visible bedroom width on the fixed-camera oak-door task."""
import cv2
import numpy as np
from run import OUT, write
for folder in sorted(OUT.glob('wood-*')):
    if not (folder/'output.mp4').exists():
        continue
    v=cv2.VideoCapture(str(folder/'output.mp4'))
    gaps=[]
    while True:
        ok,f=v.read()
        if not ok:
            break
        # Sample upper band of the blue bedroom compared with warm wood.
        band=f[76:103,390:795].astype(float)
        width=int(np.median((band[:,:,0]>band[:,:,2]-15).sum(axis=1)))
        gaps.append(width)
    v.release()
    write(folder/'gap.json',dict(frames=len(gaps),description='Neutral or blue pixel width at rows 76 to 102 of a 1248 pixel image, median across rows.',widths=gaps))
    print(folder.name,gaps[::12])
