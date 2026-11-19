"""Strict compatibility for the official docs index's optional Markdown preamble."""
def parse_index(text,base):
 blocks=text.split('\n---\n')
 if blocks and blocks[0].lstrip().startswith('# '):
  if len(blocks)<2:raise ValueError('Documentation preamble has no entries')
  blocks=blocks[1:]
 result=[]
 for block in blocks:
  if not block.strip():continue
  parts=block.strip().splitlines()
  if len(parts)!=2:raise ValueError('Malformed documentation entry; expected path and one-line summary')
  path,content=parts
  if not path.endswith('.md') or path.startswith(('/', 'http:','https:')) or '..' in path.split('/') or not content.strip():raise ValueError('Invalid documentation path or summary')
  result.append({'path':base+'/'+path[:-3],'content':content})
 if not result:raise ValueError('Documentation index is empty')
 return result
