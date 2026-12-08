"""Check a MusicXML file: notes per staff in every bar, and beats per bar.
Standard library only.  Usage: python check_score.py score.musicxml
"""
import sys
import xml.etree.ElementTree as ET


def staff_counts(root):
    """Notes (not rests) per part, per bar, per staff."""
    names = {sp.get("id"): sp.findtext("part-name") for sp in root.iter("score-part")}
    for part in root.findall("part"):
        staves, rows = 1, []
        for m in part.findall("measure"):
            s = m.findtext("attributes/staves")
            if s:
                staves = int(s)
            cnt = {str(i): 0 for i in range(1, staves + 1)}
            for n in m.findall("note"):
                if n.find("rest") is None:
                    k = n.findtext("staff") or "1"
                    cnt[k] = cnt.get(k, 0) + 1
            rows.append((m.get("number"), cnt))
        print(f"== {names.get(part.get('id'))} ({staves} staff/staves)")
        for num, cnt in rows:
            empty = [k for k, v in cnt.items() if v == 0]
            flag = f"  <- staff {','.join(empty)} has no notes" if empty else ""
            print(f"  bar {num:>2} " + " ".join(f"staff{k}:{v:>2}" for k, v in cnt.items()) + flag)


def beat_check(root):
    """Sum durations per voice in each bar and compare with the time signature.
    Chord notes and grace notes take no time."""
    bad = 0
    for part in root.findall("part"):
        div, beats, btype = 1, 4, 4
        for m in part.findall("measure"):
            a = m.find("attributes")
            if a is not None:
                div = int(a.findtext("divisions") or div)
                if a.find("time") is not None:
                    beats, btype = int(a.findtext("time/beats")), int(a.findtext("time/beat-type"))
            if m.get("implicit") == "yes":      # pickup bar
                continue
            need = div * 4 * beats // btype
            per_voice = {}
            for n in m.findall("note"):
                if n.find("chord") is None and n.find("grace") is None:
                    v = n.findtext("voice") or "1"
                    per_voice[v] = per_voice.get(v, 0) + int(n.findtext("duration") or 0)
            for v, got in per_voice.items():
                if got != need:
                    bad += 1
                    print(f"  {part.get('id')} bar {m.get('number')} voice {v}: {got}/{need}")
    print("Beat check: every bar is full" if bad == 0 else f"Beat check: {bad} problem(s)")


if __name__ == "__main__":
    root = ET.parse(sys.argv[1]).getroot()
    staff_counts(root)
    beat_check(root)
