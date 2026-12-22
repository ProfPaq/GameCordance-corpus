import re,struct
import os
SRC=os.environ.get('OPENKH_MESSAGES','OpenKh/OpenKh.Kh2/Messages/Internals/').rstrip('/')+'/'
def load_table(fn):
    s=open(SRC+fn,encoding='utf-8-sig').read()
    T={}
    for m in re.finditer(r'\[0x([0-9a-fA-F]{2})\]\s*=\s*new (\w+)\(([^;]*?)\),?\s*(?://.*)?\n',s):
        b=int(m.group(1),16); kind=m.group(2); arg=m.group(3).strip()
        if kind=='TextCmdModel':
            mm=re.match(r"""^(?:'(.*)'|"(.*)")$""",arg)
            t=mm.group(1) if mm.group(1) is not None else mm.group(2)
            t=t.encode('latin1','backslashreplace').decode('unicode_escape') if '\\' in t else t
            T[b]=('t',t)
        elif kind=='SimpleCmdModel': T[b]=('c',arg.split('.')[-1],0)
        elif kind=='SingleDataCmdModel': T[b]=('c',arg.split('.')[-1],1)
        elif kind=='DataCmdModel':
            c,n=arg.split(','); T[b]=('c',c.split('.')[-1],int(n))
        elif kind=='TableCmdModel': T[b]=('tab',arg.split(',')[1].strip())
        elif kind=='UnsupportedCmdModel': T[b]=('u',)
    return T,s
INTL,_=load_table('InternationalSystemDecode.cs')
KEEP={'Theme','Color','Unknown05','Unknown06','Unknown08','TextScale','TextWidth','LineSpacing','Unknown0d','Unknown0e','Unknown0f','Clear','Position','Unknown12','Unknown13','Delay','CharDelay','Unknown16','DelayAndFade','Unknown18','Reset','Tabulation'}
def decode(data,T=INTL,tables=None):
    out=[];i=0
    while i<len(data):
        ch=data[i];i+=1
        e=T.get(ch)
        if e is None: out.append('{0x%02x}'%ch); continue
        if e[0]=='t': out.append(e[1])
        elif e[0]=='u': out.append('{0x%02x}'%ch)
        elif e[0]=='tab':
            p=data[i];i+=1
            if tables and e[1] in tables: out.append(tables[e[1]][p])
            else: out.append('{%02x%02x}'%(ch,p))
        else:
            name,n=e[1],e[2]; arg=data[i:i+n]; i+=n
            if len(arg)<n: break
            if name=='End': break
            if name=='PrintIcon': out.append('{icon %d}'%arg[0])
            elif name=='Clear': out.append('\n')
    return ''.join(out)
def bar(d):
    assert d[:4]==b'BAR\x01'
    n=struct.unpack('<i',d[4:8])[0]
    for k in range(n):
        t,dup,name,off,size=struct.unpack('<HH4sii',d[16+k*16:32+k*16])
        yield t,name.rstrip(b'\0').decode('latin1'),d[off:off+size]
def msg(d):
    if len(d)<8 or struct.unpack('<I',d[:4])[0]!=1: return None
    n=struct.unpack('<i',d[4:8])[0]; R=[]
    for k in range(n):
        mid,off=struct.unpack('<ii',d[8+k*8:16+k*8])
        R.append((mid,d[off:]))
    return R
