"""Two single-door cases at three cue levels. Calls Reactor only with --live."""
from pathlib import Path
import sys, argparse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'benchmark'))
from providers import fast, read, digest
from providers import write
import reactor_pacer

OUT=ROOT/'runs/door_variants'
BASE="One continuous five-second realistic shot from the fixed camera. Keep the whole door, frame and person in view. "
SCENES={
    'exit': ('Exit push bar','Open away from the camera on the left hinges.',
             'The man opens the red door naturally using its hardware.',
             'The man presses the silver horizontal bar with his right palm and keeps pushing forward. The door is unlocked and hinged on the left.',
             ' The red door swings away from the camera on its fixed left hinges. Its right edge recedes into the space beyond, revealing an open passage on the right. He holds the door open.'),
    'wood': ('Ajar oak door','Swing shut on the left hinges and stay closed.',
             'The woman closes the wooden door naturally.',
             'The woman presses her palm against the wooden door near its brass knob and pushes steadily away from the camera. The partially open door is hinged on the left.',
             ' The door rotates shut on its fixed left hinges. The right edge moves right until it sits flush against the jamb, completely hiding the blue bedroom. The door stays closed.')
}

def prepare():
    plan=[]
    for scene,(title,target,natural,action,result) in SCENES.items():
        path=OUT/'inputs'/(scene+'.jpg')
        if not path.exists():
            with Image.open(path.with_suffix('.png')) as img:
                img.convert('RGB').save(path,quality=96,subsampling=0)
        for level,desc in [('Natural',natural),('Action',action),('Directed',action+result)]:
            key=scene+'-'+level.lower()
            plan.append(dict(id=key,title=title,level=level,target=target,prompt=BASE+desc,
                             video=(OUT/key/'output.mp4').relative_to(ROOT).as_posix(),image=path.relative_to(ROOT).as_posix(),image_sha256=digest(path)))
    if (OUT/'plan.json').exists() and read(OUT/'plan.json')!=plan:
        raise ValueError('Changed plan or reference')
    write(OUT/'plan.json',plan)
    return plan

def live(case):
    folder=OUT/case['id']
    fast(folder,(ROOT/case['image']),dict(prompt=case['prompt'],seed=42,seconds=5,prompt_mode='rewrite'))
    clip=next(m['data']['clip'] for m in read(folder/'result.json')['messages'] if m['type']=='clip_generated')
    write(folder/'caption.json',{k:clip.get(k) for k in ('rewrite_status','caption','seed')})
    print('Ready',case['id'],clip.get('rewrite_status'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--live',action='store_true')
    args=p.parse_args()
    plan=prepare()
    if args.live:
        reactor_pacer.install()
        with ThreadPoolExecutor(max_workers=2) as executor:
            list(executor.map(live,plan))
