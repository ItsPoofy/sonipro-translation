import struct
def load(path):
    b=open(path,'rb').read(); finf=b.find(b'FINF')
    ftype,lf,alt,dl,dg,dc,enc,ptgl,pcwdh,pcmap=struct.unpack_from('<BBHbBBBIII',b,finf+8)
    idx={}; p=pcmap
    while p and p<len(b):
        cs,ce,meth,_,nxt=struct.unpack_from('<HHHHI',b,p)
        if meth==0:
            off=struct.unpack_from('<H',b,p+12)[0]
            for c in range(cs,ce+1): idx[c]=off+c-cs
        elif meth==1:
            for i,c in enumerate(range(cs,ce+1)):
                v=struct.unpack_from('<H',b,p+12+i*2)[0]
                if v!=0xffff: idx[c]=v
        else:
            n=struct.unpack_from('<H',b,p+12)[0]
            for i in range(n):
                c,v=struct.unpack_from('<HH',b,p+14+i*4); idx[c]=v
        p=nxt
    widths={}; p=pcwdh
    while p and p<len(b):
        s,e,nxt=struct.unpack_from('<HHI',b,p)
        for i in range(s,e+1): widths[i]=struct.unpack_from('<bBB',b,p+8+(i-s)*3)
        p=nxt
    return idx,widths,alt,(dl,dg,dc)
