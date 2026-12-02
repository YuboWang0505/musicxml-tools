# musicxml-tools

Small, dependency-free Python tools for MusicXML files: list parts, clefs and ranges, check that every measure has the right number of beats, and transpose a whole score.

Only the Python standard library (`xml.etree.ElementTree`) is used, so it runs anywhere Python 3.8+ runs.

## Usage

```bash
python mxl_tool.py info      k80_page1.musicxml
python mxl_tool.py check     k80_page1.musicxml
python mxl_tool.py transpose k80_page1.musicxml 3 out.musicxml   # up 3 semitones
```

Example output:

```
P1 Voice: treble clef, 8 measures, 38 notes, 2 rests, range B4 ~ E6
P2 Voice: treble clef, 8 measures, 32 notes, 3 rests, range B4 ~ E6
P3 Voice: alto clef, 8 measures, 34 notes, 5 rests, range G3 ~ G4
P4 Voice: bass clef, 8 measures, 48 notes, 1 rests, range C3 ~ C4
All measures have the right number of beats
```

## What each command does

- **info**: part names, first clef, number of measures, notes and rests, lowest and highest pitch.
- **check**: adds up note durations per `<voice>` in every measure and compares them with the time signature. Chord notes and grace notes are not counted; pickup measures (`implicit="yes"`) are skipped. Useful after optical music recognition (OMR), where one missed dot or rest breaks a measure.
- **transpose**: moves every pitch by N semitones, updates the key signature (`<fifths>`) and removes old `<accidental>` marks so the notation program redraws them. Spelling is simple: sharps in sharp keys, flats in flat keys.

## Not handled

Transposing instruments (`<transpose>`), proper enharmonic spelling in minor keys, `score-timewise` files, compressed `.mxl` (unzip it first).

## Example file

`k80_page1.musicxml` is the first page of Mozart's String Quartet K.80 (public domain), produced by optical music recognition. The part names came out as "Voice"; it is left as it was recognized.

## Background

Write-up with explanations: [Parsing MusicXML with Python's standard library](https://dev.to/yubo_wang_347f4bb0b2798ef/parsing-musicxml-with-pythons-standard-library-parts-ranges-beat-checks-and-transposition-3lfi).

If you have sheet music on paper or as PDF and need MusicXML first, [PUJIAN](https://seqnote.ink/en) recognizes photos and PDFs of printed sheet music in the browser and exports MusicXML, MIDI and PDF. (I work on it.)

## License

MIT
