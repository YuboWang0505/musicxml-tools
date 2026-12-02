"""A small MusicXML tool using only the Python standard library:
list parts and ranges, check the beats in every measure, and transpose.
Usage:
    python mxl_tool.py info  k80.musicxml
    python mxl_tool.py check k80.musicxml
    python mxl_tool.py transpose k80.musicxml 3 out.musicxml   # up 3 semitones
"""
import sys
import xml.etree.ElementTree as ET

STEP_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
CLEF = {("G", "2"): "treble", ("F", "4"): "bass", ("C", "3"): "alto", ("C", "4"): "tenor"}


def midi_of(pitch):
    """<pitch> element -> MIDI note number (middle C = 60)"""
    step = pitch.findtext("step")
    alter = int(float(pitch.findtext("alter") or 0))
    octave = int(pitch.findtext("octave"))
    return (octave + 1) * 12 + STEP_PC[step] + alter


def name_of(midi, use_flats=False):
    names = FLAT_NAMES if use_flats else SHARP_NAMES
    return f"{names[midi % 12]}{midi // 12 - 1}"


def part_names(root):
    return {sp.get("id"): sp.findtext("part-name") for sp in root.iter("score-part")}


def info(root):
    names = part_names(root)
    fifths = root.findtext(".//key/fifths")
    flats = fifths is not None and int(fifths) < 0   # name notes with flats in flat keys
    for part in root.findall("part"):
        pid = part.get("id")
        clef = part.find(".//clef")
        clef_txt = CLEF.get((clef.findtext("sign"), clef.findtext("line")), "?") if clef is not None else "?"
        pitches = [midi_of(n.find("pitch")) for n in part.iter("note") if n.find("pitch") is not None]
        rests = sum(1 for n in part.iter("note") if n.find("rest") is not None)
        measures = len(part.findall("measure"))
        rng = f"{name_of(min(pitches), flats)} ~ {name_of(max(pitches), flats)}" if pitches else "-"
        print(f"{pid} {names.get(pid, '')}: {clef_txt} clef, {measures} measures, {len(pitches)} notes, {rests} rests, range {rng}")


def check(root):
    """Add up the durations in each measure and compare with the time signature.
    Pickup measures (implicit="yes") are short on purpose, so they are skipped."""
    bad = 0
    for part in root.findall("part"):
        divisions, beats, beat_type = 1, 4, 4
        for m in part.findall("measure"):
            attr = m.find("attributes")
            if attr is not None:
                divisions = int(attr.findtext("divisions") or divisions)
                if attr.find("time") is not None:
                    beats = int(attr.findtext("time/beats"))
                    beat_type = int(attr.findtext("time/beat-type"))
            if m.get("implicit") == "yes":
                continue
            expect = divisions * 4 * beats // beat_type
            # Sum per <voice>: <backup>/<forward> only move the time cursor, so summing per voice handles them.
            # Chord notes (<chord/>) and grace notes (<grace/>) take no time.
            per_voice = {}
            for el in m:
                if el.tag == "note" and el.find("chord") is None and el.find("grace") is None:
                    v = el.findtext("voice") or "1"
                    per_voice[v] = per_voice.get(v, 0) + int(el.findtext("duration") or 0)
            for v, total in per_voice.items():
                if total != expect:
                    bad += 1
                    print(f"{part.get('id')} measure {m.get('number')} voice {v}: {total}, expected {expect} (divisions={divisions})")
    print("All measures have the right number of beats" if bad == 0 else f"{bad} measure(s) with the wrong number of beats")


def transpose(root, semitones):
    """Transpose: rewrite step/alter/octave of every <pitch>, then the key signature <fifths>.
    Simple spelling rule: sharps in sharp keys, flats in flat keys."""
    new_fifths = None
    for key in root.iter("key"):
        f = int(key.findtext("fifths"))
        nf = (f + 7 * semitones) % 12          # one semitone up = 7 steps round the circle of fifths
        nf = nf - 12 if nf > 6 else nf          # keep it between -5 and 6 to avoid keys with 7 accidentals
        key.find("fifths").text = str(nf)
        new_fifths = nf
    use_flats = new_fifths is not None and new_fifths < 0
    for pitch in root.iter("pitch"):
        m = midi_of(pitch) + semitones
        name = (FLAT_NAMES if use_flats else SHARP_NAMES)[m % 12]
        step, acc = name[0], name[1:]
        pitch.find("step").text = step
        alter = pitch.find("alter")
        if acc:
            if alter is None:
                alter = ET.Element("alter")
                pitch.insert(1, alter)
            alter.text = "1" if acc == "#" else "-1"
        elif alter is not None:
            pitch.remove(alter)
        pitch.find("octave").text = str(m // 12 - 1)
    # old <accidental> marks no longer match the new pitches; drop them and let the notation app redraw them
    for note in root.iter("note"):
        acc = note.find("accidental")
        if acc is not None:
            note.remove(acc)
    return new_fifths


if __name__ == "__main__":
    cmd, path = sys.argv[1], sys.argv[2]
    tree = ET.parse(path)
    root = tree.getroot()
    if cmd == "info":
        info(root)
    elif cmd == "check":
        check(root)
    elif cmd == "transpose":
        n, out = int(sys.argv[3]), sys.argv[4]
        nf = transpose(root, n)
        tree.write(out, encoding="UTF-8", xml_declaration=True)
        print(f"Transposed {n:+d} semitones, new key fifths={nf}, written to {out}")
        info(root)
