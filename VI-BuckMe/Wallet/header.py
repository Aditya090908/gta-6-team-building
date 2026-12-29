def companion(data):
 h=bytearray(296)
 struct.pack_into('<III',h,0,6,len(data),joaat_signed(data,0))
 h[16:292]=data[32:40]+data[340:344]+data[24:32]+data[40:296]
 x=0
 for a,z in [(16,24),(36,292),(24,28),(28,32),(32,36),(8,12)]:x=joaat_signed(h[a:z],x)
 struct.pack_into('<I',h,12,x)
 return bytes(h)

from codec import joaat_signed
import struct
