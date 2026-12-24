"""New teams page (teams.html): 3 teams (layer 3) -> 6 new roles (layer 2) -> the roles people hold today (layer 1).

Text is (Thai, English). Teams, roles and their grouping follow the picture "How Roles Change With AI"
by Jonny Tooze, which cites Gartner. The order of the teams (who goes to the customer first), what each role covers, what AI prepares and what people decide are TH8's own.
"""
from overview import pair
from processes import symbols

TEAMS = [
    dict(slug='forward', when=('ไปก่อน · หางานที่คุ้มและวัดผลได้', 'Goes first · finds work worth doing and measures it'),
         name=('วิศวกรรมที่ลงไปอยู่กับหน้า⁠งาน', 'Forward-deployed engineering'),
         does=('ฝังตัวกับทีมธุรกิจ เปลี่ยน workflow AI ให้เป็นผลตอบแทน', 'Sits with business teams and turns AI workflows into a return'),
         owns=('ผลที่วัดเป็นเงินของงานหนึ่งเรื่อง', 'The money result of one job'),
         roles=[
             dict(slug='ai-analyst', icon='checklist', name=('นักวิเคราะห์ความต้องการ AI', 'AI requirements analyst'),
                  does=('แปลงงานจริงเป็นกติกา เคสทดสอบ และจุดที่ AI ต้องหยุดให้คนตัดสิน', 'Turns real work into rules, test cases and the points where AI must stop for a person'),
                  now=[
                      (('นักวิเคราะห์ธุรกิจ', 'Business analyst'), ('เก็บความต้องการ เขียนขั้นตอนงาน เชื่อมธุรกิจกับ IT', 'Gathers needs, writes up processes, links business and IT'),
                       ('ถอดบทสัมภาษณ์เป็นขั้นตอน และหาข้อที่ขัดกัน', 'Turns interviews into steps and finds what conflicts'), ('กติกาข้อไหนถูก และใครเป็นเจ้าของ', 'Which rule is right, and who owns it')),
                  ]),
             dict(slug='forward-engineer', icon='computer', name=('วิศวกรที่ลงไปอยู่กับหน้างาน', 'Forward-deployed engineer'),
                  does=('ต่อ AI เข้ากับระบบเดิมที่หน้างาน แก้จนทีมใช้ได้จริง และวัดผลก่อนหลัง', 'Connects AI to existing systems on site, adjusts it until the team really uses it, and measures before and after'),
                  now=[
                      (('หัวหน้าส่งมอบบริการ', 'Service delivery lead'), ('ดูแผนส่งมอบ ระดับบริการ และแก้ปัญหากับผู้ใช้', 'Runs delivery plans, service levels and issues with users'),
                       ('สรุปสถานะ และเตือนงานที่เสี่ยงช้า', 'Status summaries and alerts on work at risk'), ('รับปากอะไรกับธุรกิจ และเมื่อไร', 'What to promise the business, and when')),
                      (('สถาปนิกระบบ', 'Architect'), ('วางโครงระบบ การเชื่อมต่อ และมาตรฐาน', 'Sets system structure, integration and standards'),
                       ('ร่างผังการเชื่อมต่อ และเทียบทางเลือก', 'Draft integration maps and option comparisons'), ('โครงไหนรับได้ทั้งความเสี่ยงและต้นทุน', 'Which structure is acceptable on risk and cost')),
                  ]),
         ]),
    dict(slug='product', when=('ตามมา · สร้างสิ่งที่หน้างานต้องใช้', 'Comes next · builds what the work needs'),
         name=('วิศวกรรม product', 'Product engineering'),
         does=('สร้างและส่งมอบ product ที่ผู้ใช้ใช้ได้จริง ตั้งแต่ต้นจนจบร่วมกับ AI', 'Builds and ships user-ready products from start to finish with AI'),
         owns=('สิ่งที่ลูกค้าหรือพนักงานเปิดใช้', 'What customers or staff actually use'),
         roles=[
             dict(slug='product-engineer', icon='code', name=('วิศวกร product', 'Product engineer'),
                  does=('ถือโจทย์ของผู้ใช้และลงมือสร้างเอง ไม่ต้องส่งต่อระหว่างคนคิดกับคนทำ', 'Holds the user problem and builds the answer, with no handover between the person who plans and the person who builds'),
                  now=[
                      (('ผู้จัดการ product', 'Product manager'), ('คุยกับผู้ใช้ จัดลำดับงาน กำหนดว่าอะไรคือเสร็จ', 'Talks to users, sets priorities, defines what “done” means'),
                       ('สรุปเสียงผู้ใช้ และร่างรายการงาน', 'Summaries of user feedback and a draft work list'), ('ทำอะไรก่อน และอะไรไม่ทำ', 'What comes first, and what not to do')),
                      (('วิศวกรซอฟต์แวร์', 'Software engineers'), ('ออกแบบ เขียน และแก้โค้ด ส่งขึ้นใช้งาน', 'Designs, writes and fixes code, and releases it'),
                       ('ร่างโค้ด ร่างการทดสอบ และอธิบายโค้ดเดิม', 'Draft code, draft tests and explanations of existing code'), ('โค้ดไหนผ่านและขึ้นใช้งานได้', 'Which code passes and can go live')),
                  ]),
             dict(slug='experience-design', icon='dashboard', name=('ออกแบบประสบการณ์', 'Experience design'),
                  does=('ดูทั้งว่าใช้ง่ายและใช้ได้ถูกต้อง ตั้งแต่ร่างแรกจนถึงก่อนปล่อยจริง', 'Looks after both ease of use and correctness, from first sketch to release'),
                  now=[
                      (('นักออกแบบ / UX', 'Designer / UX'), ('ศึกษาวิธีทำงานของผู้ใช้ วางหน้าจอและขั้นตอน', 'Studies how users work, lays out screens and steps'),
                       ('ร่างหน้าจอหลายแบบให้เลือก', 'Several draft screens to choose from'), ('แบบไหนตรงกับงานจริงของผู้ใช้', 'Which design fits how users really work')),
                      (('ผู้ทดสอบ', 'QA / Tester'), ('เขียนเคสทดสอบ ตรวจก่อนปล่อย ติดตามข้อผิดพลาด', 'Writes test cases, checks before release, tracks defects'),
                       ('ร่างเคสทดสอบ และรันซ้ำทุกครั้งที่แก้', 'Draft test cases, rerun after every change'), ('คุณภาพพอที่จะปล่อยหรือยัง', 'Whether quality is good enough to release')),
                  ]),
         ]),
    dict(slug='platform', when=('รองรับ · ทำให้ใช้ซ้ำได้หลายงาน', 'Supports · makes it reusable across jobs'),
         name=('ทีมแพลตฟอร์ม AI', 'AI platform team'),
         does=('สร้าง กำกับ และขยายระบบ AI กับ agent ที่ใช้ร่วมกัน', 'Builds, governs and scales the shared AI and agent stack'),
         owns=('ระบบกลางที่ทุกทีมใช้ได้อย่างปลอดภัย', 'A shared system every team can use safely'),
         roles=[
             dict(slug='agent-ops', icon='monitoring', name=('ดูแลการทำงานของ AI agent', 'AI agent ops'),
                  does=('ดูว่า agent ทำงานถูก อยู่ในสิทธิ์ และคุ้มต้นทุน หยุดได้ทันทีเมื่อผิดปกติ', 'Checks that agents work correctly, within permissions and at a fair cost, and can stop them at once'),
                  now=[
                      (('วิศวกรแพลตฟอร์ม', 'Platform engineer'), ('ดูแลเครื่องมือกลาง สิทธิ์ และสภาพแวดล้อมให้ทีมอื่นใช้', 'Runs shared tools, access and environments for other teams'),
                       ('เตรียมสภาพแวดล้อมจากแม่แบบ', 'Environments prepared from a template'), ('agent ตัวไหนเข้าถึงอะไรได้', 'Which agent may reach what')),
                      (('DevOps / SRE', 'DevOps / SRE'), ('ปล่อยระบบ เฝ้าระบบ และกู้คืนเมื่อล่ม', 'Releases, monitors and restores systems'),
                       ('จับความผิดปกติจาก log และเสนอสาเหตุ', 'Spots anomalies in logs and suggests a cause'), ('หยุด ย้อนกลับ หรือเดินต่อ', 'Stop, roll back or carry on')),
                  ]),
             dict(slug='ai-engineer', icon='hub', name=('วิศวกร AI', 'AI engineer'),
                  does=('เลือกโมเดล ต่อข้อมูล และวัดคุณภาพคำตอบ ให้ทีมอื่นนำไปใช้ต่อได้', 'Chooses models, connects data and measures answer quality, so other teams can build on it'),
                  now=[
                      (('นักวิทยาศาสตร์ข้อมูล', 'Data scientist'), ('วิเคราะห์ข้อมูล สร้างแบบจำลอง ทดลองและอธิบายผล', 'Analyses data, builds models, runs and explains experiments'),
                       ('สำรวจข้อมูลเบื้องต้น และร่างการทดลอง', 'First look at the data and draft experiments'), ('ผลเชื่อได้พอจะใช้ตัดสินใจไหม', 'Whether results are reliable enough to act on')),
                      (('วิศวกร ML', 'ML engineer'), ('นำโมเดลขึ้นใช้งาน ดูแลข้อมูลเข้าและความแม่นยำ', 'Puts models into use, looks after input data and accuracy'),
                       ('รันชุดทดสอบและเทียบโมเดล', 'Runs test sets and compares models'), ('โมเดลไหนใช้จริง และเปลี่ยนเมื่อไร', 'Which model goes live, and when to change it')),
                  ]),
         ]),
]
COVERS, PREPARES, DECIDES = ('งานที่ครอบคลุมวันนี้', 'Work covered today'), ('AI ช่วยเตรียม', 'AI prepares'), ('คนยังตัดสิน', 'People still decide')
OWNS, ROLE, NOW = ('ทีมนี้รับผิดชอบ', 'This team owns'), ('บทบาทใหม่', 'New role'), ('มาจากบทบาทวันนี้', 'Comes from today’s roles')
PAGE_ICONS = {'person', 'smart_toy', 'person_check'}


def ico(name):
    return f'<svg class="mi" aria-hidden="true"><use href="#i-{name}"/></svg>'


def tree():
    """The whole picture: each team opens into its new roles, and each new role into today's roles."""
    out = ''
    for n, t in enumerate(TEAMS, 1):
        roles = ''
        for r in t['roles']:
            now = ''.join(f'<li><a class="b b1" href="#{r["slug"]}">{pair(name)}</a></li>' for name, *_ in r['now'])
            roles += f'<li><a class="b b2" href="#{r["slug"]}">{ico(r["icon"])}<span>{pair(r["name"])}</span></a><ul>{now}</ul></li>'
        out += f'<li class="t{n}"><a class="b b3" href="#{t["slug"]}"><i>{n}</i><span>{pair(t["name"])}<small>{pair(t["when"])}</small></span></a><ul>{roles}</ul></li>'
    return f'<ul class="tree">{out}</ul>'


def details():
    out = ''
    for n, t in enumerate(TEAMS, 1):
        roles = ''
        for r in t['roles']:
            rows = ''.join(
                f'<div class="row"><h5>{pair(name)}</h5>' + ''.join(f'<p class="{c}"><b>{pair(label)}</b>{pair(text)}</p>' for c, label, text in (('c', COVERS, covers), ('a', PREPARES, ai), ('h', DECIDES, human))) + '</div>'
                for name, covers, ai, human in r['now'])
            roles += (f'<div class="role" id="{r["slug"]}"><div class="rh"><span class="trio" aria-hidden="true">{ico("person")}{ico(r["icon"])}{ico("smart_toy")}</span>'
                      f'<div><p class="k">{pair(ROLE)}</p><h4>{pair(r["name"])}</h4><p>{pair(r["does"])}</p></div></div>'
                      f'<p class="from">{pair(NOW)}</p>{rows}</div>')
        out += (f'<article class="team t{n}" id="{t["slug"]}"><header class="th"><div><p class="when">{n}. {pair(t["when"])}</p><h3>{pair(t["name"])}</h3><p>{pair(t["does"])}</p></div>'
                f'<p class="own"><b>{pair(OWNS)}</b>{pair(t["owns"])}</p></header>{roles}</article>')
    return out


def sprite():
    names = PAGE_ICONS | {r['icon'] for t in TEAMS for r in t['roles']}
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{symbols(names)}</defs></svg>'
