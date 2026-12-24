"""Detailed process analysis page (processes.html): nine processes from processes.txt.

Each process gets a hierarchy, an architecture diagram, five steps, who decides,
a worked example and its place in EA. Who-decides text comes from overview.FLOWS so
it always matches the home page; Forecast to Plan is not on the home page, so its
own ai/human/kpi lines are used.
"""
import html
import os
import re

import overview
from overview import DECIDES, MEASURED, PREPARES, pair

HERE = os.path.dirname(os.path.abspath(__file__))
REPEATED = {'node', 'step', 'stage', 'link'}


def split_pair(text):
    th, _, en = text.partition(' = ')
    return th.strip(), (en or th).strip()


def icon_pair(text):
    name, _, rest = text.partition(': ')
    return name.strip(), split_pair(rest)


def load():
    out = []
    for line in open(os.path.join(HERE, 'processes.txt'), encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('@'):
            slug, icon = line[1:].split()
            out.append(dict(slug=slug, icon=icon, **{k: [] for k in REPEATED}))
            continue
        key, value = line.split(': ', 1)
        if key in REPEATED:
            out[-1][key].append(value)
        else:
            out[-1][key] = value
    return [p for p in out if p['slug'] != 'links'], next(p for p in out if p['slug'] == 'links')['link']


PROCESSES, LINKS = load()
BY_SLUG = {p['slug']: p for p in PROCESSES}
FLOW = {f['slug']: f for f in overview.FLOWS}
assert set(FLOW) <= set(BY_SLUG), 'home page links to a process that has no analysis'

# Processes follow the order in processes.txt, three to a group; the home page uses the same order.
GROUPS = [('หาลูกค้าและสร้างรายได้', 'Win customers and earn'), ('เตรียมของให้พอขาย', 'Have enough to sell'),
          ('ดูแลหลังขายและงานหลังบ้าน', 'After-sales and back office')]
assert len(PROCESSES) == 3 * len(GROUPS)

LEVELS = [('L0', ('กระบวนการใหญ่', 'Macro process')), ('L1', ('กระบวนการ', 'Process')),
          ('L2', ('กระบวนการย่อย', 'Subprocess')), ('L3', ('กิจกรรม', 'Activity'))]
LINES = [('o', ('เส้นทางงาน', 'Operational flow'), ('งานและของ', 'Work and material')),
         ('f', ('เส้นทางข้อมูล', 'Information flow'), ('ข้อมูลและเอกสาร', 'Data and documents')),
         ('c', ('การควบคุมที่ผูกกัน', 'Control dependency'), ('นโยบาย กฎ และการตัดสินใจ', 'Policy, rules and decisions')),
         ('v', ('สายธารคุณค่า', 'Value stream'), ('ตั้งแต่ต้นจนจบ', 'End to end'))]
EA = [('ธุรกิจ', 'Business'), ('ข้อมูล', 'Data'), ('แอปพลิเคชัน', 'Application'), ('เทคโนโลยี', 'Technology')]
ADM = [('A', ('วิสัยทัศน์', 'Architecture vision')), ('B', ('สถาปัตยกรรมธุรกิจ', 'Business architecture')),
       ('C–D', ('ข้อมูล แอป เทคโนโลยี', 'Data, application, technology')),
       ('E–F', ('ทางเลือกและแผนย้าย', 'Solutions and migration')), ('G–H', ('กำกับและดูแลต่อ', 'Governance and change'))]

# Line coordinates on a 600x450 canvas. Control lines to the centre run beside the others.
EDGES = {
    'top-left': [(228, 56, 152, 96)], 'top-right': [(372, 56, 448, 96)],
    'left-mid': [(92, 168, 134, 214)], 'right-mid': [(508, 168, 466, 214)],
    'left-bl': [(50, 168, 112, 338)], 'right-br': [(550, 168, 488, 338)], 'bl-br': [(222, 382, 378, 382)],
    'top-mid': [(300, 92, 300, 184)], 'bl-mid': [(206, 292, 168, 338)], 'br-mid': [(396, 292, 436, 338)],
}
CONTROL_EDGES = {'top-mid': [(262, 92, 212, 184), (338, 92, 388, 184)],
                 'bl-mid': [(286, 296, 216, 344)], 'br-mid': [(314, 296, 386, 344)]}

used_icons = set()


def ico(name):
    used_icons.add(name)
    return f'<svg class="mi" aria-hidden="true"><use href="#i-{name}"/></svg>'


def boxes(line):
    return ''.join(f'<div>{ico(i)}<span>{pair(t)}</span></div>' for i, t in map(icon_pair, line.split(' | ')))


def hierarchy(p):
    rows = [f'<div>{ico(p["icon"])}<span>{pair(split_pair(p["name"]))}</span></div>', *(boxes(p[k]) for k in ('l1', 'l2', 'l3'))]
    return ''.join(f'<div class="lv lv{n}"><p><b>{code}</b>{pair(label)}</p><div class="bx" style="--n:{row.count("<div>")}">{row}</div></div>'
                   for n, ((code, label), row) in enumerate(zip(LEVELS, rows)))


def network(p):
    lines = ''
    for edge in p['edges'].split():
        where, kinds = edge.split(':')
        for kind in kinds:
            for x1, y1, x2, y2 in (CONTROL_EDGES if kind == 'c' else {}).get(where, EDGES[where]):
                lines += (f'<path class="e-{kind}" d="M{x1} {y1}L{x2} {y2}" '
                          f'marker-start="url(#m-{kind})" marker-end="url(#m-{kind})"/>')
    nodes = ''.join(f'<div class="nd nd-{pos}">{ico(i)}<span>{pair(t)}</span></div>' for pos, _, i, t, _ in map(node, p['node']))
    stream = ''.join(f'<p>{ico(i)}<span>{pair(t)}</span></p>' for i, t in map(icon_pair, p['l1'].split(' | ')))
    return (f'<div class="net"><svg class="wires" viewBox="0 0 600 450" preserveAspectRatio="none" aria-hidden="true">{lines}</svg>'
            f'{nodes}<div class="vs">{stream}</div></div>')


def node(value):
    head, carries = value.split(' | ')
    pos, kind, rest = head.split(' ', 2)
    icon, title = icon_pair(rest)
    return pos, kind, icon, title, split_pair(carries)


def legend():
    return '<ul class="lg">' + ''.join(f'<li><i class="k-{k}"></i><span><b>{pair(a)}</b>{pair(b)}</span></li>' for k, a, b in LINES) + '</ul>'


def steps(p):
    out = ''
    for n, value in enumerate(p['step'], 1):
        head, tools, text = value.split(' | ')
        icon, title = icon_pair(head)
        out += (f'<li><p class="sh"><b>{n}</b>{ico(icon)}</p><h4>{pair(title)}</h4><small>{html.escape(tools)}</small>'
                f'<p>{pair(split_pair(text))}</p></li>')
    return f'<ol class="s5">{out}</ol>'


def roles(p):
    f = FLOW.get(p['slug']) or {k: split_pair(p[k]) for k in ('ai', 'human', 'kpi')}
    return '<div class="rl">' + ''.join(
        f'<div{cls}><h4>{pair(k)}</h4><p>{pair(v)}</p></div>'
        for cls, k, v in (('', PREPARES, f['ai']), (' class="who"', DECIDES, f['human']), ('', MEASURED, f['kpi']))) + '</div>'


def through_ea(p):
    who, gets, result = (pair(split_pair(x)) for x in p['value'].split(' | '))
    stages = ''
    for value in p['stage']:
        name, *caps = value.split(' | ')
        stages += f'<div><h5>{pair(split_pair(name))}</h5>' + ''.join(
            f'<p class="hot">{pair(split_pair(c[1:]))}<em>{pair(("คอขวด", "Bottleneck"))}</em></p>' if c[0] == '*'
            else f'<p>{pair(split_pair(c))}</p>' for c in caps) + '</div>'
    layers = ''.join(f'<div><dt>{pair(k)}</dt><dd>{pair(split_pair(v))}</dd></div>' for k, v in zip(EA, p['layers'].split(' | ')))
    adm = ''.join(f'<li><b>{code}</b><div><strong>{pair(k)}</strong><p>{pair(split_pair(v))}</p></div></li>'
                  for (code, k), v in zip(ADM, p['adm'].split(' | ')))
    return (f'<div class="ea"><div class="ea-b"><h4>BIZBOK · Business Architecture</h4>'
            f'<div class="vl"><p>{who}</p><p><b>{gets}</b></p><p>{result}</p></div><div class="cm">{stages}</div>'
            f'<p class="inf">{ico("database")}<span><b>{pair(("ข้อมูลธุรกิจ", "Information"))}</b>{pair(split_pair(p["info"]))}</span></p></div>'
            f'<div><h4>{pair(("EA สี่ชั้น", "EA, four layers"))}</h4><dl>{layers}</dl></div>'
            f'<div><h4>{pair(("TOGAF ADM แต่ละช่วงทำอะไร", "TOGAF ADM, phase by phase"))}</h4><ol>{adm}</ol></div></div>')


def article(n, p):
    prev, nxt = PROCESSES[n - 1], PROCESSES[(n + 1) % len(PROCESSES)]
    carries = ''.join(f'<li><i class="k-{kind}"></i><b>{pair(title)}</b><span>{pair(text)}</span></li>'
                      for _, kind, _, title, text in map(node, p['node']))
    example = ''.join(f'<li{cls}>{ico(i)}<span>{before}{pair(split_pair(p[k]))}</span></li>' for k, i, cls, before in (
        ('fast', 'bolt', '', ''), ('jam', 'warning', ' class="hot"', ''), ('ask', 'help', ' class="q"', ''),
        ('measure', 'straighten', '', f'<b>{pair(("วัดที่ปลายทาง", "Measure at the end"))}</b>')))
    notes = ''.join(f'<p>{ico(i)}<span><b>{pair(t)}</b>{pair(split_pair(p[k]))}</span></p>' for k, i, t in (
        ('see', 'visibility', ('เห็นงานตลอดเส้น', 'End-to-end visibility')),
        ('alert', 'notification_important', ('จัดการข้อผิดพลาดและกรณีพิเศษ', 'Errors and exceptions'))))
    return f'''<article class="proc" id="{p["slug"]}">
<h2 class="ph"><b>{n + 1}</b>{ico(p["icon"])}<span>{pair(split_pair(p["name"]))}</span></h2>
<div class="two">
 <div class="pn"><h3 class="cap">{pair(("ลำดับชั้นกระบวนการ", "Process hierarchy"))}</h3><p class="sb">{pair(("มุมแตกย่อย: งานนี้มีอะไรอยู่ข้างใน", "Decomposition view: what is inside the work"))}</p>{hierarchy(p)}</div>
 <div class="pn"><h3 class="cap red">{pair(("สถาปัตยกรรมกระบวนการ", "Process architecture"))}</h3><p class="sb">{pair(("มุมระบบที่พึ่งพากัน: งานนี้ต้องรอใคร", "Interdependent system view: who the work depends on"))}</p>{network(p)}</div>
</div>{legend()}
<h3 class="st">{pair(("งานวิ่งผ่าน 5 ขั้น", "The work runs through five steps"))}</h3>{steps(p)}<div class="nt">{notes}</div>{roles(p)}
<div class="two ex">
 <div><h3 class="st">{pair(("แต่ละเส้นส่งอะไร", "What each line carries"))}</h3><ul class="dp">{carries}</ul></div>
 <div><h3 class="st">{pair(("เร่งจุดเดียว งานไปกองที่อื่น (ตัวเลขสมมติ)", "Speed up one spot, work piles up elsewhere (made-up numbers)"))}</h3><ol class="xs">{example}</ol></div>
</div>
<h3 class="st">{pair(("เส้นเดียวกันในสายตา EA", "The same process through EA eyes"))}</h3>{through_ea(p)}
<nav class="pg"><a href="#{prev["slug"]}">← <span>{pair(split_pair(prev["short"]))}</span></a><a href="#{nxt["slug"]}"><span>{pair(split_pair(nxt["short"]))}</span> →</a></nav>
</article>'''


def picker():
    out = ''
    for g, title in enumerate(GROUPS):
        items = ''.join(f'<a href="#{p["slug"]}" data-proc="{p["slug"]}"><b>{n + 1}</b>{ico(p["icon"])}<span>{pair(split_pair(p["short"]))}</span></a>'
                        for n, p in enumerate(PROCESSES) if n // 3 == g)
        out += f'<p>{pair(title)}</p><div>{items}</div>'
    return f'<nav class="pk" aria-label="เลือกกระบวนการ / Choose a process">{out}</nav>'


def articles():
    return '\n'.join(article(n, p) for n, p in enumerate(PROCESSES))


def links():
    out = ''
    for value in LINKS:
        a, b, text = value.split(' ', 2)
        ends = [f'<a href="#{s}">{pair(split_pair(BY_SLUG[s]["short"]))}</a>' for s in (a, b)]
        out += f'<li><div>{ends[0]}<i>→</i>{ends[1]}</div><p>{pair(split_pair(text))}</p></li>'
    return f'<ul class="lk">{out}</ul>'


def symbols(names):
    """SVG <symbol> elements for the named icons."""
    found = dict(re.findall(r'(?=<symbol id="i-(\w+)")(<symbol.*?</symbol>)', open(os.path.join(HERE, 'symbols.svg'), encoding='utf-8').read()))
    missing = set(names) - set(found)
    assert not missing, f'add to symbols.svg: {missing}'
    return ''.join(found[i] for i in sorted(names))


def sprite():
    """Inline icon sprite: only the icons used so far, so call this last."""
    markers = ''.join(f'<marker id="m-{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
                      f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for k, c in (('o', '#111'), ('f', '#C8373A'), ('c', '#7a7d83')))
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{markers}{symbols(used_icons)}</defs></svg>'
