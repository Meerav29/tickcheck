"""Extract three upright frames and optional evidence from an accessible local clip."""
import argparse
import csv
import json
from pathlib import Path

import av
import numpy as np


def roi(value):
    try:
        box = tuple(int(v) for v in value.split(","))
    except ValueError:
        box = ()
    if len(box) != 4 or min(box) < 0 or box[0] >= box[2] or box[1] >= box[3]:
        raise argparse.ArgumentTypeError("Use left,top,right,bottom in upright pixels.")
    return box


def upright(frame):
    rot = getattr(frame, "rotation", 0)
    return frame.to_image().rotate(rot, expand=True) if rot else frame.to_image()


def save_csv(path, labels, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(labels)
        writer.writerows(rows)


def sample(path, out, boxes):
    with av.open(str(path), options={"protocol_whitelist":"file","format_whitelist":"mov,matroska,webm,avi"}) as a:
        if not a.streams.video:
            raise ValueError("No video stream.")
        v = a.streams.video[0]
        v.thread_type = "AUTO"
        v.codec_context.thread_count = 3
        info = {"creation_tags": {k: a.metadata[k] for k in
                ("creation_time", "com.apple.quicktime.creationdate") if k in a.metadata},
                "audio_present": bool(a.streams.audio), "boxes": boxes}
        times, rows, last = [], [], []
        for frame in a.decode(v):
            if frame.pts is None:
                raise ValueError("Missing frame timestamp.")
            t = float(frame.pts * frame.time_base)
            if times and t <= times[-1]:
                raise ValueError("Non-increasing frame timestamps.")
            if boxes:
                im = upright(frame)
                patches = []
                for box in boxes:
                    if box[2] > im.width or box[3] > im.height:
                        raise ValueError("Crop outside upright image.")
                    patches.append(np.array(im.crop(box).convert("L"), dtype=np.float32))
                if last:
                    delta = [float(np.mean(np.abs(x - y))) for x, y in zip(last, patches)]
                    rows.append([(t + times[-1])/2 - times[0], *delta])
                last = patches
            times.append(t)
        if not times:
            raise ValueError("No decoded frames.")
        ts = np.asarray(times) - times[0]
        info.update(frame_count=len(ts), first_pts_s=times[0], last_elapsed_s=ts[-1])
        if rows:
            save_csv(out/"motion.csv", ["elapsed_s"] + ["crop_%d" % (i+1)
                     for i in range(len(boxes))], rows)
        duration = float(v.duration * v.time_base) if v.duration else None
        typical = float(np.median(np.diff(ts))) if len(ts)>1 else 0
        span = duration if duration and ts[-1] <= duration <= ts[-1]+3*typical else ts[-1]
        info["midpoint_target_s"] = float(span/2)
        picks = [0, int(np.argmin(abs(ts-span/2))), len(ts)-1]
        info["frames"] = []
        for label, i in zip(("start","middle","end"), picks):
            a.seek(round(times[i]/float(v.time_base)), stream=v)
            for frame in a.decode(v):
                if frame.pts is None or abs(frame.time-times[i]) > .000001:
                    continue
                im = upright(frame)
                im.save(out/(label+".png"))
                info["frames"].append(dict(file=label+".png", index=i, elapsed_s=float(ts[i]),
                                           width=im.width, height=im.height))
                break
            else:
                raise ValueError("Seek failed. Decode the target frame sequentially instead.")
    return info


def envelope(path, out, origin):
    from scipy import signal
    with av.open(str(path), options={"protocol_whitelist":"file","format_whitelist":"mov,matroska,webm,avi"}) as a:
        if not a.streams.audio:
            return None
        chunks, count, start = [], 0, None
        rate = 24000
        resampler = av.AudioResampler(format="fltp", layout="mono", rate=rate)
        for frame in a.decode(a.streams.audio[0]):
            if frame.pts is None:
                raise ValueError("Missing audio timestamps.")
            if start is None:
                start = frame.time
            if abs(frame.time-start-count/rate) > .005:
                raise ValueError("Discontinuous audio. Check edits or dropped samples.")
            for block in resampler.resample(frame):
                chunks.append(block.to_ndarray()[0])
                count += block.samples
        if not chunks or count < rate:
            return None
        chunks.extend(b.to_ndarray()[0] for b in resampler.resample(None))
        x = np.concatenate(chunks)
        bands = [(1200,4500),(4800,10500)]
        series = []
        for band in bands:
            y = signal.sosfilt(signal.butter(3, band, btype="bandpass", fs=rate, output="sos"), x)
            y = y[:len(y)//24*24].reshape(-1,24)
            power = np.sqrt(np.mean(y*y, axis=1))
            series.append(power)
        t = (np.arange(len(series[0]))+.5)/1000 + (start-origin)
        save_csv(out/"audio.csv", ["elapsed_s","rms_1200_4500","rms_4800_10500"],
                 zip(np.round(t,7), *series))
        return {"sample_rate":rate, "bands_hz":bands, "first_audio_pts_s":start}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("clip", type=Path)
    p.add_argument("output", type=Path, help="A new directory")
    p.add_argument("--audio", action="store_true")
    p.add_argument("--roi", type=roi, action="append", default=[])
    args = p.parse_args()
    if not args.clip.is_file() or args.clip.suffix.lower() not in {".mov",".mp4",".m4v",".webm",".mkv",".avi"}:
        p.error("Use a local video file.")
    out = args.output
    out.mkdir(exist_ok=False)
    info = sample(args.clip, out, args.roi)
    if args.audio:
        try:
            info["audio"] = envelope(args.clip, out, info["first_pts_s"])
        except (ValueError, ImportError, av.error.FFmpegError) as exc:
            info["audio_error"] = str(exc)
    result = json.dumps(info, indent=2)
    (out/"evidence.json").write_text(result+"\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
