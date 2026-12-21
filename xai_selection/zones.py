"""Составные показатели направлений СЗ и СВ по магнитному и гравитационному полям."""

import numpy as np
from scipy.ndimage import gaussian_filter, uniform_filter

from . import fields as F
from .grid import ranks


D = F.STEP_M
NW = ("low_delta_t", "nw_magnetic_edges", "nw_magnetic_tilt")
NE_GRAVITY = ("low_residual_gravity", "ne_gravity_tilt")
NE = ("dyke_density", *NE_GRAVITY)


def density(lines, azimuth, window=(16, 4)):
    weights = lines * np.cos(np.radians(F.strike(lines) - azimuth)) ** 8
    return F.band(weights, azimuth, *window)


def magnetic_components(magnetic, row, col, height=1., q=.6, window=(16, 4)):
    mag, valid = F.fill(magnetic)
    m2 = F.upcont(mag, 2000 * height, D)
    m5 = F.upcont(mag, 5000 * height, D)
    edges = F.ridges(m2, D, "edge", q) & valid
    tilt = F.tilt_edges(m5, D) & valid
    nw = F.AZ["nw"]
    parts = dict(zip(NW, (-m5, density(edges, nw, window), density(tilt, nw, window))))
    return {name: image[row, col] for name, image in parts.items()}, edges


def combine(parts, names):
    return ranks(ranks(np.column_stack([parts[name] for name in names])).mean(axis=1))


def calculate(magnetic, gravity, dykes, field_row, field_col, row, col):
    parts, edges = magnetic_components(magnetic, field_row, field_col)
    grav, _ = F.fill(gravity)
    residual = grav - F.upcont(grav, 10000, D)
    tilt = F.tilt_edges(F.upcont(grav, 5000, D), D)
    parts.update({
        "dyke_density": gaussian_filter(dykes.astype(float), 10)[row, col],
        "low_residual_gravity": -residual[field_row, field_col],
        "ne_gravity_tilt": density(tilt, F.AZ["ne"])[field_row, field_col],
    })
    scores = {"nw": combine(parts, NW), "ne": combine(parts, NE),
              "ne_gravity": combine(parts, NE_GRAVITY)}
    return scores, parts, F.objects(edges, D)
