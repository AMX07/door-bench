"""Combine the surviving per-video observations with verified inputs."""
from run import ROOT, OUT, read, write, digest
import cv2

notes=read(OUT/'notes.json')
cases=[]
for p in read(OUT/'plan.json'):
    key=p['id']
    if key not in notes:
        continue
    folder=OUT/key
    assert p.pop('image_sha256')==digest((ROOT/p['image']))
    job=read(folder/'config.json')
    assert job['input']==dict(prompt=p['prompt'],seconds=5,seed=42,prompt_mode='rewrite')
    caption=read(folder/'caption.json')
    assert caption['seed']==42 and caption['rewrite_status']=='ok'
    video=cv2.VideoCapture(str(ROOT/p['video']))
    assert video.get(cv2.CAP_PROP_FPS)==24 and video.get(cv2.CAP_PROP_FRAME_COUNT)==121
    frames=0
    while True:
        ok,frame=video.read()
        if not ok:
            break
        assert frame.shape[:2]==(704,1248)
        frames+=1
    video.release()
    assert frames==121
    rewrite,observed,verdict=notes[key]
    assert verdict in {'Pass','Partial','Miss'}
    cases.append(dict(**p,rewrite=rewrite,observed=observed,verdict=verdict))
assert len(cases)==len(notes)
write(OUT/'deck.json',cases)
print([(c['id'],c['verdict']) for c in cases])
