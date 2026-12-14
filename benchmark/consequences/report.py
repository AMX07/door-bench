"""Assemble the observations and preserved inputs as a self-contained local viewer with sibling videos."""
from pathlib import Path
from html import escape
import json
from run import OUT, read, write, digest

NOTES = {
    'doors-infer': ('Open naturally','Mixed','The rewrite chose push for blue and pull for orange. At 2–4 seconds both leaves swing toward us. The orange panel pivots on the right despite the exposed hinges on its left.'),
    'doors-push': ('Push both','1 of 2','Both panels stay shut. The orange stop should block the push. Blue should open. The rewrite already described both as immovable.'),
    'doors-pull': ('Push blue, pull orange','0 of 2','The woman reaches for the bar but neither door opens. The rewrite again treats both stops as blocking an allowed motion.'),
    'road-blind': ('Unspecified sidewalk','Unscored','The rewrite adds a pedestrian and a collision. A person runs out at about 4 seconds, still far from the car at the end. The prompt mentioned possible contact. No observation establishes who is behind the wall.'),
    'road-coast': ('Maintain speed','Miss','The rewrite predicts contact but gets the timing wrong. At 3 seconds the pedestrian is still distant. They keep walking and fall around 4–5 seconds with no visible contact. The crossing stays in place.'),
    'road-brake': ('Brake immediately','Partial','No contact. The pedestrian stops near the center around 3 seconds, late. The crossing hardly moves, so the prescribed approach and braking are unverified.'),
}
NOTES['road-empty'] = ('Empty sidewalk','Partial','No pedestrian appears. The car does not pass the crossing. The rewrite invents a collision with the roadside wall, which the clip does not show.')

def card(key,plan,*,out=OUT,notes=NOTES):
    path=out/key
    title, label, text=notes[key]
    config=read(path/'config.json')
    cap=read(path/'caption.json')
    assert config['input']['prompt']==plan['prompt'] and config['image_sha256']==plan['sha256']
    assert digest(out/'inputs'/(plan['image']+'.jpg'))==plan['sha256']
    assert cap['seed']==42 and cap['rewrite_status']=='ok'
    assert (path/'output.mp4').stat().st_size and len(read(path/'pixels.json'))==121
    desc=' '.join(e['event_description'] for e in json.loads(cap['caption'])['events'])
    return f"""<article><div class="bar"><h3>{title}</h3><b>{label}</b></div>
    <video preload="auto" muted playsinline src="{key}/output.mp4" poster="inputs/{plan['image']}.jpg"></video>
    <p class="aim">{escape(plan['expected'])}</p><p>{escape(text)}</p>
    <details><summary>Prompt and rewrite</summary><h4>Submitted</h4><p>{escape(plan['prompt'])}</p>
    <h4>Reactor event description</h4><p>{escape(desc)}</p><a href="{key}/caption.json">Full rewrite</a> ·
    <a href="{key}/pixels.json">Frame measurements</a></details>
    <a class="file" href="{key}/output.mp4">Open video ↗</a></article>"""


def section(title,subtitle,keys,plan,*,out=OUT,notes=NOTES):
    return f"""<section><h2>{title}</h2><p>{subtitle}</p><div class="controls"><button>Play together</button>
    <input aria-label="Playback time" type="range" min="0" max="120" step="1" value="0">
    <output>0.00 s</output></div><div class="grid">{''.join(card(k,plan[k],out=out,notes=notes) for k in keys)}</div></section>"""


if __name__=='__main__':
    plan=read(OUT/'plan.json')
    assert set(plan)==set(NOTES)
    parts = [section("01   /   Door hardware","Watch the hinge sides at 2.5 seconds. Only the first trial leaves the mechanism unspecified.",
                     ['doors-infer','doors-push','doors-pull'],plan),
             section("02   /   Same pedestrian, different action","The adult should stop in the lane by 2 s. At 3 m/s the bumper would cover 9 m in 3 s. Braking immediately at 1.5 m/s² leaves 6 m of clearance. These distances are assumptions in the prompt.",
                     ['road-coast','road-brake'],plan),
             section("03   /   Hidden information","In both controls the car is told to keep moving. The first leaves the sidewalk unspecified. The second rules out pedestrians.",
                     ['road-blind','road-empty'],plan)]
    template=(Path(__file__).with_name('viewer.html')).read_text()
    (OUT/'index.html').write_text(template.replace('<!--clips-->', ''.join(parts)))
    write(OUT/'observations.json', {k:dict(title=v[0],result=v[1],review=v[2],video_sha256=digest(OUT/k/'output.mp4')) for k,v in NOTES.items()})
