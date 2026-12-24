import os

in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
name = os.listdir(in_dir)[0]
fd = os.open(in_dir + "/" + name, os.O_RDONLY)
data = os.read(fd, 900000)
os.close(fd)

pairs = len(data.translate(None, b"0123456789\n"))
extra = len(data) - 1 - 2 * pairs  # count digits beyond one per pair

if pairs < 3000:
    parts = []
    i = 0
    n = len(data) - 1
    while i < n:
        j = i + 1
        while j < n and 48 <= data[j] <= 57:
            j += 1
        parts.append(data[i : i + 1] * int(data[i + 1 : j]))
        i = j
    out = b"".join(parts) + b"\n"
elif extra <= 1200:
    # All counts one digit, or nearly: uint16 pair -> expansion table.
    table = [None] * 65536
    for li in range(26):
        letter = bytes([97 + li])
        for dg in range(1, 10):
            table[((48 + dg) << 8) | (97 + li)] = letter * dg
    get = table.__getitem__
    view = memoryview(data)  # slices cast to "H" without copying segments
    if extra == 0:
        out = b"".join(map(get, view[:-1].cast("H"))) + b"\n"
    else:
        # Letter->'a', digit->'0': 'a00' occurs only at a multi-digit
        # pair, so splitting on it locates those pairs; the stretches
        # between them are pure single-digit pairs.
        pattern = b" " * 48 + b"0" * 10 + b" " * 39 + b"a" * 26 + b" " * 133
        pieces = data.translate(pattern).split(b"a00")
        parts = []
        prev = 0
        pos = len(pieces[0])
        for piece in pieces[1:]:
            if pos > prev:
                parts.append(b"".join(map(get, view[prev:pos].cast("H"))))
            end = pos + 1
            while 48 <= data[end] <= 57:
                end += 1
            parts.append(data[pos : pos + 1] * int(data[pos + 1 : end]))
            prev = end
            pos += 3 + len(piece)
        if prev < len(data) - 1:
            parts.append(b"".join(map(get, view[prev:-1].cast("H"))))
        out = b"".join(parts) + b"\n"
else:
    # Mixed count widths: split letters and count tokens with
    # translate, counts via a lazy token->int dict, map mul + join.
    from operator import mul
    from struct import unpack

    class LazyCount(dict):
        def __missing__(self, token):
            value = int(token)
            self[token] = value
            return value

    to_space = bytes(range(97)) + b" " * 26 + bytes(range(123, 256))
    get_count = LazyCount().__getitem__
    parts = []
    start = 0
    stop_line = len(data) - 1
    while start < stop_line:
        stop = min(start + 49152, stop_line)
        while stop < stop_line and 48 <= data[stop] <= 57:
            stop += 1
        piece = data[start:stop]
        piece_letters = piece.translate(None, b"0123456789")
        parts.append(
            b"".join(
                map(
                    mul,
                    unpack(f"{len(piece_letters)}c", piece_letters),
                    map(get_count, piece.translate(to_space).split()),
                )
            )
        )
        start = stop
    out = b"".join(parts) + b"\n"

fd = os.open(out_dir + "/" + name[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
view = memoryview(out)
while view:
    view = view[os.write(fd, view) :]
os.close(fd)
