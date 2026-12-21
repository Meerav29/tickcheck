# TickCheck setup

[Back to the README](../README.md)

## ChatGPT

Review the [skill instructions and code](../plugins/tickcheck/skills/tickcheck) before uploading. Choose the file that matches your menu.

| Menu in ChatGPT | File to upload |
| --- | --- |
| Plugins → Skills → Add → Upload from your computer | [tickcheck.zip](../packages/tickcheck.zip?raw=1) |
| Plugins → Add ZIP file | [tickcheck-plugin.zip](../packages/tickcheck-plugin.zip?raw=1) |

Keep the file zipped. GitHub’s **Code → Download ZIP** gives you the whole repository, which has a different layout. Manual uploads are copies. Download and import a newer version to update.

If neither option appears, check your workspace permissions and OpenAI’s [Skills guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) or [plugin upload guide](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt). You can also paste this prompt into a chat with your watch photos, readings or recording.

> Check my watches from left to right. Identify the running seconds hand and explain what you can tell about each watch. Read the start, middle and end with timestamps if available. Name the reference clock. Show how far ahead or behind each watch is and how that changed. Compare ticks with hand motion separately if you have both. Give a daily projection only if you can justify the uncertainty. Tell me what you couldn’t verify.

The skill uses the tools your chat already has. If video, sound or file metadata is unavailable, provide stills and reference readings. Check recordings for private conversations or location tags before sharing.

### Workspace admins

Follow OpenAI’s [GitHub marketplace instructions](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github). Use `https://github.com/Meerav29/tickcheck` as the source, leave Path empty, and review the plugin before choosing an audience.

## Codex

From a local clone with a plugin-enabled Codex CLI, run the following commands at the repository root.

```sh
codex plugin marketplace add .
codex plugin add tickcheck@tickcheck-tools
```

Start a new session and ask `Use $tickcheck to inspect my recording.` See [OpenAI’s plugin guide](https://developers.openai.com/codex/plugins/build).

## Run the tools locally

Use Python 3.10 or later in a virtual environment. The [timing calculator](../plugins/tickcheck/skills/tickcheck/scripts/timing.py) and package builder need only the standard library. Install the media dependencies for the [tests](../tests/test_watch.py) and video tools.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py
```

The builder writes both ZIPs and their checksums to [packages](../packages/). To inspect your own recording, replace `clip.mov` with your original file and choose a new output directory.

```sh
python plugins/tickcheck/skills/tickcheck/scripts/evidence.py clip.mov evidence --audio
```

The helper saves three frames, their timestamps, selected time metadata and two audio energy traces if the audio is readable. The optional fixed crop mode measures image changes in a selected area. Check that the crop stays on the same hand throughout. Camera movement and reflections can look like watch motion. Read the [timing guide](../plugins/tickcheck/skills/tickcheck/phase.md) before attributing a rhythm to a watch.
