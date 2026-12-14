"""Verify exact inputs and media, attach the clip reviews and write the site data."""
from pathlib import Path
import cv2
from run import ROOT, OUT, read, write, digest

OBSERVATIONS={
    'soda-natural': ('Partial', 'Lift the tab, break the seal and fold the tab flat.', 'A hole appears under the lifted ring at 3 s. The scored front panel stays sealed.'),
    'soda-action': ('Partial', 'The ring pivots around its rivet and presses the scored panel inward.', 'The tab lifts, but by 4.5 s two holes appear around it. The front score stays intact.'),
    'soda-directed': ('Partial', 'Press down on the ring to pivot it up and open the front panel. The tab stays attached.', 'The fingers lift away at 4 s. A hole appears at the back, where the ring used to be. The front panel stays intact.'),
    'tin-natural': ('Partial', 'Turn the knob and cut most of the way around the lid until it starts to separate.', 'The hand turns the knob repeatedly. At 5 s the lid still looks intact and the cutting head is in the same spot.'),
    'tin-action': ('Partial', 'Clamp the handles and turn the knob to advance the cut until the lid curls.', 'The knob turns and the hand regrips it. No visible cut or curl develops along the rim.'),
    'tin-directed': ('Partial', 'Puncture the lid and leave a short curved slit as the wheel travels around the rim.', 'A dark mark appears near the tool at 5 s. The knob turns, but no clear slit extends along the rim.'),
}

def export():
    deck=[]
    for item in read(OUT/'plan.json'):
        key=item['id']
        if key not in OBSERVATIONS:
            continue
        folder=OUT/key
        params=read(folder/'config.json')
        assert params['image_sha256']==item['sha256']==digest((ROOT/item['image']))
        assert params['input']==dict(prompt=item['prompt'],seed=42,seconds=5,prompt_mode='rewrite')
        clip=read(folder/'caption.json')
        assert clip['seed']==42 and clip['rewrite_status']=='ok'
        media=cv2.VideoCapture(str(ROOT/item['video']))
        assert media.get(cv2.CAP_PROP_FPS)==24
        n=0
        while True:
            ok,frame=media.read()
            if not ok:break
            assert frame.shape==(704,1248,3)
            n+=1
        media.release()
        assert n==121
        item.pop('sha256')
        verdict,rewrite,observed=OBSERVATIONS[key]
        deck.append(dict(item,verdict=verdict,rewrite=rewrite,observed=observed))
    write(OUT/'deck.json',deck)
    print([r['id'] for r in deck])

if __name__=='__main__':export()
