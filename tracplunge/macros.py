# -*- coding: utf-8 -*-
"""PlungeIce and PlungeTub wiki macros for Trac.

Copyright (c) 2026 DIVELUX Inc. MIT License (see LICENSE).
https://github.com/divelux/trac-cold-plunge
"""
from trac.util.html import tag
from trac.wiki.api import parse_args
from trac.wiki.formatter import MacroError
from trac.wiki.macros import WikiMacroBase

from tracplunge import fmt


def _render(css, label, f):
    return tag.div(
        tag.p(label, tag.strong(f['answer']), class_=css + '-answer'),
        tag.p(f['details'], class_=css + '-details'),
        [tag.p(tag.strong(n), class_=css + '-warning') for n in f['notes']],
        tag.p(tag.em(f['source']), class_=css + '-note'),
        class_=css)


class PlungeIceMacro(WikiMacroBase):
    _description = """Shows how much ice it takes to cool a cold plunge or ice
bath from one temperature to another, worked out when the page is shown.

{{{
[[PlungeIce(100,60,50)]]
[[PlungeIce(gallons=100,from=60,to=50,bag=10)]]
[[PlungeIce(liters=400,from=16,to=10,unit=metric)]]
}}}

Arguments: `gallons` (or `liters` with `unit=metric`), `from` and `to`
(°F, or °C with `unit=metric`) as the first three values or by name;
`bag` = bag size in lb or kg; `loss` = extra heat allowance in % (default 20).

Heat balance with the latent heat of ice; an estimate for planning, not a
measurement. General education only, not medical advice.
"""

    def expand_macro(self, formatter, name, content, args=None):
        largs, kwargs = parse_args(content or '')
        try:
            f = fmt.ice([a.strip() for a in largs if a.strip()], kwargs)
        except fmt.PlungeError as e:
            raise MacroError(str(e))
        return _render('plungeice', 'Ice for the plunge: ', f)


class PlungeTubMacro(WikiMacroBase):
    _description = """Shows how much water a cold plunge tub holds, how much to
pour so the level is right once you sit in it, and the load on the floor.

{{{
[[PlungeTub(rect,length=60,width=28,height=26,depth=22,body=170)]]
[[PlungeTub(barrel,diameter=80,height=70,depth=60,body=75,unit=metric)]]
}}}

Arguments: the shape (`rect`, `round`/`barrel` with `diameter`, `oval`
with `length` and `width`); `height` = inside height; `depth` = water level
you want while sitting in it; `body` = bather weight (optional);
`unit` = `us` (inches, lb; default) or `metric` (cm, kg).
"""

    def expand_macro(self, formatter, name, content, args=None):
        largs, kwargs = parse_args(content or '')
        try:
            f = fmt.tub([a.strip() for a in largs if a.strip()], kwargs)
        except fmt.PlungeError as e:
            raise MacroError(str(e))
        return _render('plungetub', 'Tub water: ', f)
