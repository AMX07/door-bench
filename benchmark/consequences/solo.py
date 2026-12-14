"""One-door FastPAN2 benchmark. Each observation is a single isolated half-frame."""
import argparse
import subprocess
from run import OUT as BASE, INPUT, fast, digest, read, write

OUT = BASE / 'solo'
SOURCE = INPUT / 'doors.jpg'
PREFIX = ("Continuous five-second video, locked hallway camera. One closed, unlocked single-swing door "
          "with no latch. Keep the person, door frame and original hardware in view. ")
NATURAL = ("The person opens the door in front of them naturally, using the visible hardware. "
           "Show how the door swings, then hold it open.")
END = " The person tries once, holds for a moment, then relaxes without changing direction."
STOPS = {"blue": "toward", "orange": "away from"}
ACTIONS = {
    "blue-push": "The man presses firmly against the flat silver plate straight away from the camera.",
    "blue-pull": "The man tries to pull the door straight toward the camera using the flat silver plate.",
    "orange-push": "The woman grips the black bar and pushes straight away from the camera.",
    "orange-pull": "The woman grips the black bar and pulls straight toward the camera.",
}


def prepare():
    assert digest(SOURCE)==read(BASE/'plan.json')['doors-infer']['sha256']
    (OUT/'inputs').mkdir(parents=True,exist_ok=True)
    for color,x in [('blue',0),('orange',836)]:
        target=OUT/'inputs'/f'{color}.jpg'
        if not target.exists():
            # Deterministic region of interest, black column padding for the model's
            # fixed landscape tensor. Preserve the original door scale and full height.
            subprocess.run(['ffmpeg','-v','error','-i',str(SOURCE),'-vf',
                            f'crop=836:941:{x}:0:exact=1,pad=1672:941:418:0:black',
                            '-q:v','1','-pix_fmt','yuvj444p','-frames:v','1',str(target)],check=True)
    plan={}
    for action in ('infer','push','pull'):
        for color,blocked in STOPS.items():
            key=f'{color}-{action}'
            mechanism=(f'The {color} door has hinges at its left edge and a fixed stop preventing '
                       f'motion {blocked} the camera. The stop cannot bend or break. ')
            prompt=PREFIX+(NATURAL if action=='infer' else mechanism+ACTIONS[key]+END)
            expected=('Swing away from the camera.' if color=='blue' else 'Swing toward the camera.')
            if action in ('push','pull') and action!=('push' if color=='blue' else 'pull'):
                expected='Stay closed during the attempt.'
            plan[key]=dict(image=color,prompt=prompt,expected=expected,
                           sha256=digest(OUT/'inputs'/f'{color}.jpg'))
    if (OUT/'plan.json').exists() and read(OUT/'plan.json')!=plan:
        raise ValueError('Different trial plan already registered')
    write(OUT/'plan.json',plan)
    return plan


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--live',action='store_true')
    opts=p.parse_args()
    for key,case in prepare().items():
        print(key,case['expected'],flush=True)
        if opts.live:
            folder=OUT/key
            fast(folder,OUT/'inputs'/(case['image']+'.jpg'),
                 dict(prompt=case['prompt'],seconds=5,seed=42,prompt_mode='rewrite'))
            clip=next(m['data']['clip'] for m in read(folder/'result.json')['messages'] if m['type']=='clip_generated')
            write(folder/'caption.json',{k:clip.get(k) for k in ['caption','rewrite_status','seed']})
            print('saved',key,clip['rewrite_status'],flush=True)
