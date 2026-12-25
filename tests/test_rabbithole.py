"""No model is asked here. Run: python -m pytest"""
import sys
from pathlib import Path

import pytest
sys.path.insert(0, str(Path(__file__).parents[1]))
import rabbithole as r

FILL = "the page and some more words that everyone writes in every single note they ever make about anything at all really so this is long enough"
def step(text, state="seen", also=(), topics=()): return {"text": text, "state": state, "also": list(also), "topics": list(topics)}
def page(steps, arrows=(), **k): return {"title": "", "steps": steps, "arrows": [{"from": a, "to": b, "label": l} for a, b, l in arrows], "notes": [], "unsure": [], **k}


@pytest.fixture
def vault(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "VAULT", tmp_path / "v"); monkeypatch.setattr(r, "STATE", tmp_path / "state.json"); (tmp_path / "v/ctf/disk").mkdir(parents=True)
    (tmp_path / "v/ctf/disk/WRITEUP.md").write_text(f"# Disk\n{FILL} ext4 journal\n```bash\n# look first\nfile disk.img\n```\nthen `cat -A notes.txt` and `not a command`\n## Other\n{FILL} ext4\n")
    (tmp_path / "v/ctf/empty.md").write_text("# Empty\n<!-- ext4 journal -->\n"); (tmp_path / "v/rabbithole/old").mkdir(parents=True); (tmp_path / "v/rabbithole/old/old.md").write_text(f"# Old\n{FILL} ext4 journal\n")
    return tmp_path / "v"


def test_only_your_own_commands(vault):
    got = {s["head"]: s["code"] for s in r.sections()}; assert got == {"Disk": ["# look first\nfile disk.img", "cat -A notes.txt"], "Other": []}      # a # inside a code block is no heading, and its own notes aren't searched


def test_what_counts_as_a_command():
    assert r.commands("1. look\n   ```\n   $ ls -l\n   total 0\n   $ cat a.txt\n   ```\n```\nCLUB{flag} -> K1\n```\n```python\nprint(1)\n```\n`grep -r x`, `ls` and `two words`") == ["ls -l\ncat a.txt", "print(1)", "grep -r x"]


def test_the_model_only_throws_things_out(vault, monkeypatch):
    monkeypatch.setattr(r, "ask", lambda *a, **k: {"keep": [{"pair": 0, "why": "used it.", "untried": "read the journal"}, {"pair": 0, "why": "again", "untried": ""}, {"pair": 99, "why": "made up", "untried": "x"}]})
    near = r.known([step("ext4 journal"), step("something else")]); assert len(near[0]) == 1 and near[1] == [] and near[0][0][0]["file"] == "ctf/disk/WRITEUP"
    monkeypatch.setattr(r, "ask", lambda *a, **k: 1 / 0); assert r.known([step("ext4 journal")]) == [[]]      # no model, still a flowchart


def test_a_ticked_path_comes_first(vault, monkeypatch):
    seen = []; monkeypatch.setattr(r, "ask", lambda p, *a, **k: seen.append(p) or {"keep": []}); r.known([step("ext4 journal")]); assert seen[0].index("/ Disk:") < seen[0].index("/ Other:")
    (vault / "rabbithole/old/old.md").write_text("### ext4\n- [[ctf/disk/WRITEUP#Other|disk: Other]] - why\n- [x] this worked\n\n### b\n- [[ctf/disk/WRITEUP#Disk|disk]] - why\n- [ ] this worked\n")
    assert dict(r.ticked()) == {"ctf/disk/WRITEUP#Other": 1}; r.known([step("ext4 journal")]); assert seen[1].index("/ Other:") < seen[1].index("/ Disk:")


def test_the_flowchart_always_opens():
    d = page([step('say "hi" <b>\nnow'), step("no", "dead"), step("maybe", "try"), step("flag", "worked")], [(0, 1, ""), (0, 2, 'a "b"'), (2, 3, ""), (0, 9, ""), (-1, 0, "")]); c = r.chart(d, [[], [], [], []])
    assert "s0[\"say 'hi' ‹b› now\"]" in c and "s0 --x s1" in c and "s0 -.->|\"a 'b'\"| s2" in c and "s2 --> s3" in c and "s9" not in c and "s-1" not in c


def test_the_note(vault):
    s = r.sections()[0]; n = r.note(page([step("ext4", topics=["forensics"]), step("later", "try")], notes=["port 4000"], unsure=["blob"]), [[(s, "used it", 2, "read the journal")], []], ["a.png"], "a.png")
    for x in ("- port 4000", "- [ ] later", "- [ ] read the journal (from [[ctf/disk/WRITEUP#Disk|disk: Disk]])", ":::missed", "(helped 2 times before)", "file disk.img", r.LEARN["forensics"], "- [ ] this worked", "![[a.png]]", "blob"): assert x in n, x


def test_your_own_edits_are_never_overwritten(vault):
    f = vault / "a.md"; r.put(f, "one"); r.put(f, "two"); assert f.read_text() == "two"
    f.write_text("two, and my own line"); r.put(f, "three"); r.put(f, "four")
    assert f.read_text() == "two, and my own line" and (vault / "a (2).md").read_text() == "three" and (vault / "a (3).md").read_text() == "four"
