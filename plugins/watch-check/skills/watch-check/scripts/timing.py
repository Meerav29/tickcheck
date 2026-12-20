"""Watch Check. Reference arithmetic only. No network access or dependencies."""
import argparse
import json
import math


def finite(*numbers):
    if not all(map(math.isfinite, numbers)):
        raise ValueError("Use finite measurements.")


def clock(value):
    h, m, s = str(value).split(":")
    h, m, s = int(h), int(m), float(s)
    if not (0 <= h < 24 and 0 <= m < 60 and 0 <= s < 60):
        raise ValueError("Use HH:MM:SS[.fraction].")
    return h * 3600 + m * 60 + s


def offset(dial, reference, period=12):
    if period not in (12, 24):
        raise ValueError("Use a 12 or 24 hour dial.")
    cycle = period * 3600
    delta = (clock(dial) - clock(reference) + cycle / 2) % cycle - cycle / 2
    if abs(delta) == cycle / 2:
        raise ValueError("Half a cycle is ambiguous. Supply date and AM/PM context.")
    return {"signed_offset_s": round(delta, 9), "assumed_nearest_cycle_hours": period}


def drift(elapsed_s, change_s, bound_s=None):
    finite(elapsed_s, change_s)
    if elapsed_s <= 0:
        raise ValueError("Elapsed time must be positive.")
    result = {"elapsed_s": elapsed_s, "change_s": change_s,
              "direction": "unverified", "linear_projection_s_per_day": None}
    if bound_s is None:
        result["reason"] = "No bound for the total error in the measured change."
        return result
    finite(bound_s)
    if bound_s <= 0:
        raise ValueError("Use a positive error bound, or omit an unknown bound.")
    result["change_error_bound_s"] = bound_s
    if abs(change_s) <= bound_s:
        result.update(direction="unresolved", reason="The error range includes zero.")
        return result
    scale = 86400 / elapsed_s
    result.update(direction="gain" if change_s > 0 else "loss",
                  linear_projection_s_per_day=change_s * scale,
                  projected_change_error_s_per_day=bound_s * scale)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    subs = cli.add_subparsers(dest="mode", required=True)
    off = subs.add_parser("offset", help="Nearest-cycle offset. Keep time zones consistent.")
    off.add_argument("dial")
    off.add_argument("reference")
    off.add_argument("--period", type=int, choices=[12, 24], default=12)
    rate = subs.add_parser("drift", help="Use elapsed reference seconds and signed offset change.")
    rate.add_argument("elapsed_s", type=float)
    rate.add_argument("change_s", type=float)
    rate.add_argument("--bound-s", type=float, help="Combined worst-case error in the change.")
    args = cli.parse_args()
    try:
        if args.mode == "offset":
            value = offset(args.dial, args.reference, args.period)
        else:
            value = drift(args.elapsed_s, args.change_s, args.bound_s)
        print(json.dumps(value, indent=2, allow_nan=False))
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
