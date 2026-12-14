# Hinge · Door Bench

Can FastPAN2 predict which way a door will swing? We tested the same hallway doors together and in isolation, then varied how much of the motion we described in four more scenes.

[Open the interactive pitch deck](https://hinge-fastpan2-lab.zamx.chatgpt.site/) · [Browse all 21 trials](sites/hinge/dist/trials.json) · [Inspect the recordings](runs/)

![The two hallway doors used in the opening experiment](sites/hinge/dist/media/hero.jpg)

## What happened

The isolated orange pull door passed all three tests. The blue push door missed all three. In the paired clips, both doors sometimes appeared to open plausibly even when one turned on the wrong hinge.

| Experiment | Pass | Partial | Miss |
| --- | ---: | ---: | ---: |
| Two doors together | 0 | 2 | 1 |
| Blue push plate alone | 0 | 0 | 3 |
| Orange pull handle alone | 3 | 0 | 0 |
| Red exit bar | 0 | 2 | 1 |
| Closing an oak door | 0 | 2 | 1 |
| Opening a Coke can | 0 | 3 | 0 |
| Using a manual can opener | 0 | 3 | 0 |

The first nine trials compare opening naturally, pushing and pulling. The other twelve vary the prompt across three levels. **Natural** gives the goal, **Action** adds the hand motion, and **Directed** also describes the intended result. Even the directed Coke clip opened a hole at the back of the tab while the scored front panel stayed intact.

Each trial used one generated starting image, FastPAN2 on Reactor, seed 42 and prompt rewriting enabled. The requested five seconds yielded 121 frames at 24 fps and 1248 × 704. A trial folder contains the submitted prompt in `config.json`, the full rewrite in `caption.json`, sanitized provider metadata in `result.json` and the original `output.mp4`. The deck summarizes each rewrite.

The verdicts record visual review of these specific clips. A pass matches the target, a partial shows some of the required action, and a miss contradicts or fails to show it. Pixel measurements support inspection. The natural door directions come from hardware conventions, and the explicit tests stipulate the constraints. With one seed per condition and different targets across scenes, these counts cannot estimate general model accuracy.

## Run the deck locally

From the repository root with [uv](https://docs.astral.sh/uv/) installed, run the following command and open [localhost:8000](http://127.0.0.1:8000/). The deck is a self-contained static site. It needs no API key or build step.

```sh
uv run --no-project python -m http.server 8000 --bind 127.0.0.1 --directory sites/hinge/dist
```

The [site source](sites/hinge/dist/) is a snapshot. GitHub pushes do not redeploy the hosted ChatGPT Site.

## Check the archive

```sh
uv sync --locked --python 3.12
uv run --locked python benchmark/verify.py
```

Verification checks the image hashes, submitted prompts, provider rewrites and every decoded frame. It also checks that the deck contains the correct 21 videos and their posters. To regenerate the local reports, measurements and deck data, install FFmpeg and run `uv run --locked python benchmark/rebuild.py`. This reuses the saved visual reviews and pilot assets. Neither command submits jobs.

| Source | Archived data |
| --- | --- |
| [Paired and single-door runners](benchmark/consequences/) | [Paired trials and four road controls](runs/consequences/) · [Single-door trials](runs/consequences/solo/) |
| [Door prompt variations](benchmark/door_variants/) | [Inputs, notes and gap measurements](runs/door_variants/) |
| [Can experiments](benchmark/can_trials/) | [Inputs, rewrites and outputs](runs/can_trials/) |
| [Deck exporter](benchmark/consequences/pitch_media.py) | [Original nine trial assets](runs/pitch-assets/) |

The four exploratory road controls share the original paired-door runner. Their videos and report are archived separately from the deck's 21 trials.

## New generations

Only the generation runners with `--live` contact Reactor. They reuse completed outputs and can spend credits for missing clips. To repeat an experiment, work in a separate copy, preserve the relevant inputs and plan, and move the trial folders you intend to regenerate out of that copy's `runs/` tree. Set `REACTOR_API_KEY` in the environment or a local `.env` using [the example](.env.example). For example, `uv run --locked python benchmark/door_variants/run.py --live` runs the exit-bar and oak-door batch on macOS or Linux.

Review new videos before assigning verdicts. The archived notes and pilot media belong to the original recordings. Keep credentials, job state and fresh provider identifiers out of commits.
