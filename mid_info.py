"""Print MIDI format, track count, ticks per beat, tempo and notes per track."""
import struct
import sys


def read_varlen(b, i):
    v = 0
    while True:
        c = b[i]
        i += 1
        v = (v << 7) | (c & 0x7F)
        if c < 0x80:
            return v, i


def main(path):
    b = open(path, "rb").read()
    fmt, ntrk, tpq = struct.unpack(">HHH", b[8:14])
    print(f"format {fmt}, {ntrk} tracks, {tpq} ticks per beat")
    i = 14
    for t in range(ntrk):
        assert b[i:i + 4] == b"MTrk"
        size = struct.unpack(">I", b[i + 4:i + 8])[0]
        j, end, status, notes, name = i + 8, i + 8 + size, 0, 0, ""
        while j < end:
            _, j = read_varlen(b, j)            # delta time
            if b[j] == 0xFF:                     # meta event
                typ, j = b[j + 1], j + 2
                ln, j = read_varlen(b, j)
                data = b[j:j + ln]
                if typ == 0x51:                  # tempo: microseconds per beat
                    print(f"  track {t}: tempo {60_000_000 / int.from_bytes(data, 'big'):.0f} BPM")
                elif typ == 0x03:
                    name = data.decode("latin-1")
                j += ln
            elif b[j] in (0xF0, 0xF7):           # sysex
                ln, j = read_varlen(b, j + 1)
                j += ln
            else:
                if b[j] & 0x80:
                    status, j = b[j], j + 1
                hi = status & 0xF0
                if hi == 0x90 and b[j + 1] > 0:  # note on with velocity > 0
                    notes += 1
                j += 1 if hi in (0xC0, 0xD0) else 2
        if notes:
            print(f"  track {t} {name}: {notes} notes")
        i = end


if __name__ == "__main__":
    main(sys.argv[1])
