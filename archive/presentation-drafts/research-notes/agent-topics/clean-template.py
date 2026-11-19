from zipfile import ZipFile
from pathlib import Path
import xml.etree.ElementTree as E
w=Path('work/agent-topics'); pns='http://schemas.openxmlformats.org/presentationml/2006/main'
removed=[]
with ZipFile(w/'short-template.pptx') as z, ZipFile(w/'clean-template.pptx','w') as o:
 for n in z.namelist():
  b=z.read(n)
  if n.endswith('.xml') and any(n.startswith('ppt/'+k+'/') for k in ['slides','slideLayouts','slideMasters']):
   t=E.fromstring(b)
   for tree in t.iter('{'+pns+'}spTree'):
    for child in list(tree):
     if child.find('.//{'+pns+'}ph') is not None or child.tag=='{'+pns+'}pic':
      removed.append(n);tree.remove(child)
   b=E.tostring(t,encoding='utf-8',xml_declaration=True)
  o.writestr(n,b)
print('Removed template objects:',len(removed))
s=(w/'build-proposal.mjs').read_text().replace("W+'/short-template.pptx'","W+'/clean-template.pptx'")
s=s.replace('不确定性与微服务-开题选题-不确定性传播-4页修订版.pptx','开题选题-不确定性传播-已清理模板.pptx').replace('validation-proposal.json','validation-clean.json').replace('candidate-proposal.pptx','candidate-clean.pptx')
s=s.replace("s.speakerNotes.textFrame.setText(d[4]", "box(s,String(i+1),1195,671,40,24,15,'#536674');\n s.speakerNotes.textFrame.setText(d[4]")
s=s.replace("s.speakerNotes.textFrame.setText(fullnotes[6]", "box(s,'1',1195,671,40,24,15,'#536674');\n s.speakerNotes.textFrame.setText(fullnotes[6]")
(w/'build-clean.mjs').write_text(s)
