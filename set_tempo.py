"""Add a metronome mark (display + playback tempo) to the first bar.
Usage: python set_tempo.py in.musicxml 50 out.musicxml   # quarter note = 50
"""
import sys
import xml.etree.ElementTree as ET

src, bpm, dst = sys.argv[1], sys.argv[2], sys.argv[3]
tree = ET.parse(src)
first = tree.getroot().find("part").find("measure")

d = ET.Element("direction", placement="above")
mt = ET.SubElement(ET.SubElement(d, "direction-type"), "metronome")
ET.SubElement(mt, "beat-unit").text = "quarter"
ET.SubElement(mt, "per-minute").text = bpm
ET.SubElement(d, "sound", tempo=bpm)   # this is what players and MIDI export read

# <direction> goes after <attributes> and before the first <note>
idx = next(i for i, el in enumerate(first) if el.tag == "note")
first.insert(idx, d)
tree.write(dst, encoding="UTF-8", xml_declaration=True)
