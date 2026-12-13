"""Local job interview. Save only facts and wording the applicant reviewed."""
from pathlib import Path
import re
import shutil

import db

FOLDER = Path(db.DATA)/"files"/"jobs"
SECTIONS = {
    "search.md": ("Roles", "Location and availability", "Pay and stability", "Deal breakers", "Permissions"),
    "answers.md": ("Contact", "Eligibility", "Evidence", "Never claim", "Ask each time"),
    "voice.md": ("Voice", "Applications", "Outreach", "Avoid", "Approved wording"),
    "resume.md": (),
}

def start():
    """Idempotent. Do not extract identities, contacts or writing from the computer."""
    FOLDER.mkdir(parents=True,exist_ok=True)
    for file,fields in SECTIONS.items():
        path=FOLDER/file
        if not path.exists():
            with path.open("x",encoding="utf8") as stream:
                stream.write("\n\n".join("## "+key+"\n[ask]" for key in fields) if fields else
                             "NAME: [ask]\nCONTACT: [ask]\n\n## Experience\n- [ask]\n")
    return status()

def missing():
    pending=[]
    for file,fields in SECTIONS.items():
        path=FOLDER/file
        if not path.is_file():
            pending.append(file)
            continue
        text=path.read_text(encoding="utf8")
        if not fields:
            if (not re.search(r"(?m)^NAME:[ \t]*\S",text) or not re.search(r"(?m)^CONTACT:[ \t]*\S",text)
                    or not re.search(r"(?m)^- \S",text) or "[ask]" in text.lower()):
                pending.append("resume.md")
        for key in fields:
            body=text.partition("## "+key+"\n")[2].split("\n## ")[0].strip()
            if not body or "[ask]" in body.lower():
                pending.append(file+" / "+key)
    return pending

def status(con=None):
    if con is not None:
        return [] if not (FOLDER/"search.md").exists() else [f"Job profile fields remaining: {len(missing())}"]
    items=missing()
    return ("Interview remaining\n"+"\n".join(items)) if items else "Profile recorded. Verify claims and voice before use."

def linkedin():
    """Create a private review worksheet only when requested. Leave existing drafts intact."""
    FOLDER.mkdir(parents=True,exist_ok=True)
    path=FOLDER/"linkedin-review.md"
    fields=("Target jobs and evidence","Headline","About","Experience","Education","Skills",
            "Projects and Featured","Location and job preferences","Connections and outreach")
    if not path.exists():
        with path.open("x",encoding="utf8") as out:
            out.write("# LinkedIn review\n\nPrivate draft. No account changes.\n")
            for field in fields:
                out.write(f"\n## {field}\n\nCurrent and source date\n\nEvidence or gap\n\nSuggested change\n\nOwner decision\n")
    return f"Review {path}. Check each claim and role against the owner's own sources. No changes published."

def draft(rid):
    """Start with a copy of the reviewed CV. Keep the original and subsequent edits intact."""
    from run import section
    job=section("jobs")
    if missing():
        raise ValueError("Finish the profile interview first")
    row=job._row(rid)
    if row["status"] not in ("shortlist","prepped"):
        raise ValueError("Review the recorded application before drafting")
    target=FOLDER/str(row["id"])
    target.mkdir(exist_ok=True)
    if not (target/"resume.md").exists():
        shutil.copyfile(FOLDER/"resume.md",target/"resume.md")
    cover=target/"cover-note.md"
    if not cover.exists():
        with cover.open("x",encoding="utf8") as f:
            f.write(job.COVER.format(company=row["company"],title=row["title"],name=job._name()))
    return "Draft folder "+str(target)+". Tailor using approved evidence and voice. Nothing sent."

def documents(rid):
    """Local Word output even without Word or a PDF converter installed."""
    from run import section
    from docx import Document
    job=section("jobs")
    draft(rid)
    row=job._row(rid)
    target=FOLDER/str(row["id"])
    text=(target/"cover-note.md").read_text(encoding="utf8")
    cv=(target/"resume.md").read_text(encoding="utf8")
    if re.search(r"\[.*?\]|\bTODO\b|\bASK USER\b",cv+"\n"+text,re.I):
        raise ValueError("Unresolved placeholders. Review both drafts.")
    cover=Document()
    for para in re.sub(r"<!--.*?-->","",text,flags=re.S).split("\n\n"):
        if para.strip() and not para.strip().startswith("# "):
            cover.add_paragraph(para.strip())
    if not cover.paragraphs:
        raise ValueError("Empty cover note")
    job.build(str(target/"resume.md"),str(target/"Resume.docx"))
    cover.save(target/"Cover Letter.docx")
    db.connect().execute("UPDATE jobs SET status='prepped' WHERE id=? AND status='shortlist'",(row["id"],))
    return f"Review Resume.docx and Cover Letter.docx in {target}. No application submitted."
