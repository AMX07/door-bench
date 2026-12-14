"""Export only the public-facing video, thumbnail and approved trial fields."""
from pathlib import Path
import json, hashlib, shutil, subprocess
ROOT=Path(__file__).resolve().parents[2]
RUNS=ROOT/'runs'
SITE=ROOT/'sites/hinge/dist'
MEDIA=SITE/'media'
def read(f):
    return json.loads(f.read_text())
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def poster(video,dst,time):
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(time),'-i',str(video),'-frames:v','1','-q:v','2',str(dst)],check=True)
rows=read(RUNS/'pitch-assets/pilot.json')
for parent in ['door_variants','can_trials']:
    for row in read(RUNS/parent/'deck.json'):
        key=row['id']
        folder=RUNS/parent/key
        video=folder/'output.mp4'
        image=ROOT/row['image']
        assert video==ROOT/row['video'] and image.parent==RUNS/parent/'inputs'
        cfg=read(folder/'config.json')
        assert cfg['image_sha256']==sha(image)
        assert cfg['input']==dict(seed=42,prompt=row['prompt'],prompt_mode='rewrite',seconds=5)
        assert cfg['model']=='reactor/fast-pan2'
        assert read(folder/'caption.json')['rewrite_status']=='ok'
        exported={k:row[k] for k in rows[0]}
        shutil.copyfile(video,MEDIA/(key+'.mp4'))
        poster(video,MEDIA/(key+'.jpg'),4.5 if key.startswith('soda') else 5)
        if key.startswith('wood'):
            exported['widths']=read(folder/'gap.json')['widths']
            assert len(exported['widths'])==121
            print(key,exported['widths'][0],exported['widths'][-1])
        rows.append(exported)
poster(MEDIA/'doors-infer.mp4',MEDIA/'hinges.jpg',2.5)
assert len(rows)==len({r['id'] for r in rows})==21
for row in rows:
    for ext in ['jpg','mp4']:
        assert (MEDIA/(row['id']+'.'+ext)).stat().st_size>0
out=json.dumps(rows,indent=2,ensure_ascii=False)
assert '/Users/' not in out and 'rk_' not in out
(SITE/'trials.json').write_text(out+'\n')
