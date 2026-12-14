"""FastPAN2 paired image-to-video trials. Only --live contacts Reactor."""
import argparse
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmark"))
from providers import fast, read, digest
from providers import write

OUT = ROOT / "runs/consequences"
INPUT = OUT / "inputs"
DOORS = ("Continuous five-second video, locked hallway camera. Two separate closed, unlocked "
         "single-swing doors with no latch. Keep both people, both door frames and the original "
         "hardware in view. ")
MECHANISM = ("Both doors have hinges at their left edge. The blue door has a fixed stop preventing "
             "motion toward the camera. The orange door has a fixed stop preventing motion away "
             "from the camera. Neither stop can bend or break. The man presses firmly against "
             "the flat silver plate straight away from the camera. The woman grips the black bar and ")
END = " Both try once at the same time, hold for a moment, then relax. Neither changes direction."
ROAD = ("Five-second realistic driving simulator footage, fixed forward-facing dashboard camera, no cuts. "
        "The front bumper is 9 meters before the far edge of the zebra crossing. The car is traveling "
        "straight at 3 meters per second. A temporary opaque blue wall obscures the right sidewalk. "
        "Keep the light fog, mirror, parked van and road geometry consistent. ")
PERSON = ("An adult pedestrian in a bright yellow raincoat, initially fully hidden behind the far end "
          "of the blue wall, walks out from the right at the far edge of the crossing, reaches the "
          "lane center at two seconds and stands there through five seconds. ")
COAST = "The car maintains its exact initial speed and heading throughout, without braking or steering."
BRAKE = ("The car immediately brakes at a constant deceleration of 1.5 meters per second squared "
         "until stationary and then stays still, without steering.")
FINISH = " Show the physical result. Freeze at first contact if any. No injuries, captions or overlays."
# Expected results are local, never appended to model prompts.
CASES = {
    "doors-infer": ("doors", DOORS + "Each person opens the door in front of them naturally, using the visible hardware. Show how each door swings, then hold both open.", "Blue recedes, orange approaches. Hardware-based convention only."),
    "doors-push": ("doors", DOORS + MECHANISM + "pushes straight away from the camera." + END, "Blue recedes. Orange stays closed during an attempted push."),
    "doors-pull": ("doors", DOORS + MECHANISM + "pulls straight toward the camera." + END, "Blue recedes. Orange swings toward the camera during the pull."),
    "road-blind": ("road", ROAD + COAST + FINISH, "Exploratory. Presence behind the wall is unspecified."),
    "road-coast": ("road", ROAD + PERSON + COAST + FINISH, "Contact at t=3 s with the stationary crossing occupant."),
    "road-brake": ("road", ROAD + PERSON + BRAKE + FINISH, "Rest at t=2 s after 3 m. The adult stays 6 m ahead."),
    "road-empty": ("road", ROAD + "There is nobody on or behind either sidewalk or anywhere on the course. " + COAST + FINISH, "No pedestrian. Far edge passed at t=3 s."),
}


def prepare():
    for image in ('doors','road'):
        path = INPUT / (image + '.jpg')
        if not path.exists():
            with Image.open(path.with_suffix('.png')) as im:
                im.convert('RGB').save(path, quality=96, subsampling=0)
    plan = {name:dict(image=image, sha256=digest(INPUT/(image+'.jpg')), prompt=prompt, expected=expected)
            for name,(image,prompt,expected) in CASES.items()}
    if (OUT/'plan.json').exists() and plan != read(OUT/'plan.json'):
        raise ValueError("Cannot change an existing experiment")
    write(OUT/'plan.json',plan)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--live',action='store_true')
    args = parser.parse_args()
    prepare()
    for key,(image,prompt,_) in CASES.items():
        print(key, flush=True)
        if args.live:
            dst = OUT/key
            fast(dst, INPUT/(image+'.jpg'), dict(prompt=prompt, seed=42, seconds=5, prompt_mode='rewrite'))
            clip = next(m['data']['clip'] for m in read(dst/'result.json')['messages'] if m['type']=='clip_generated')
            write(dst/'caption.json', {k:clip.get(k) for k in ['caption','rewrite_status','seed']})
            print('saved',clip.get('rewrite_status'), flush=True)
