# TickCheck

[![Play the 12-second TickCheck launch video](docs/images/tickcheck-play.jpg)](https://cdn.jsdelivr.net/gh/Meerav29/tickcheck@203501f/docs/video/tickcheck-launch.mp4)

[Watch the 12-second launch video](https://cdn.jsdelivr.net/gh/Meerav29/tickcheck@203501f/docs/video/tickcheck-launch.mp4) · Turn on sound to hear the watches tick.

**Your watch is 10 seconds behind. Is it losing time, or did you set it that way?**

TickCheck helps you check a watch in ChatGPT or Codex. Share a video, photos, or two readings taken against the same clock. You’ll get a table of readings and an explanation of what you can verify.

**[Download TickCheck](packages/tickcheck.zip?raw=1)** · [Try it without installing](#try-it-without-installing) · [Set up Codex](docs/setup.md#codex)

![Opening readings from the original test. The MoonSwatch was 10 seconds behind, the HMT was 46 seconds ahead, and the Seiko was 38 seconds behind.](docs/images/watch-readings.png)

*In my original test report, the colored lines point to the seconds hands. Look for the small dial at six on the MoonSwatch.*

## Install in ChatGPT

1. Download [tickcheck.zip](packages/tickcheck.zip?raw=1) and leave it zipped.
2. Open **Plugins → Skills → Add → Upload from your computer**. Select the ZIP and follow the prompts.
3. Start a new chat, attach your recording or photos, and try this prompt.

> Use TickCheck to tell me whether my watch is gaining or losing time. Show me the readings and explain anything you’re unsure about.

If your menu says **Plugins → Add ZIP file**, use the [plugin ZIP](packages/tickcheck-plugin.zip?raw=1) instead. [Missing both options?](docs/setup.md)

## Try it without installing

Paste this example into a chat. You don’t need a video.

> Yesterday at noon my watch read 11:59:50. Today at noon it read 11:59:53. I used the same reference clock both times. Did my watch gain or lose time?

**It gained 3 seconds.** A watch can be behind and still run fast.

| When | Reference clock | Watch | Difference |
| --- | --- | --- | --- |
| Yesterday | 12:00:00 | 11:59:50 | 10 seconds behind |
| Today | 12:00:00 | 11:59:53 | 7 seconds behind |

## What the video showed

I filmed three watches for two and a half minutes. There was no clock in the shot, so I used the file’s creation time to estimate the starting offsets. My Seiko was 38 seconds behind. Was it still losing time?

![The Seiko’s blue line slopes down as its ticks arrive later. The HMT gains a little time, and the MoonSwatch stays close to zero.](docs/images/tick-drift.png)

Yes. The blue line slopes down because the Seiko’s ticks arrived later and later. I checked the hands with the sound off and saw the same trend. Both checks used the phone’s clock.

**The daily rates are projections.** The MoonSwatch’s line is so close to flat that I couldn’t tell which way it was drifting.

## How to record your watch

- Keep your phone steady. Show the whole dial and a reliable clock with seconds.
- To hear the ticks, record one watch at a time in a quiet room.
- For a daily result, take two photos 24 hours apart without resetting the watch. Include the reference clock in both.

[Read the skill](plugins/tickcheck/skills/tickcheck/SKILL.md) · [See how the timing works](plugins/tickcheck/skills/tickcheck/phase.md) · [Developer guide](docs/setup.md#run-the-tools-locally)
