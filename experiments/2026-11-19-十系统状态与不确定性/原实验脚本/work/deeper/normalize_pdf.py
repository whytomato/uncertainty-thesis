"""Map CJK radicals in Chrome's ToUnicode tables back to ordinary Chinese characters."""
from pathlib import Path
import re
import unicodedata
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

p=Path('outputs/状态与不确定性/状态转移怎样影响后续业务.pdf')
doc=PdfWriter(clone_from=p)
seen=set()
def normal(code):
    ch=chr(code)
    return ord(unicodedata.normalize('NFKC',ch)) if 0x2F00<=code<=0x2FD5 else code
def changed(block):
    kind=block[1]; lines=block[2].strip().splitlines()
    codes=[]
    for line in lines:
        cols=re.findall(r'<([A-F0-9]+)>',line)
        if len(cols)!=(2 if kind=='char' else 3) or len(cols[-1])!=4:return block[0]
        key=int(cols[0],16); end=key if kind=='char' else int(cols[1],16)
        for i in range(end-key+1):
            c=int(cols[-1],16)+i; codes.append((len(cols[0]),key+i,c))
    if all(c==normal(c) for _,_,c in codes):return block[0]
    return f'{len(codes)} beginbfchar\n'+''.join(f'<{key:0{n}X}> <{normal(c):04X}>\n' for n,key,c in codes)+'endbfchar'
for page in doc.pages:
    for f in page['/Resources']['/Font'].values():
        font=f.get_object()
        if id(font) in seen or '/ToUnicode' not in font:continue
        seen.add(id(font));orig=font['/ToUnicode'].get_data().decode('ascii')
        result=re.sub(r'\d+ beginbf(char|range)\s*\n(.*?)endbf\1',changed,orig,flags=re.S)
        if result!=orig:
            obj=DecodedStreamObject();obj.set_data(result.encode('ascii'))
            font[NameObject('/ToUnicode')]=doc._add_object(obj)
q=p.with_suffix('.working.pdf')
doc.write(q)
r=PdfReader(q)
for page,label in zip(r.pages,['照片已经保存','另一项目','宠物','状态图支持哪些判断'],strict=True):
    assert label in re.sub(r'\s+','',page.extract_text()),label
q.replace(p)
