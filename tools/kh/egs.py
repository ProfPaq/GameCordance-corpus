import struct,zlib,sys
MK=bytes.fromhex("7e8897550b06f108ebbb141cd87aec4134b2a346ef6bfee1cf53a50512d28e524a80e981b0f0b49cff0f1513da734e77bed730e5f65a113767bc836f2776d0cd690d2e514290b8b64cadce5b1a1ff5af01f85e3a6e688be89fc9d9269229c833983254d4442566ac5f9921e48f1dc2d5a462f90261de59e7079afa2f953f86d378a775edd62d6487bdc7c1aaf28c17cb318ac3cc04ee6aab5c2270ca9e716d85455db9a9a61047fb827d847bc6e238fc2b0e209dc5f339a8a06558437ce33618724979aed17440c4914f2463bfba239650b357df1e03487f354d3ee6a1dd093c3d3b568d932a9b4b0c28b1e0608919db2cf76cb51b94c0dceab70af416fda200")
SK=bytes([1,0,0,0,2,0,0,0,4,0,0,0,8,0,0,0,0x10,0,0,0,0x20,0,0,0,0x40,0,0,0,0x80,0,0,0,0x1B,0,0,0,0x36,0,0,0])
P=10
def genkey(seed):
    k=bytearray(0xB0)
    for i,s in enumerate(seed): k[i]= i if s==0 else s
    for i in range(P*4):
        fr=k[0x0C+i*4:0x10+i*4]
        if i%4==0:
            fr=bytes([MK[fr[1]]^SK[i],MK[fr[2]]^SK[i+1],MK[fr[3]]^SK[i+2],MK[fr[0]]^SK[i+3]])
        for j in range(4): k[0x10+i*4+j]=k[i*4+j]^fr[j]
    return bytes(k)
def dec(key,data,n):
    d=bytearray(data)
    for idx in range(0,min(n,0x100),0x10):
        cl=min(len(d)-idx,0x10)
        for i in range(P,-1,-1):
            for j in range(cl): d[idx+j]^=key[0x10*i+j]
    return d
def original(raw):
    seed=raw[:16]; key=genkey(seed)
    dlen,rcount,clen,_=struct.unpack('<iiii',seed)
    off=16+rcount*48
    n=clen if clen>=0 else dlen
    pk=raw[off:off+n]
    if clen>-2: pk=dec(key,pk,n)
    if clen>-1: return zlib.decompress(bytes(pk[2:]),-15)
    return bytes(pk)
