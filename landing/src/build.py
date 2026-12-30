import json, html, sys, re
FOUNDER = "นัฐพงษ์ มหามาตร · ผู้ร่วมก่อตั้ง TH8"  # ชื่อและตำแหน่งที่แสดงบนเว็บ
FOUNDER_EN = "Nattapong · Co-founder, TH8"
import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from icons import ICONS, HERO
from mocks import MOCK
import overview, processes, engine, engine_v2, pilot, teams, technical
OUT = sys.argv[1]
FORM_ENDPOINT = "https://script.google.com/macros/s/AKfycbw97MvbP4EjsWU2UyLyUuiYa9sHq_eTsoR98ynP1Cu_Y4OqT5ozF0isxBefYTRVPLyo/exec"  # URL ที่ลงท้าย /exec จาก Google Apps Script (ดู landing/form/README.md)
BASE_URL = "https://th8ai.wisejai.co/"
def og(title, desc, page):
    t, d = html.escape(title), html.escape(desc)
    return (f'<meta property="og:type" content="website"><meta property="og:locale" content="th_TH"><meta property="og:site_name" content="TH8">\n'
            f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">\n'
            f'<meta property="og:url" content="{BASE_URL}{page}"><meta property="og:image" content="{BASE_URL}img/share.png">\n'
            f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">')

QUIZ = [
 ("ข้อมูลหลัก", "รหัสสินค้า ราคา และข้อมูลลูกค้าอยู่ที่เดียว ทุกคนใช้ชุดเดียวกัน"),
 ("สต็อกและ lot", "ตามได้ว่าสินค้าล็อตไหนส่งให้ลูกค้ารายใด และหมดอายุเมื่อไร"),
 ("ขายและยืนยันของ", "ตอบลูกค้าได้ทันทีว่าส่งได้กี่ชิ้นและวันไหน"),
 ("จัดซื้อ", "มีจุดสั่งซื้อหรือ safety stock ที่คำนวณจากยอดขายจริง"),
 ("การอนุมัติ", "ส่วนลด เครดิต และใบสั่งซื้อเกินวงเงิน มีผู้อนุมัติและบันทึกไว้"),
 ("บัญชีและรายงาน", "ปิดงวดสต็อกกับบัญชีได้ตรงกันโดยไม่ต้องแก้ใน Excel"),
]

NICHES = {
 "lot-fefo": dict(
   title="ลดของหมดอายุ หยิบตาม FEFO ตามล็อตย้อนกลับได้ | TH8",
   tag="สำหรับผู้จัดจำหน่ายอาหาร เครื่องสำอาง อาหารเสริม และเวชภัณฑ์",
   h1="ของหมดอายุในคลังคือเงินที่หายไปเงียบ ๆ",
   lead="TH8 ช่วยผู้จัดจำหน่ายที่มีพนักงาน 20–200 คน หยิบของตาม FEFO ตามล็อตย้อนกลับเมื่อต้องเรียกคืน และรู้ว่ายืนยันกับลูกค้าได้เท่าไร โดยไม่ต้องเปลี่ยนโปรแกรมบัญชีทั้งระบบ",
   icons=["expired","recall","shortage"],
   pains=[("ของหมดอายุค้างคลัง","หยิบผิดล็อต ของล็อตเก่าค้างจนหมดอายุ ต้องตัดขาดทุนทุกไตรมาส"),
          ("Recall แล้วหาไม่เจอ","ลูกค้าหรือ อย. ถามว่าล็อตนี้ส่งไปที่ไหน ต้องไล่ Excel หลายไฟล์"),
          ("รับออเดอร์แล้วของไม่พอ","ยืนยันลูกค้าไปแล้วค่อยรู้ว่าของขาด ต้องโทรขอโทษและแบ่งส่ง")],
   primary="TH8-02-Lot-FEFO.xlsx", primary_name="Template Lot/FEFO",
   primary_desc="บันทึกล็อตและวันหมดอายุ แนะนำล็อตที่ควรหยิบก่อน และสรุปมูลค่าใกล้หมดอายุ",
   offer="Pilot สำหรับผู้จัดจำหน่าย 3 รายแรก: ติดตั้ง lot/FEFO, ATP และการอนุมัติบน ERP แบบ open source พร้อมวัดมูลค่าของหมดอายุก่อนและหลัง",
 ),
 "peak-flow": dict(
   title="ใช้ PEAK หรือ FlowAccount อยู่ แต่สต็อกเริ่มคุมไม่อยู่? | TH8",
   tag="สำหรับธุรกิจซื้อมาขายไปที่มีสต็อกและใช้ PEAK หรือ FlowAccount",
   h1="บัญชีไม่ต้องเปลี่ยน แค่เพิ่มชั้นคุมสต็อกและออเดอร์",
   lead="โปรแกรมบัญชีออนไลน์ทำบัญชีและภาษีได้ดี แต่ไม่ได้ออกแบบมาตอบว่าส่งได้กี่ชิ้น ของขาดแล้วทำอะไร หรือใครอนุมัติส่วนลด TH8 วางชั้นงานปฏิบัติการต่อบนระบบที่คุณใช้อยู่",
   icons=["mismatch","scattered","reorder"],
   pains=[("สต็อกในระบบไม่ตรงของจริง","ต้องนับใหม่ทุกเดือน และทีมขายไม่กล้าเชื่อตัวเลขในระบบ"),
          ("ข้อมูลกระจายหลายไฟล์","ออเดอร์อยู่ LINE สต็อกอยู่ Excel บัญชีอยู่ PEAK กว่าจะรวมได้ก็สายไป"),
          ("ไม่รู้ว่าควรสั่งซื้อเมื่อไร","สั่งตามความรู้สึก บางตัวล้น บางตัวขาด")],
   primary="TH8-01-ATP-ของขาด.xlsx", primary_name="Template ATP และของขาด",
   primary_desc="ดูว่ายืนยันออเดอร์ได้เท่าไรจากสต็อกและ PO ที่กำลังเข้า และสรุปของขาดราย SKU",
   offer="Pilot สำหรับ 3 รายแรก: เชื่อมสต็อก ออเดอร์ และการสั่งซื้อเข้ากับ PEAK หรือ FlowAccount ที่ใช้อยู่ พร้อมวัด fill rate ก่อนและหลัง",
 ),
}
ALL_T = [("TH8-01-ATP-ของขาด.xlsx","ATP และของขาด"),("TH8-02-Lot-FEFO.xlsx","Lot/FEFO"),("TH8-03-Safety-Stock-จุดสั่งซื้อ.xlsx","Safety stock และจุดสั่งซื้อ")]

TPL = open(os.path.join(HERE,'page.html'), encoding='utf-8').read()
e = html.escape
for key, n in NICHES.items():
    pains = "".join(f'<div class="cell"><span class="num">0{i+1}</span>{ICONS[ic]}<h3>{e(a)}</h3><p>{e(b)}</p></div>' for i,((a,b),ic) in enumerate(zip(n["pains"],n["icons"])))
    quiz = json.dumps([{"dim":d,"q":q} for d,q in QUIZ], ensure_ascii=False)
    others = "".join(f'<li>{e(nm)}</li>' for f,nm in ALL_T if f != n["primary"])
    page = TPL
    for k,v in {"TITLE":e(n["title"]),"TAG":e(n["tag"]),"H1":e(n["h1"]),"LEAD":e(n["lead"]),"PAINS":pains,
                "PRIMARY_NAME":e(n["primary_name"]),"PRIMARY_DESC":e(n["primary_desc"]),"OTHERS":others,
                "QUIZ":quiz,"OG":og(n["title"],n["lead"],key+".html"),"FORM_ENDPOINT":json.dumps(FORM_ENDPOINT),"OFFER":e(n["offer"]),"NICHE":key,"FOUNDER":e(FOUNDER),"FOUNDER_IMG":{"lot-fefo":"founder-tablet.webp","peak-flow":"founder-hand.webp"}[key],"HERO":MOCK[key],"ART":HERO[key],"I_SHEET":ICONS["sheet"],"I_STACK":ICONS["stack"],"I_GAUGE":ICONS["gauge"],
                "TEMPLATES":json.dumps([f for f,_ in ALL_T], ensure_ascii=False)}.items():
        page = page.replace("{{"+k+"}}", v)
    assert "{{" not in page
    open(f"{OUT}/{key}.html","w",encoding="utf-8").write(page)
    print("wrote", key)

# ---- home page (index.html), shares CSS, logo and footer with the landing pages
src = open(os.path.join(HERE,'page.html'),encoding='utf-8').read()
css = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
logo = re.search(r'(<svg class="logo".*?</svg>)', src, re.S).group(1)
footer = re.search(r'(<footer>.*?</footer>)', src, re.S).group(1)
home = open(os.path.join(HERE,'home.html'),encoding='utf-8').read()
HOME_DESC = re.search(r'<meta name="description" content="([^"]*)"', home).group(1)
home_footer = footer  # the footer is shared with Thai-only pages, so only the home copy gets English
for th, en in {"AI ที่วัดผลได้ สำหรับองค์กรไทย":"Measurable AI for Thai organisations",
               "เริ่มจาก value stream เดียว วัดก่อนและหลัง เห็นผลแล้วค่อยขยาย":"Start with one value stream, measure before and after, then expand",
               "ประกาศความเป็นส่วนตัว":"Privacy notice (in Thai)","ติดตามเพจ TH8 บน Facebook":"Follow TH8 on Facebook"}.items():
    assert th in home_footer, th
    home_footer = home_footer.replace(th, f"[[{th}||{en}]]")
# technical.html: one quiet link in the home page footer only, not in any menu (owner's request)
privacy = '[[ประกาศความเป็นส่วนตัว||Privacy notice (in Thai)]]</a><br>'
assert home_footer.count(privacy) == 1
front_footer = home_footer.replace(privacy, privacy + '<a href="technical.html" style="color:#9a9a9a;text-decoration:none">[[เอกสารเทคนิค||Technical brief]]</a><br>')
for k,v in {"OG":og("TH8 · AI ที่วัดผลได้ สำหรับองค์กรไทย",html.unescape(HOME_DESC),""),"CSS":css,"FOUNDER":html.escape(FOUNDER),"FOUNDER_EN":html.escape(FOUNDER_EN),"LAYERS":overview.layers(),"FLOWS":overview.flows(),"DNA":overview.dna(),"LOGO":logo,"FOOTER":front_footer,"I_EXPIRED":ICONS["expired"],"I_SHEET":ICONS["mismatch"]}.items():
    home = home.replace("{{"+k+"}}", v)
def bilingual(page):  # [[ไทย||English]]
    return re.sub(r"\[\[(.*?)\|\|(.*?)\]\]", r'<bdi lang="th">\1</bdi><bdi lang="en">\2</bdi>', page)
# the process page reuses the home page's language switch
lang_head = re.search(r'(<script>\n// Language:.*?</script>)', home, re.S).group(1)
lang_css = re.search(r'(/\* language: .*?)\n/\* layers, processes', home, re.S).group(1)
lang_js = re.search(r'(  function setLang.*?  setLang\(root\.lang\);)', home, re.S).group(1)
home = bilingual(home)
assert "{{" not in home and "[[" not in home
open(f"{OUT}/index.html","w",encoding="utf-8").write(home)
print("wrote index")

# ---- bilingual sub-pages, same header, footer and language switch as the home page
def subpage(name, parts):
    page = open(os.path.join(HERE,f'{name}.html'),encoding='utf-8').read()
    title = re.search(r'<title>([^<]*)</title>', page).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', page).group(1)
    for k,v in {"OG":og(html.unescape(title),html.unescape(desc),f"{name}.html"),"LANG_HEAD":lang_head,"LANG_CSS":lang_css,"LANG_JS":lang_js,"CSS":css,"LOGO":logo,"FOOTER":home_footer,**parts}.items():
        page = page.replace("{{"+k+"}}", v)
    page = bilingual(page)
    assert "{{" not in page and "[[" not in page
    open(f"{OUT}/{name}.html","w",encoding="utf-8").write(page)
    print("wrote", name)

processes.used_icons.update(re.findall(r'href="#i-(\w+)"', open(os.path.join(HERE,'processes.html'),encoding='utf-8').read()))
subpage("processes", {"PICKER":processes.picker(),"ARTICLES":processes.articles(),"LINKS":processes.links(),"SPRITE":processes.sprite()})
subpage("engine", {"NODES":engine.nodes(),"PANES":engine.panes(),"SPRITE":engine.sprite()})
subpage("engine-v2", {"NODES":engine_v2.nodes(),"PANES":engine_v2.panes(),"SPRITE":engine_v2.sprite()})
subpage("pilot", pilot.parts(open(os.path.join(HERE,'pilot.html'),encoding='utf-8').read()))
subpage("technical", technical.parts(open(os.path.join(HERE,'technical.html'),encoding='utf-8').read()))
subpage("teams", {"TREE":teams.tree(),"DETAILS":teams.details(),"SPRITE":teams.sprite()})

# ---- privacy notice
pv = open(os.path.join(HERE,'privacy.html'),encoding='utf-8').read()
for k,v in {"CSS":css,"LOGO":logo,"FOOTER":footer}.items():
    pv = pv.replace("{{"+k+"}}", v)
assert "{{" not in pv
open(f"{OUT}/privacy.html","w",encoding="utf-8").write(pv)
print("wrote privacy")
