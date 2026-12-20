# Testing a repeated tick

This diagnostic assumes the expected number of steps per second is known from independent evidence. Do not tune that value to reproduce a desired result.

1. Confirm the cadence by inspecting many consecutive jumps, dial markings, or the documented movement. Inspect the audio for speech, background beats and clipping. Compare bands, nearby frequencies and quiet versus noisy intervals. A frequency can be a harmonic of another watch. If attribution is ambiguous, ask for a solo recording.
2. Run from the skill directory with an observed cadence in place of HZ. Use the appropriate CSV from the evidence helper.

   ```text
   python scripts/phase.py evidence/audio.csv rms_4800_10500 HZ
   python scripts/phase.py evidence/audio.csv rms_1200_4500 HZ
   python scripts/phase.py visual/motion.csv crop_1 HZ
   ```

3. Each window folds the positive activity above its median onto a circle at that cadence. The angle of its weighted mean estimates phase. The length of this mean is the concentration, between zero and one. A periodic contaminant can have high concentration. This value is not a probability or a confidence interval.
4. Inspect all windows, including changes in concentration. Unwrapping assumes less than half a cycle of drift per window. Reject phase slips, weak or shifting peaks, dropped frames, aliasing, inconsistent splits, or motion also seen in the control crop. A fixed-frequency test always returns a phase for some noise. A result alone does not establish ticking. If alternate beats differ, compare like beats or use a complete two-beat cycle and confirm that it resolves a single stable peak.
5. Estimate the change by comparing the mean delays of equally sized early and late groups. Use the difference between the groups’ **mean center times** for elapsed seconds. Positive delay means later clicks. Signed watch change in seconds equals minus the delay difference in milliseconds divided by 1,000. Compare with a fitted slope and separated halves. Vary window boundaries, lengths and crops. Do not describe a range across methods as a statistical confidence interval.
6. Quantify uncertainty from resolution, repeatability, alignment and the reference clock. If unknown, show the observations and explain the missing calibration. For any numerical projection, show how the error was bounded and use the drift helper. A short, stationary recording describes only that position and interval. For actual day-long performance, compare simultaneous reference and watch readings a day apart and record winding, wear and position.

For frame-only checks, choose the cadence, region and timing from images independently of the audio result. Never calculate frame-only evidence from an overlay, animation or trajectory that was fitted with the audio.
