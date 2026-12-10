"""Cold plunge math (vendored from coldplunge-calc 1.0.0 on PyPI): ice needed, tub volume and fill line.

Pure Python, no dependencies. Same formulas as the free web calculators at
https://diveluxwellness.com/tools/ (DIVELUX Wellness, Irvine, California).

For general education only, not medical advice.
"""
from __future__ import annotations  # Python 3.7+

import json
import math

__all__ = ["ice_needed", "tub_volume", "f_to_c", "c_to_f"]
__version__ = "1.0.0"

GAL_L = 3.785411784      # liters per US gallon
LB_KG = 0.45359237       # kg per pound
IN3_PER_GAL = 231.0      # cubic inches per US gallon
LB_PER_GAL = 8.345       # pounds of water per US gallon (approx.)
C_WATER = 4.18           # kJ/kg/°C, specific heat of liquid water
C_ICE = 2.05             # kJ/kg/°C, specific heat of ice
L_FUSION = 333.55        # kJ/kg, latent heat of melting ice
KJ_PER_BTU = 1.05506


def f_to_c(f: float) -> float:
    return (f - 32.0) * 5.0 / 9.0


def c_to_f(c: float) -> float:
    return c * 9.0 / 5.0 + 32.0


def ice_needed(volume: float, start: float, target: float, *, ice_temp: float | None = None,
               loss: float = 0.20, bag: float | None = None, price_per_bag: float | None = None,
               units: str = "us") -> dict:
    """Ice needed to cool `volume` of water from `start` to `target`.

    `ice_temp` defaults to 25 °F (-3.9 °C).

    units="us": volume in gallons, temperatures in °F, bag size in lb, ice in lb.
    units="metric": volume in liters, temperatures in °C, bag size in kg, ice in kg.
    `loss` is an allowance for heat gained from the tub, air and your body (default 0.20 = 20 %, as in the web calculator).
    Energy balance: water heat removed = ice warming to 0 °C + melting + meltwater warming to target.
    """
    us = _units(units)
    if not volume > 0:
        raise ValueError("volume must be positive")
    t1 = f_to_c(start) if us else float(start)
    t2 = f_to_c(target) if us else float(target)
    if ice_temp is None:
        ti = f_to_c(25.0)  # bagged ice from a store freezer, about 25 °F (web calculator default)
    else:
        ti = f_to_c(ice_temp) if us else float(ice_temp)
    if t2 >= t1:
        raise ValueError("target must be colder than the starting water")
    ti = min(ti, 0.0)
    kg_water = volume * GAL_L if us else float(volume)
    q_kj = kg_water * C_WATER * (t1 - t2) * (1 + max(0.0, loss))
    per_kg_ice = C_ICE * (0 - ti) + L_FUSION + C_WATER * max(t2, 0.0)
    ice_kg = q_kj / per_kg_ice
    ice = ice_kg / LB_KG if us else ice_kg
    out = {
        "ice": ice,
        "ice_unit": "lb" if us else "kg",
        "heat_kj": q_kj,
        "heat_btu": q_kj / KJ_PER_BTU,
        "water_rise": ice_kg / GAL_L if us else ice_kg,
        "water_rise_unit": "gal" if us else "L",
        "below_ice_limit": t2 <= 0.5,
        "bags": None,
        "cost": None,
    }
    if bag and bag > 0:
        out["bags"] = math.ceil(ice / bag)
        if price_per_bag is not None and price_per_bag >= 0:
            out["cost"] = round(out["bags"] * price_per_bag, 2)
    return out


def tub_volume(shape: str, height: float, water_depth: float, *, diameter: float | None = None,
               length: float | None = None, width: float | None = None, body_weight: float = 0.0,
               units: str = "us") -> dict:
    """Volume, fill line, water weight and floor load of a round, rect or oval tub.

    units="us": inches, pounds, gallons. units="metric": centimeters, kilograms, liters.
    `water_depth` is the depth you want with you sitting in it; the body displaces about 0.9 × its weight.
    """
    us = _units(units)
    if shape == "round":
        area = math.pi * (diameter or 0) ** 2 / 4
    elif shape == "rect":
        area = (length or 0) * (width or 0)
    elif shape == "oval":
        area = math.pi * (length or 0) * (width or 0) / 4
    else:
        raise ValueError("shape must be 'round', 'rect' or 'oval'")
    if not (area > 0 and height > 0 and water_depth > 0):
        raise ValueError("dimensions must be positive")
    to_vol = (lambda x: x / IN3_PER_GAL) if us else (lambda x: x / 1000.0)
    brim = to_vol(area * height)
    full = to_vol(area * water_depth)
    disp = 0.9 * body_weight / LB_PER_GAL if us else 0.9 * body_weight
    fill = full - disp
    if fill <= 0:
        raise ValueError("water depth is too low for this body weight")
    fill_depth = fill * (IN3_PER_GAL if us else 1000.0) / area
    weight = fill * LB_PER_GAL if us else fill
    footprint = area / 144.0 if us else area / 10000.0
    return {
        "brim": brim,
        "fill": fill,
        "fill_depth": fill_depth,
        "displaced": disp,
        "water_weight": weight,
        "floor_load": (weight + body_weight) / footprint,
        "volume_unit": "gal" if us else "L",
        "length_unit": "in" if us else "cm",
        "weight_unit": "lb" if us else "kg",
        "load_unit": "lb/ft2" if us else "kg/m2",
        "overflow": water_depth > height,
    }


def _units(u: str) -> bool:
    if u not in ("us", "metric"):
        raise ValueError("units must be 'us' or 'metric'")
    return u == "us"
