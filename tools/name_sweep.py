#!/usr/bin/env python3
"""name_sweep.py 1.0 (2026-12-16) - no third-party product names in the repository.

  python tools/name_sweep.py [PATH ...] [--git-log N]     (default: the whole repository and the last 200 commit messages)
  python tools/name_sweep.py --selftest

Mark (2026-11-25/26): no competing film-emulation products or other third-party products named in the repository - "I do
not want anyone who sells profiles or software to falsely believe that the data we are using was derived from their own
hard work." Kodak and Adobe names, data and archive credits, camera models and the apps named in LUT instructions are
fine. Until now the sweep was run by hand in each session.

A list of the names would itself name them, so the repository holds only SHA-256 fingerprints (name_sweep_hashes.txt):
each name lowercased, its words joined by one space, and also with no space. The scan splits text into lowercase words
(letters and digits) and fingerprints every single word and every run of 2-3 words joined by one space; a match is a failure. The names are kept in the
private project notes (claude/project-status.md, the names decision); to add one, add its two fingerprints.
Scanned: .py .md .txt .csv .json .cube (headers) .xmp (all text except encoded tables) .sample .baseline, and the text
of every .pdf (needs pypdf); commit messages with --git-log. Other binary files are skipped.
"""
import hashlib, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
HASHES = {l.strip() for l in open(os.path.join(HERE, "name_sweep_hashes.txt")) if l.strip() and not l.startswith("#")}
WORD = re.compile(r"[a-z0-9]+")
TABLE = re.compile(r'crs:Table_[0-9A-F]+="[^"]*"')
TEXT = (".py", ".md", ".txt", ".csv", ".json", ".xmp", ".sample", ".baseline", ".cube")

def fingerprints(text):
    """Fingerprints matched: every single word (catches a name written as one word, with or without its spaces), and
    every run of 2-3 words joined by one space. Runs are not joined without spaces - "on 1" must not read as one word."""
    w = WORD.findall(text.lower()); out = set()
    for n in (1, 2, 3):
        for i in range(len(w) - n + 1):
            h = hashlib.sha256(" ".join(w[i:i + n]).encode()).hexdigest()
            if h in HASHES: out.add(h[:12])
    return out

def text_of(path):
    if path.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError:
            return None
        return " ".join(p.extract_text() or "" for p in PdfReader(path).pages)
    if path.endswith(".cube"):
        return "".join(l for l in open(path, encoding="utf-8", errors="replace") if not l[:1] in "0123456789-.")
    t = open(path, encoding="utf-8", errors="replace").read()
    return TABLE.sub("", t) if path.endswith((".xmp", ".baseline", ".sample")) else t      # encoded tables are not text

def scan(paths):
    hits, n, skipped = [], 0, []
    for root in paths:
        files = [root] if os.path.isfile(root) else [os.path.join(d, f) for d, ds, fs in os.walk(root)
                                                      for f in fs if not any(x in d for x in (".git", "__pycache__", os.sep + "build", os.sep + "dist"))]
        for f in files:
            if f.endswith(os.path.join("tools", "name_sweep_hashes.txt")) or not f.lower().endswith(TEXT + (".pdf",)): continue
            t = text_of(f)
            if t is None: skipped.append(f); continue
            n += 1
            for h in fingerprints(t): hits.append(f"{os.path.relpath(f, REPO)} (fingerprint {h})")
    return hits, n, skipped

def git_log(k):
    r = subprocess.run(["git", "-C", REPO, "log", f"-n{k}", "--format=%h %B%x00"], capture_output=True, text=True)
    return [f"commit {m.split()[0]} (fingerprint {h})" for m in r.stdout.split("\0") if m.strip() for h in fingerprints(m)]

def selftest():
    import tempfile
    bad = []
    if fingerprints("Kodak Kodachrome, Adobe Lightroom, Display P3, ProPhoto, Olympus, Capture One, DaVinci Resolve"): bad.append("false match on allowed names")
    if len(HASHES) < 10 or any(len(h) != 64 for h in HASHES): bad.append("fingerprint file malformed")
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.xmp"), "w").write('crs:Table_ABC="ZZZZ" <crs:Description>clean, based on 1 photo</crs:Description>')
        if scan([d])[0]: bad.append("clean file flagged")
    print("name_sweep.py self-test:", "OK" if not bad else f"FAILED {bad}"); return not bad

if __name__ == "__main__":
    if "--selftest" in sys.argv: sys.exit(0 if selftest() else 1)
    argv = sys.argv[1:]; k = 200
    if "--git-log" in argv: i = argv.index("--git-log"); k = int(argv[i + 1]); del argv[i:i + 2]
    hits, n, skipped = scan([os.path.abspath(p) for p in argv] or [REPO])
    hits += git_log(k) if k else []
    msg = f"name sweep ({n} files" + (f", last {k} commit messages" if k else "") + (f"; {len(skipped)} PDFs skipped, pypdf missing" if skipped else "") + ")"
    print(f"{msg}:", "clean" if not hits else f"FAILED {hits}"); sys.exit(1 if hits else 0)
