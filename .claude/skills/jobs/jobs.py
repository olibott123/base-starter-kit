"""Jobs: the shortlist and files for each application. The applicant submits.

  py core/run.py jobs list [status|all]
  py core/run.py jobs add "<company>" "<title>" "<url>" "<place>" <fit 0-100> "<fit_why>" [form] [apply_url]
  py core/run.py profile draft <id> | profile documents <id>
  py core/run.py jobs applied <id> <receipt> | skip <id> | closed <id>
Files: data/files/jobs/answers.md (the answer bank), resume.md (master CV), outreach.md (LinkedIn drafts).
"""
import os
import re

import db
from pathlib import Path

DIR = os.path.join(db.DATA, "files", "jobs")
def _name():
    path=Path(DIR)/"resume.md"
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            if line.startswith("NAME:"):
                return re.sub(r'[^\w .-]', '',line[5:]).strip(' .')[:80]
    return ""

NO_ACCOUNT = {"ashby", "greenhouse", "lever", "workable", "linkedin"}  # forms that need no account or password
LIVE = ("shortlist", "prepped", "filled")


def _row(rid: str):
    r = db.connect().execute("SELECT * FROM jobs WHERE id=?", (int(rid),)).fetchone()
    if r is None:
        raise SystemExit(f"error: no job {rid}")
    return r


def _set(rid: str, status: str, col: str = "") -> str:
    r = _row(rid)
    if r["applied_at"]:
        raise ValueError("A confirmed application cannot be skipped or closed as a vacancy")
    sql = f"UPDATE jobs SET status=?{', ' + col + '=?' if col else ''} WHERE id=?"
    db.connect().execute(sql, (status, db.now(), r["id"]) if col else (status, r["id"]))
    return f"job {r['id']} ({r['company']}, {r['title']}): {status}"


def _form(r) -> str:
    f = (r["form"] or "").lower()
    return f if f in NO_ACCOUNT or not f else f"{f}, needs account"


def list(status: str = "") -> str:
    con = db.connect()
    if status == "all":
        rows = con.execute("SELECT * FROM jobs ORDER BY fit DESC NULLS LAST, id").fetchall()
    elif status:
        rows = con.execute("SELECT * FROM jobs WHERE status=? ORDER BY fit DESC NULLS LAST", (status,)).fetchall()
    else:  # what can still be sent: no-account forms first, then by fit
        rows = con.execute(f"SELECT * FROM jobs WHERE status IN {LIVE} ORDER BY "
                           "lower(coalesce(form,'')) NOT IN ('ashby','greenhouse','lever','workable','linkedin'), "
                           "fit DESC NULLS LAST").fetchall()
    out = []
    for r in rows:
        files = " [Word draft]" if (Path(DIR)/str(r["id"])/"Resume.docx").is_file() else ""
        out.append(f"{r['id']:>3} {r['fit'] or '-':>3} {r['status']:<9} {r['company']}: {r['title']} ({r['place']})"
                   f" [{_form(r) or 'form ?'}]{files}\n      {r['fit_why'] or ''}\n      {r['apply_url'] or r['url'] or ''}")
    return "\n".join(out) or "no jobs"


def add(company: str, title: str, url: str, place: str, fit: str, fit_why: str, form: str = "",
        apply_url: str = "") -> str:
    from urllib.parse import urlsplit
    for link in (url, apply_url or url):
        if urlsplit(link).scheme not in ("http", "https") or not urlsplit(link).hostname:
            raise ValueError("Use a complete posting URL")
    if not all(v.strip() for v in (company,title,fit_why)) or not 0 <= int(fit) <= 100:
        raise ValueError("Provide a company, title, match reason and score from 0 to 100")
    con = db.connect()
    same = con.execute("SELECT id FROM jobs WHERE url=? OR (company=? AND title=?)", (url, company, title)).fetchone()
    if same:
        return f"already there: job {same['id']}"
    rid = con.execute("INSERT INTO jobs (company, title, url, place, fit, fit_why, form, apply_url, added_at) "
                      "VALUES (?,?,?,?,?,?,?,?,?)", (company, title, url, place, int(fit), fit_why, form.lower() or None,
                                                    apply_url or None, db.now())).lastrowid
    return f"job {rid} added"


def applied(rid: str, receipt: str) -> str:
    """Inspect the role-specific confirmation before recording it. A replay retains the original date."""
    path = (Path(DIR)/receipt).resolve()
    if not path.is_relative_to(Path(DIR).resolve()) or not path.name.startswith(f"confirm-{int(rid)}-"):
        raise ValueError("Confirmation must match the role")
    if path.suffix.lower() not in (".png",".pdf") or not path.is_file() or not path.stat().st_size:
        raise ValueError("Missing confirmation")
    import pymupdf
    with pymupdf.open(path) as doc:
        doc[0].get_pixmap()
    n = db.connect().execute("UPDATE jobs SET applied_at=?,status='applied',receipt=? WHERE id=? "
                             "AND applied_at IS NULL AND status IN ('filled','prepped','shortlist')",
                             (db.now(),str(path.relative_to(Path(DIR).resolve())),int(rid))).rowcount
    return f"job {rid} recorded" if n else "No change. Check existing submission state."


def skip(rid: str) -> str:
    return _set(rid, "skipped")


def closed(rid: str) -> str:
    return _set(rid, "closed")


COVER = """# Cover note for {company}, {title}
<!-- Use the applicant's writing samples. Check each claim against their approved facts. -->

Hi {company} team,

[Why this role, in your words.]

[One or two facts from answers.md that match what the posting asks for.]

[Why this company, in plain words: what it does, not stats.]

Thanks,
{name}
"""


def _runs(p, text: str, size=None) -> None:
    """Text with **bold** parts as runs on paragraph p."""
    for i, part in enumerate(re.split(r"\*\*", text)):
        if part:
            run = p.add_run(part)
            run.bold = bool(i % 2)
            if size:
                run.font.size = size


def build(spec: str, out: str) -> None:
    """One-page resume from a spec (plain text): NAME:, CONTACT:, ## heading,
    @ company | place, = title | dates, - bullet, * Label: text."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Inches(8.5), Inches(11)
    s.top_margin = s.bottom_margin = Inches(0.5)
    s.left_margin = s.right_margin = Inches(0.6)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(10.5)
    st.paragraph_format.space_after, st.paragraph_format.space_before = Pt(0), Pt(0)
    right = s.page_width - s.left_margin - s.right_margin
    with open(spec, encoding="utf-8") as f:
        lines = [x.rstrip() for x in f if x.strip() and not x.lstrip().startswith(("<!--", "#!"))]
    for line in lines:
        if line.startswith("NAME:"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _runs(p, "**" + line[5:].strip() + "**", Pt(18))
        elif line.startswith("CONTACT:"):
            p = doc.add_paragraph(line[8:].strip())
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
        elif line.startswith("## "):
            p = doc.add_paragraph()
            _runs(p, "**" + line[3:].strip().upper() + "**", Pt(11))
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(8), Pt(3)
            border = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            for k, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "000000")):
                bottom.set(qn(f"w:{k}"), v)
            border.append(bottom)
            p._p.get_or_add_pPr().append(border)
        elif line[:2] in ("@ ", "= "):
            left, _, rest = line[2:].partition(" | ")
            p = doc.add_paragraph()
            p.paragraph_format.tab_stops.add_tab_stop(right, WD_TAB_ALIGNMENT.RIGHT)
            run = p.add_run(left.strip())
            run.bold, run.italic = line[0] == "@", line[0] == "="
            if rest:
                p.add_run("\t" + rest.strip())
            if line[0] == "@":
                p.paragraph_format.space_before = Pt(4)
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            _runs(p, line[2:].strip())
            p.paragraph_format.space_after = Pt(1)
        elif line.startswith("* "):
            label, _, text = line[2:].partition(":")
            p = doc.add_paragraph()
            _runs(p, f"**{label.strip()}:** {text.strip()}")
            p.paragraph_format.space_after = Pt(1)
        else:
            doc.add_paragraph(line.strip())
    doc.save(out)
