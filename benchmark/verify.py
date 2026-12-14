"""Check the archived FastPAN2 inputs, decoded frames and deck without API calls."""
import hashlib
import json
from pathlib import Path

import cv2
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
SITE = ROOT / "sites/hinge/dist"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check(condition, path):
    if not condition:
        raise ValueError(f"Archive mismatch at {path}")


def verify_run(folder, still, expected_hash, prompt):
    config = folder / "config.json"
    check(sha(still) == expected_hash, still)
    check(read(config) == {
        "model": "reactor/fast-pan2",
        "input": {"prompt": prompt, "seed": 42, "seconds": 5, "prompt_mode": "rewrite"},
        "image_sha256": expected_hash,
    }, config)
    caption = read(folder / "caption.json")
    result = read(folder / "result.json")
    clip = next(m["data"]["clip"] for m in result["messages"] if m["type"] == "clip_generated")
    check(caption["rewrite_status"] == "ok" and caption["seed"] == 42 and
          caption["caption"] == clip["caption"], folder / "caption.json")
    path = folder / "output.mp4"
    size = next(f["size"] for f in result["files"] if f["name"] == path.name)
    check(path.stat().st_size == size, path)
    video = cv2.VideoCapture(str(path))
    try:
        check(video.get(cv2.CAP_PROP_FPS) == 24, path)
        for _ in range(121):
            ok, frame = video.read()
            check(ok and frame.shape == (704, 1248, 3), path)
        check(not video.read()[0], path)
    finally:
        video.release()
    return sha(path)


def main():
    videos = {}
    prompts = {}
    for name in ("consequences", "consequences/solo", "door_variants", "can_trials"):
        base = RUNS / name
        plan = read(base / "plan.json")
        if isinstance(plan, dict):
            rows = plan.items()
        else:
            rows = [(r["id"], r) for r in plan]
        for key, row in rows:
            check(key not in videos, key)
            if "video" in row:
                still = ROOT / row["image"]
                check(ROOT / row["video"] == base / key / "output.mp4", key)
            else:
                still = base / "inputs" / (row["image"] + ".jpg")
            digest = row.get("image_sha256") or row["sha256"]
            prompts[key] = row["prompt"]
            videos[key] = verify_run(base / key, still, digest, prompts[key])
        if (base / "observations.json").exists():
            for key, row in read(base / "observations.json").items():
                check(videos[key] == row["video_sha256"], key)
    check(len(videos) == len(set(videos.values())) == 25, RUNS)
    trials = read(SITE / "trials.json")
    media = SITE / "media"
    wanted = {key for key in videos if not key.startswith("road-")}
    check(len(trials) == len(wanted) == 21, SITE)
    check({row["id"] for row in trials} == wanted == {p.stem for p in media.glob("*.mp4")}, media)
    for row in trials:
        key = row["id"]
        check(row["prompt"] == prompts[key], key)
        check(sha(media / f"{key}.mp4") == videos[key], key)
        with Image.open(media / f"{key}.jpg") as image:
            image.verify()
    print("Verified 25 unique recordings, 21 matching deck videos and posters, and 4 road controls.")


if __name__ == "__main__":
    main()
