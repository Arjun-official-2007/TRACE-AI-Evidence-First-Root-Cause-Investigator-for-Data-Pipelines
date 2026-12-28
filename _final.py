import json, shutil, subprocess, sys
from pathlib import Path

def run(*a):
    subprocess.run(a, check=True)

def write(p, t):
    p.write_text(t, encoding="utf-8", newline="\n")

def sub(f, old, new):
    p = Path(f)
    t = p.read_text(encoding="utf-8")
    if new in t:
        return
    assert old in t, "not found in " + f
    write(p, t.replace(old, new, 1))

if not Path("trace_ai").is_dir():
    sys.exit("Put _final.py in the project folder and run it from there.")

run("git", "pull", "--ff-only")
sub("ui/app.py", 'if result.diagnosis.status == "diagnosed":',
    'if result.diagnosis and result.diagnosis.status == "diagnosed":')
sub("trace_ai/recommend.py", '''        cited_ids.update(claim.evidence_ids)
    for hyp in diagnosis.hypotheses:
        cited_ids.update(hyp.supporting_ids)
        cited_ids.update(hyp.contradicting_ids)

    records''', '''        cited_ids.update(claim.evidence_ids)

    records''')
sub("README.md", "MAX_LLM_CALLS=8", "MAX_LLM_CALLS=10")

note = "\n## Extra Checks\n\n- Commit records (`commits.json`), when present, are collected as evidence.\n- The verifier lists up to 3 conditions that must hold if the root cause is right; a failed one makes the result inconclusive.\n"
for f in ("README.md", "docs/design.md", "docs/usage_declaration.md"):
    p = Path(f)
    t = p.read_text(encoding="utf-8")
    if "## Extra Checks" not in t:
        write(p, t.rstrip() + "\n" + note)

run(sys.executable, "-m", "pytest", "-q")

for n in range(1, 5):
    case = f"case_{n:02d}"
    out = Path("docs/sample_traces") / case
    shutil.rmtree(out, ignore_errors=True)
    run(sys.executable, "-m", "trace_ai.cli", f"incidents/{case}", "--out", str(out))
    r = json.loads((out / "report.json").read_text(encoding="utf-8"))
    d = r["diagnosis"] or {}
    print("RESULT", case, d.get("status", "false_alarm"), d.get("domain", "none"), d.get("confidence", ""))

pkg = "docs/sample_traces/case_01"
if Path(pkg, "package.md").exists():
    name = input("Read docs/sample_traces/case_01/package.md. Type your name to approve (Enter to skip): ").strip()
    if name:
        run(sys.executable, "-m", "trace_ai.approval", "--out", pkg, "--choice", "approve", "--reviewer", name)

if input("Do the RESULT lines look right? Push to GitHub (y/n): ").strip().lower() == "y":
    run("git", "add", "ui/app.py", "trace_ai/recommend.py", "README.md", "docs")
    run("git", "commit", "-m", "Fix review screen and rollback, refresh traces and docs")
    run("git", "push")
