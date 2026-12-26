# Draft pages (not published)

- `engine-v2.html` + `engine_v2.py`: copies of `../src/engine.*` with one message throughout: AI proposes, rules screen, people decide what is over the limit. To see every change, diff them against `../src/`.
- `pilot.html` + `pilot.py`: new page "ข้างใน pilot หนึ่งงาน", one invoice through a pilot, plus the full architecture. The eleven parts and their detail panels are in `pilot_parts.py`; link to one with `pilot.html#part-7`.
- `python3 landing/drafts/build.py` writes both to `drafts/site/`. It does not change `landing/src` or `landing/site`.

Before publishing: the live home page still says "AI เสนอ คนตัดสิน ระบบคุม" and "ทุกการเปลี่ยนแปลงต้องผ่านกติกาและผู้อนุมัติ" (section 03), so align it at the same time.
