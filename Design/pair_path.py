"""Geometry shared by the rendered demonstration and the motion viewer.

The helix keeps a constant centreline length. The short sections at both
jaws keep their shape. The model does not predict the response of the wire.
"""

import math
import numpy as np


def settings():
    import pair as p
    from routes import P

    left = -40 * P
    feed = 5.0
    return dict(
        anchor=left,
        axis=p.axis,
        start=feed,
        limit=p.travel,
        left=left + 7,
        right=p.shaft_at(feed) - 14,
        jacket=2.2,
        floor=p.wire_floor + 0.015,
        fan=12.0,
        tail=19.0,
        stroke=p.button_stroke,
        angle=p.pad_open,
        turns=10,
    )


def dimensions(data, turns):
    radius = data["jacket"] / 2
    start = data["left"] + data["fan"]
    length = data["right"] - 2 * data["fan"] - data["left"]
    run = math.sqrt(length**2 - (2 * math.pi * turns * radius) ** 2)
    return radius, start, run, length - run


def paths(data, turns, lift=0):
    """Centrelines in assembly coordinates. Move each jacket over its lip."""
    radius, start, run, delta = dimensions(data, turns)
    tail = data["tail"]
    v = data["floor"] + data["jacket"] / 2
    for s in [1, -1]:
        a = 2 * np.pi * turns
        u = lift
        off = 0.61 * min(1, lift / 4.0)
        q = np.linspace(0, 1, 25)
        spread = (v - radius) * (1 - q * q * (3 - 2 * q))
        t = np.linspace(0, 1, 641)
        x = np.r_[
            data["left"] - 14 - tail,
            data["left"] + q[:-1] * data["fan"],
            start + t * run,
            start + run + q[1:] * data["fan"],
            data["right"] - delta + 14 + tail,
        ]
        d = s * (
            off
            + np.r_[
                v,
                radius + spread[:-1],
                np.full_like(t, radius),
                radius + spread[-2::-1],
                v,
            ]
        )
        phase = np.r_[np.zeros_like(q), a * t, np.full_like(q, a)]
        yield np.column_stack(
            (x, d * np.cos(phase), data["axis"] + u + d * np.sin(phase))
        )
