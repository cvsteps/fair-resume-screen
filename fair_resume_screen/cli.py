"""fair-resume-screen: transparent, offline CV screening support for people who read CVs."""
import argparse
import csv
import re
import sys
from pathlib import Path

from .core import DISCLAIMER, hidden_text_flags, match_requirements, parse_job

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d")
URL = re.compile(r"https?://\S+|www\.\S+|linkedin\.com/\S+|github\.com/\S+", re.I)


def read_cv(path):
    if path.suffix.lower() == ".pdf":
        import subprocess
        try:
            return subprocess.run(["pdftotext", "-layout", str(path), "-"],
                                  capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            sys.exit("PDF needs the pdftotext tool (poppler). Or pass .txt/.md files.")
    return path.read_text(encoding="utf-8", errors="replace")


def blind(text):
    """Remove the first line (usually the name), emails, phones and links."""
    lines = text.splitlines()
    body = "\n".join(lines[1:]) if lines else ""
    for rx, tag in ((EMAIL, "[email]"), (PHONE, "[phone]"), (URL, "[link]")):
        body = rx.sub(tag, body)
    return body


def cmd_screen(a):
    job = parse_job(Path(a.job).read_text(encoding="utf-8"))
    if not job:
        sys.exit("No requirements found. Put them as bullet lines under a heading.")
    files = sorted(p for p in Path(a.cvs).iterdir() if p.suffix.lower() in (".txt", ".md", ".pdf"))
    out = ["# Requirement evidence report", "", "_%s_" % DISCLAIMER, "",
           "Candidates are labelled C1, C2... in file-name order%s. Nothing here rejects anyone: "
           "every row is a pointer for a human to read." % (" (blind mode: names, emails, phones, links removed)" if a.blind else ""),
           ""]
    rows = []
    for i, p in enumerate(files, 1):
        raw = read_cv(p)
        text = blind(raw) if a.blind else raw
        res = match_requirements(job, text)
        flags = hidden_text_flags(raw)
        must = [r for r in res if r["kind"] == "must"] or res
        shown = sum(r["status"] == "shown" for r in must)
        rows.append((i, p.name, shown, len(must), res, flags))
    if a.sort == "coverage":
        rows.sort(key=lambda r: -r[2])
        out.append("Sorted by number of must-have lines visibly shown. Treat it as reading order, not merit.\n")
    for i, name, shown, total, res, flags in rows:
        label = "C%d" % i if a.blind else "C%d (%s)" % (i, name)
        out += ["## %s: %d of %d must-have lines visibly shown" % (label, shown, total), ""]
        if flags:
            out += ["**Flag for a human to look at (not a reason to reject):** " + "; ".join(flags), ""]
        out += ["| Requirement | Kind | In the CV text? | Closest CV line |", "|---|---|---|---|"]
        for r in res:
            note = r["evidence"].replace("|", "/")
            if r["check_by_hand"]:
                note = (note + " " if note else "") + "(" + r["check_by_hand"] + ")"
            out.append("| %s | %s | %s | %s |" % (r["text"].replace("|", "/"), r["kind"], r["status"], note))
        out.append("")
    out += ["---", "A 'not shown' row means the words are not in the text, not that the person lacks the skill. "
            "Ask, or read the CV yourself, before you decide."]
    text = "\n".join(out)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print("wrote", a.out)
    else:
        print(text)


def cmd_four_fifths(a):
    """Selection rate per group from a CSV with columns group,outcome (outcome 1 = advanced)."""
    stats = {}
    with open(a.csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            g = row["group"].strip()
            n, k = stats.get(g, (0, 0))
            stats[g] = (n + 1, k + (1 if row["outcome"].strip() in ("1", "yes", "true") else 0))
    if len(stats) < 2:
        sys.exit("Need at least two groups.")
    rates = {g: k / n for g, (n, k) in stats.items() if n}
    top = max(rates.values())
    print("group,applicants,advanced,rate,ratio_to_highest")
    for g, r in sorted(rates.items()):
        n, k = stats[g]
        ratio = r / top if top else 0
        flag = "  <-- below 0.80, look into the step that produced this" if ratio < 0.8 else ""
        print("%s,%d,%d,%.3f,%.2f%s" % (g, n, k, r, ratio, flag))
    print("\nThe four-fifths rule (US 29 CFR 1607.4(D)) is a rough screening heuristic. "
          "Small groups give noisy ratios. This is not legal advice or a finding of discrimination.")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fair-resume-screen", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("screen", help="requirement-by-requirement evidence for each CV")
    s.add_argument("job", help="job post as a text file")
    s.add_argument("cvs", help="folder with .txt, .md or .pdf CVs")
    s.add_argument("--blind", action="store_true", help="remove names, emails, phones, links")
    s.add_argument("--sort", choices=["name", "coverage"], default="name")
    s.add_argument("--out", help="write the report to this file")
    s.set_defaults(fn=cmd_screen)
    f = sub.add_parser("four-fifths", help="selection-rate ratio per group from a CSV")
    f.add_argument("csv")
    f.set_defaults(fn=cmd_four_fifths)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
