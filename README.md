# Watch Check

Can a short video tell you how much time a watch loses in a day?

I tried it with three watches on a table. The tricky part was separating the time each watch showed, how much it gained or lost during the recording, and what that might mean over a full day.

Watch Check is a skill for ChatGPT and Codex. It helps you run that experiment on your own watches and see where the evidence runs out.

**[Download the skill](packages/watch-check.zip?raw=1)** · [Review the instructions and code](plugins/watch-check/skills/watch-check) · [Try the prompt without installing](#try-it-without-installing)

## Install in ChatGPT

Choose **one** route. Review the files before uploading. The downloads contain the workflow and Python helpers. They contain no watch recordings, account credentials or external service connections.

1. Download [watch-check.zip](packages/watch-check.zip?raw=1) and leave it zipped. GitHub's green Code menu downloads the entire repository, which has a different layout.
2. In ChatGPT, open **Plugins → Skills → Add → Upload from your computer**. Choose the skill ZIP and follow the review and installation prompts.
3. Start a new chat. Attach your recording if supported, or add timestamped stills or paired readings. Ask **“Use Watch Check to test my watch. Show me which results I can verify.”**

**If you have Add ZIP file under Plugins instead**, download [watch-check-plugin.zip](packages/watch-check-plugin.zip?raw=1). In ChatGPT on the web, open **Plugins → Add ZIP file** and choose that archive. It packages the same skill as a plugin. Manual uploads are copies. Download a newer version to update.

Availability depends on plan, workspace settings and permissions. A skill cannot grant access to video, audio, metadata or code execution. See OpenAI's [Skills guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) and [plugin upload instructions](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).

## Try it without installing

Paste this with your evidence into a chat. It gives you the workflow without the bundled scripts.

> Check my analog watches from left to right. Tell me which images, timestamps, audio and metadata you actually accessed. Identify each watch and movement only as far as the evidence allows. Find the running seconds hand. Read the start, middle and last available frame and give the actual timestamps. State the time reference and any assumptions. If there's no reliable reference, leave absolute offsets unknown. Separate current offset from change in offset. Use the audio and hand motion independently where possible. Show the math, uncertainty and what could make each number wrong. If the change is too small to resolve, say so. Label any daily estimate as a projection and explain how to check it. Finish with a table of watch, movement, offset, seconds per day and confidence.

### A quick test with no video

> At 12:00:00 on my reference clock, my watch read 11:59:50. At 12:00:00 the next day, it read 11:59:53. My total uncertainty in the change is one second. Was it gaining or losing time?

In this synthetic example the watch starts 10 seconds behind and ends 7 seconds behind. It **gained 3 seconds** in that day, with a stated uncertainty of one second. Try removing the second reading. The starting offset alone tells you nothing about the rate.

## Record a useful test

- Keep the phone steady. Show the entire dial, keep reflections off the hands and use a quiet room. For audio comparisons, record each watch separately as well.
- If you want an absolute offset, put a synchronized clock with seconds in view, or write down the exact reference reading at an identifiable frame. Check time zones. The creation tag is only a possible starting point.
- Use an original, continuous recording. Keep private conversations out of it. Review location metadata before uploading and supply the reference separately if you remove it.
- Repeat the check against the same independent clock a day later. Note whether you wore the watch, wound it or left it flat.

The result distinguishes observations, assumptions and projections. Two checks from one recording can share a clock error. The skill can decline a rate even when the dial is perfectly legible.

## GitHub installation for teams and Codex

**ChatGPT workspace admins** can [import a GitHub marketplace](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github). Use this repository's root URL as the source and leave Path empty. Review the Watch Check plugin and select the audience. A GitHub URL by itself does not install a skill in a personal chat.

**Codex users** can run these commands from a local clone of this repository with a CLI that supports plugins.

```sh
codex plugin marketplace add .
codex plugin add watch-check@watch-check-tools
```

Start a new session and ask `Use $watch-check to inspect my recording.` See [OpenAI's plugin guide](https://developers.openai.com/codex/plugins/build).

## Inspect or reproduce the analysis

The [skill](plugins/watch-check/skills/watch-check/SKILL.md) describes the decisions. The [timing guide](plugins/watch-check/skills/watch-check/phase.md) explains why a repeating signal can mislead you. The helpers run on local files. They do not call a hosted watch analysis service.

For local development, use Python 3.10+ in a virtual environment. Only the timing arithmetic and package builder work with the standard library alone. Install the optional media dependencies for the other scripts and tests.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py
```

The builder writes two archives and checksums to `packages/`. For an example using a local recording, run the following from the repository root. Use a new output directory.

```sh
python plugins/watch-check/skills/watch-check/scripts/evidence.py clip.mov evidence --audio
```

This extracts three images, their presentation times, selected time metadata and two audio energy traces when audio is readable. The optional fixed crop mode measures image changes within a selected area. Human or model review is still needed to identify the correct hand, confirm alignment, and assign a sound to a watch. Zoom, reflections and background noise can invalidate a result.

[Review the packaged files](packages/) · [Check the tests](tests/test_watch.py)
