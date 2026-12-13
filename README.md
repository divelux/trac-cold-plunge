# TracColdPlunge — ice and tub volume macros for Trac

> Made by **DIVELUX Wellness** ([diveluxwellness.com](https://diveluxwellness.com/)) — a US store for portable cold plunge tubs, water chillers, portable saunas and red light therapy. Free tools: [diveluxwellness.com/tools](https://diveluxwellness.com/tools/).

Two [Trac](https://trac.edgewall.org/) wiki macros for teams and clubs that
keep notes on a cold plunge or ice bath (a gym, a sports team, a build log):

| Macro | Shows |
|---|---|
| `[[PlungeIce(100,60,50,bag=10)]]` | ice needed to cool 100 gal from 60 °F to 50 °F: **about 61 lb of ice (7 bags of 10 lb)** |
| `[[PlungeTub(rect,length=60,width=28,height=26,depth=22,body=170)]]` | water to pour (**142 gal**), brim volume, water weight and floor load |

Computed when the page is shown; plain HTML, no JavaScript, no network, no
dependencies besides Trac.

## Install

```
pip install git+https://github.com/divelux/trac-cold-plunge.git
```

or build an egg/wheel and drop it into your environment's `plugins/`
folder. Enable it in `trac.ini`:

```ini
[components]
tracplunge.* = enabled
```

Optional styling: add `tracplunge.css` to your site style.

## Arguments

`PlungeIce`: `gallons`, `from`, `to` (first three values or by name),
`unit=us|metric` (gal/°F/lb or L/°C/kg), `bag` (bag size), `loss` (extra
heat allowance in %, default 20).

`PlungeTub`: shape (`rect`, `round`/`barrel` with `diameter`, `oval` with
`length` and `width`), `height` (inside height), `depth` (water level while
seated), `body` (bather weight), `unit=us|metric` (inches/lb or cm/kg).

## Method

Heat balance with the latent heat of ice (333.55 kJ/kg), the specific heat
of water (4.18 kJ/(kg·K)) and ice (2.05 kJ/(kg·K)), plus a loss allowance
for heat from the air, the tub and the bather. Ice alone cannot take water
much below about 33 °F (0.5 °C); the macro says so. A seated adult
displaces about 0.9 of their weight in water. Estimates for planning.

`tracplunge/calc.py` is vendored from the PyPI package `coldplunge-calc`
1.0.0, the same math as the free calculators at
[DIVELUX Wellness](https://diveluxwellness.com/tools/).

## Tests

```
python -m unittest discover -s tests -t .
```

`tests/test_reference.py` checks the math against the JavaScript original
(npm `cold-plunge-calc`) on 40 000 cases; `tests/test_macros.py` renders the
macros through Trac's wiki formatter. Checked with Trac 1.6 on Python 3.12.

## Safety

For general education only, not medical advice. Talk to your doctor before
cold or heat exposure, especially if you have a heart condition, high blood
pressure, are pregnant, or have Raynaud's.

Written with the help of an AI coding assistant (Claude, by Anthropic) and
checked by the tests above. MIT licence, © 2026 DIVELUX Inc.
