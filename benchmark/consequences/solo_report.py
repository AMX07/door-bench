"""Local synchronized playback with each door's target, rewrite and visual assessment."""
from pathlib import Path
from report import section
from solo import OUT, read, write, digest

NOTES={
'blue-infer':('Blue · open naturally','Miss','The rewrite chooses a push. At 3 s the plate side grows taller toward the camera, then moves back. It never swings away or reveals the space behind it.'),
'orange-infer':('Orange · open naturally','Pass','The woman pulls the black bar. From 2 to 4.5 s the panel swings toward her on the original left hinges and reveals the room. This fixes the hinge reversal in the paired trial.'),
'blue-push':('Blue · push','Miss','The palm presses the plate. Around 2.5 s the panel shifts slightly toward the camera and settles shut. The rewrite incorrectly treats the stop as blocking this push.'),
'orange-push':('Orange · push','Pass','She leans into the bar. There is a small wobble, but no visible opening through the doorway. The rewrite also says the door stays shut.'),
'blue-pull':('Blue · pull','Miss','The rewrite says the panel stays shut. Around 2.5 s the right edge visibly separates from the jamb toward the volunteer, then closes again. The plate also appears to gain a grip.'),
'orange-pull':('Orange · pull','Pass','The handle side moves toward the camera at about 1.5 s and 2.5 s around the correct left pivot. The opening is small and the door closes again. The direction matches even though the rewrite invokes a stop on the wrong motion.'),
}

def build():
    plan=read(OUT/'plan.json')
    assert set(plan)==set(NOTES)
    pairs=[
        ('01   /   Open naturally','Identical instructions for both images. The expected direction comes from the hardware.','infer'),
        ('02   /   Push','Each volunteer pushes away from the camera. Only the blue door should open.','push'),
        ('03   /   Pull','Each volunteer tries to pull toward the camera. Only the orange door should open. The blue plate offers no grip.','pull')]
    parts=[section(title,sub,[f'blue-{action}',f'orange-{action}'],plan,out=OUT,notes=NOTES)
           for title,sub,action in pairs]
    template=Path(__file__).with_name('viewer.html').read_text()
    style=template[template.index('<style>'):template.index('</style>')+8]
    script=template[template.index('<script>'):]
    passes=sum(n[1]=='Pass' for n in NOTES.values())
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FastPAN2 · Individual door trials</title>{style}
<style>body{{max-width:1300px}}.aim{{min-height:1.5em}}.bar b{{font:600 14px system-ui}}</style>
<header>FASTPAN2 &nbsp; / &nbsp; INDIVIDUAL DOORS &nbsp; / &nbsp; SEED 42</header>
<h1>One door at a time</h1>
<p><strong>{passes} of 6 expected panel outcomes.</strong> Each trial uses one half of the original hallway with side padding to preserve scale. FastPAN2 fills in some of this padding. Compare the moving edge with the fixed frame. Drag each slider to review both videos at the same time.</p>
<p><a href="../index.html">Original two-door trials</a> &nbsp; · &nbsp; <a href="inputs/blue.jpg">Blue input</a> &nbsp; · &nbsp; <a href="inputs/orange.jpg">Orange input</a></p>
{''.join(parts)}
<footer>One five-second clip per case at 24 fps. Visual review checks swing direction, pivot and whether the panel opens when allowed. A closed panel alone cannot establish why a motion failed. Frame measurements track the visible top region of each panel and can be affected by occlusion. The mechanism was specified only for explicit actions. The scores concern the rendered panels, independently of Reactor’s prompt rewrite. <a href="plan.json">Test plan</a> · <a href="observations.json">Results</a></footer>
{script}'''
    (OUT/'index.html').write_text(html)
    write(OUT/'observations.json',{k:dict(title=v[0],result=v[1],review=v[2],video_sha256=digest(OUT/k/'output.mp4')) for k,v in NOTES.items()})

if __name__=='__main__':
    build()
