# Hand-built line icons, 64x64, black stroke + one red accent. Warehouse-label motif.
S = 'fill="none" stroke="#111" stroke-width="2.25" stroke-linecap="square" stroke-linejoin="miter"'
R = '#d71920'
def svg(body, vb="0 0 64 64", cls="ico"):
    return f'<svg class="{cls}" viewBox="{vb}" aria-hidden="true">{body}</svg>'
ICONS = {
 "expired": svg(f'<g {S}><path d="M10 22 32 12l22 10v24L32 56 10 46z"/><path d="M10 22l22 10 22-10M32 32v24"/><path d="M16 34l10 4.5M16 40l7 3.2"/></g>'
               f'<g transform="rotate(-14 46 44)"><rect x="34" y="38" width="26" height="12" fill="#fff" stroke="{R}" stroke-width="2.25"/><text x="47" y="47.5" text-anchor="middle" font-family="ui-monospace,Menlo,monospace" font-size="8" font-weight="700" fill="{R}">EXP</text></g>'),
 "recall": svg(f'<g {S}><path d="M14 10h28v44H14z"/><path d="M20 20h16M20 27h16M20 34h9"/></g>'
               f'<path d="M20 41h8" stroke="{R}" stroke-width="2.25"/>'
               f'<g {S}><circle cx="42" cy="40" r="9" fill="#fff"/><path d="M48.5 46.5 56 54"/></g>'),
 "shortage": svg(f'<g {S}><path d="M12 8h32l8 8v40H12z"/><path d="M44 8v8h8"/><path d="M19 22h8M31 22h14M19 30h8M31 30h14M19 46h8M31 46h14"/></g>'
               f'<path d="M17 35h30v6H17z" fill="none" stroke="{R}" stroke-width="2" stroke-dasharray="3 2.5"/>'),
 "mismatch": svg(f'<g {S}><path d="M8 50h20V38H8zM8 38h20V26H8zM36 50h20V38H36z"/><path d="M14 44h8M42 44h8M14 32h8"/><path d="M4 54h56"/></g>'
               f'<path d="M38 22h16M38 28h16M50 16 42 34" stroke="{R}" stroke-width="2.25" fill="none"/>'),
 "scattered": svg(f'<g {S}><path d="M8 16h22v28H8z" transform="rotate(-8 19 30)"/><path d="M34 12h22v28H34z" transform="rotate(6 45 26)"/><path d="M20 30h24v26H20z" fill="#fff"/><path d="M26 38h12M26 44h12M26 50h7"/></g>'
               f'<circle cx="44" cy="30" r="3" fill="{R}"/>'),
 "reorder": svg(f'<g {S}><path d="M8 8v48h50"/><path d="M14 20l9 6 8-3 9 12 8 4 6 9"/></g>'
               f'<path d="M8 38h50" stroke="{R}" stroke-width="2" stroke-dasharray="4 3"/>'),
 "sheet": svg(f'<g {S}><path d="M8 10h48v44H8z"/><path d="M8 32h48M8 43h48M24 22v32M40 22v32"/></g>'
               f'<path d="M8 10h48v12H8z" fill="{R}"/>'),
 "stack": svg(f'<g {S}><path d="M16 8h36v40H16z"/><path d="M10 14v40h36"/><path d="M24 18h20M24 26h20M24 34h12"/></g>'
               f'<path d="M24 34h12" stroke="{R}" stroke-width="2.25"/>'),
 "gauge": svg(f'<g {S}><path d="M8 44a24 24 0 0 1 48 0"/><path d="M14 44h-4M54 44h-4M32 24v-4M17.5 29.5l-3-3M46.5 29.5l3-3"/><path d="M4 52h56"/></g>'
               f'<path d="M32 44 44 30" stroke="{R}" stroke-width="3" stroke-linecap="square"/><circle cx="32" cy="44" r="3" fill="#111"/>'),
}
MONO = 'font-family="ui-monospace,Menlo,Consolas,monospace"'
def label(x, y, lot, exp, red=False):
    c = R if red else "#111"
    return (f'<g><rect x="{x}" y="{y}" width="62" height="30" fill="#fff" stroke="{c}" stroke-width="1.75"/>'
            f'<text x="{x+6}" y="{y+12}" {MONO} font-size="8.5" font-weight="700" fill="{c}">LOT {lot}</text>'
            f'<text x="{x+6}" y="{y+24}" {MONO} font-size="8.5" fill="{c}">EXP {exp}</text></g>')
def box(x, y, w, h, lot, exp, red=False):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#e9e9e9" stroke="#111" stroke-width="2.25"/>'
            f'<path d="M{x+w/2-8} {y}v14h16v-14" fill="none" stroke="#111" stroke-width="1.5"/>'
            + label(x + (w-62)/2, y + h - 40, lot, exp, red))
HERO = {
 "lot-fefo": svg(
   f'<path d="M20 120h340M20 236h340" stroke="#111" stroke-width="3"/><path d="M28 120v124M352 120v124" stroke="#111" stroke-width="3"/>'
   + box(44, 36, 92, 84, "A0912", "02/27", True) + box(146, 50, 92, 70, "A1104", "06/27") + box(248, 42, 92, 78, "A1201", "09/27")
   + box(60, 160, 92, 76, "B0330", "11/27") + box(166, 150, 92, 86, "B0415", "01/28") + box(268, 166, 76, 70, "B0502", "03/28")
   + f'<path d="M90 20h74" stroke="{R}" stroke-width="2.5"/><path d="M90 20v12" stroke="{R}" stroke-width="2.5"/><path d="M84 26l6 8 6-8" fill="none" stroke="{R}" stroke-width="2.5"/>'
   + f'<text x="170" y="24" {MONO} font-size="11" font-weight="700" fill="{R}">หยิบก่อน · FEFO</text>',
   vb="0 0 380 260", cls="hero-art"),
 "peak-flow": svg(
   f'<g fill="none" stroke="#111" stroke-width="2.25"><path d="M24 40h120v150H24z"/><path d="M36 40v150"/><path d="M50 70h80M50 90h80M50 110h80M50 130h80M50 150h50"/></g>'
   f'<text x="50" y="62" {MONO} font-size="10" font-weight="700" fill="#111">บัญชี</text>'
   f'<path d="M144 115h70" stroke="{R}" stroke-width="2.5" stroke-dasharray="6 4"/><path d="M206 108l9 7-9 7" fill="none" stroke="{R}" stroke-width="2.5"/>'
   f'<rect x="150" y="128" width="58" height="22" fill="{R}"/><text x="179" y="143" text-anchor="middle" {MONO} font-size="10" font-weight="700" fill="#fff">TH8</text>'
   f'<path d="M220 226h140" stroke="#111" stroke-width="3"/>'
   + box(228, 150, 62, 76, "", "", False).replace('<g><rect', '<g style="display:none"><rect') + box(296, 160, 58, 66, "", "", False).replace('<g><rect', '<g style="display:none"><rect')
   + box(244, 84, 92, 66, "C2201", "—")
   + f'<text x="228" y="250" {MONO} font-size="10" fill="#111">สต็อก · ออเดอร์ · จัดซื้อ</text>',
   vb="0 0 380 260", cls="hero-art"),
}
