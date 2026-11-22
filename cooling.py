"""Coffee cooling model: Newton's law of cooling (the same model as Tutorial 3).

    T(t) = T_room + (T_start - T_room) * exp(-k * t)

It answers one question: how many minutes until a hot drink
cools to a given temperature?
"""
import argparse
import math
import sys

K = 0.045       # cooling constant k, in 1/min (a mug of coffee, no lid)
T_ROOM = 22.0   # room temperature, in degrees C


def minutes_to_cool(t_start, t_target, t_room=T_ROOM, k=K):
    """Minutes until a drink at t_start cools to t_target (all in degrees C)."""
    if k <= 0:
        raise ValueError("k must be positive")
    if t_target <= t_room:
        raise ValueError("the drink never cools to room temperature or below")
    if t_target >= t_start:
        return 0.0
    return math.log((t_start - t_room) / (t_target - t_room)) / k


def main():
    parser = argparse.ArgumentParser(description="Minutes until a drink cools to a temperature.")
    parser.add_argument("--start", type=float, default=85.0, help="start temperature, in degrees C")
    parser.add_argument("--target", type=float, default=60.0, help="target temperature, in degrees C")
    args = parser.parse_args()
    try:
        minutes = minutes_to_cool(args.start, args.target)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print(f"start = {args.start}")
    print(f"target = {args.target}")
    print(f"minutes = {minutes:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
