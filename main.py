import os
from struct import pack
n = os.listdir('/input')[0]
d = os.read(os.open('/input/' + n, 0), 900000)
F = d.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b's' * 26), b'\n')[1:] + b's'
L = d.translate(None, b'0123456789\n')
o = os.open('/output/' + n[:-2] + 'out', 577, 420)
if len(L) < 100:
    os.writev(o, [bytes((c,)) * int(k) for c, k in zip(L, F[:-1].split(b's'))] + [b'\n'])
else:
    R = [b''] * 97 + [bytes((c,)) * 20000 for c in range(97, 123)]
    r = pack(F, *map(R.__getitem__, L))
    if 0 in r:
        R = {c: bytes((c,)) * 1000000 for c in set(L)}
        r = pack(F, *map(R.__getitem__, L))
    os.writev(o, [r, b'\n'])
