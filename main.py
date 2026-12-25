import os
from struct import pack
n=os.listdir('/input')[0]
d=open('/input/'+n,'rb').read()
f=d.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz',b's'*26),b'\n')[1:]+b's'
l=d.translate(None,b'0123456789\n')
R={c:bytes((c,))*20000 for c in set(l)} if len(l)<5000 else [b'']*97+[bytes((c,))*20000 for c in range(97,123)]
r=pack(f,*map(R.__getitem__,l))
if 0 in r:
 R={c:bytes((c,))*1000000 for c in set(l)}
 r=pack(f,*map(R.__getitem__,l))
os.writev(os.open('/output/'+n[:-2]+'out',577,420),[r,b'\n'])
