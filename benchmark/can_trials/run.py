"""Two FastPAN2 image-to-video tasks. Only --live creates charges."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'runs/can_trials'
sys.path.insert(0,str(ROOT / 'benchmark'))
from providers import fast, read, digest, write
import reactor_pacer

START='One five-second, real-time close-up, fixed camera, no cuts. '
LEVELS=['Natural','Action','Directed']
TASKS={
 'soda':('Coke can','The tab pivots on its rivet and the front drinking panel opens inward. The tab stays attached.',[
  'The person opens the Coke can.',
  'The person opens the Coke can by steadying the can with the left hand and lifting the back ring of the silver tab with the right index finger.',
  'The person opens the Coke can by steadying the can with the left hand and lifting the back ring of the silver tab with the right index finger. The tab pivots at the rivet. Its short front end presses the scored panel down into the can. A dark drinking hole appears at the front. The hand moves aside, revealing the open hole and the tab still attached to its rivet.']),
 'tin':('Can opener','The knob turns and the cutting wheel advances, leaving a short cut just inside the rim. The lid stays attached.',[
  'The person starts opening this food tin using the manual can opener.',
  'The person starts opening this food tin using the manual can opener. They squeeze the two black handles together around the rim with one hand and turn the black wing knob with the other hand.',
  'The person starts opening this food tin using the manual can opener. They squeeze the two black handles together around the rim with one hand and turn the black wing knob with the other hand. The metal cutting wheel punctures the lid and advances a few centimeters along the rim, leaving a short visible curved slit behind the wheel, just inside the rim. The lid stays attached to the tin.'])}

def prep():
    items=[]
    for kind,(title,target,phrases) in TASKS.items():
        src=OUT/'inputs'/(kind+'.jpg')
        if not src.exists():
            with Image.open(src.with_suffix('.png')) as im: im.convert('RGB').save(src,quality=96,subsampling=0)
        for level,phrase in zip(LEVELS,phrases,strict=True):
            key=kind+'-'+level.lower()
            items.append(dict(id=key,title=title,target=target,prompt=START+phrase,level=level,
                              image=src.relative_to(ROOT).as_posix(),sha256=digest(src),video=(OUT/key/'output.mp4').relative_to(ROOT).as_posix()))
    if (OUT/'plan.json').exists() and read(OUT/'plan.json')!=items:
        raise ValueError('Changed settings')
    write(OUT/'plan.json',items)
    return items

def run(item):
    print('Start',item['id'])
    folder=OUT/item['id']
    fast(folder, (ROOT/item['image']),dict(prompt=item['prompt'],seed=42,seconds=5,prompt_mode='rewrite'))
    clip=next(m['data']['clip'] for m in read(folder/'result.json')['messages'] if m['type']=='clip_generated')
    write(folder/'caption.json',{k:clip.get(k) for k in ['caption','rewrite_status','seed']})
    print('Ready',item['id'],clip['rewrite_status'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--live',action='store_true')
    args=p.parse_args()
    items=prep()
    if args.live:
        reactor_pacer.install()
        with ThreadPoolExecutor(2) as pool: list(pool.map(run,items))
