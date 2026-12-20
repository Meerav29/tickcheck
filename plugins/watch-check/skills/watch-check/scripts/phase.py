"""Investigate a candidate rhythm. Output diagnostic phase delays, never a daily rate."""
import argparse
import json
from pathlib import Path

import numpy as np


def measure(t, x, hz, seconds):
    if (not np.isfinite([hz,seconds]).all() or hz <= 0 or seconds <= 0
            or seconds*hz < 4 or len(t) < 2 or not np.isfinite(t).all()
            or not np.isfinite(x).all() or np.any(np.diff(t) <= 0)):
        raise ValueError("Use increasing timestamps and at least four cycles per window.")
    dt = np.median(np.diff(t))
    if dt*hz >= .5:
        raise ValueError("Sampling too sparse to resolve this candidate.")
    result = []
    for i in range(int((t[-1]-t[0]+dt+.000001)/seconds)):
        start = t[0]+i*seconds
        sl = (t >= start) & (t < start+seconds)
        u, y = t[sl], x[sl]
        if len(y) < .90*seconds/dt or np.max(np.diff(u)) > 2.2*dt:
            raise ValueError("Incomplete window or gap in evidence.")
        y = np.maximum(0, y - np.median(y))
        y = np.minimum(y, np.percentile(y,99.8))
        if y.sum() <= 0:
            raise ValueError("No usable activity in at least one window.")
        v = np.sum(y*np.exp(2j*np.pi*hz*u))/y.sum()
        result.append((float(start+seconds/2), float(np.angle(v)), float(abs(v))))
    if len(result) < 4:
        raise ValueError("Need at least four complete windows to check stability.")
    centers, phases, strengths = np.transpose(result)
    changes = (np.unwrap(phases)-phases[0])/(2*np.pi*hz)
    return [{"center_s":round(float(c),6),"relative_delay_ms":round(float(d*1000),5),
             "concentration":round(float(s),5)}
            for c,d,s in zip(centers,changes,strengths)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("column")
    p.add_argument("hz", type=float)
    p.add_argument("--seconds", type=float, default=10)
    args = p.parse_args()
    a = np.genfromtxt(args.csv, names=True, delimiter=",", ndmin=1)
    if args.column not in a.dtype.names or args.column=="elapsed_s":
        p.error("Select one activity column from the CSV.")
    try:
        print(json.dumps(measure(a["elapsed_s"], a[args.column], args.hz, args.seconds), indent=2))
    except ValueError as e:
        p.error(str(e))


if __name__=="__main__":
    main()
