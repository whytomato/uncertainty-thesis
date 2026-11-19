from pathlib import Path
import sys,json,time
O=Path(__file__).resolve().parents[1];ROOT=O.parents[1]
sys.path.insert(0,str(ROOT/'outputs/real-ten-2026-11-09/tools'))
import lab_support as original
original.OUT=O;original.LABEL={'research.workspace':'thesis-ten-screening-2026-11-09'}
class Lab(original.Lab):
 def __enter__(self):
  assert not self.c.containers.list(filters={'label':'research.workspace=thesis-ten-screening-2026-11-09'}),'previous sequential lab still running'
  result=super().__enter__()
  caller=Path(sys.modules['__main__'].__file__).resolve()
  import hashlib,shutil
  shutil.copy2(caller,self.dest/'executed-test.py')
  self.record('executed_test',path=str(caller),sha256_at_start=hashlib.sha256(caller.read_bytes()).hexdigest())
  return result
 def __exit__(self,typ,exc,tb):
  result=super().__exit__(typ,exc,tb)
  remaining=self.c.containers.list(all=True,filters={'label':'research.workspace=thesis-ten-screening-2026-11-09'})
  p=self.dest/'cleanup.json';d=json.loads(p.read_text());d['remaining_owned']=[c.name for c in remaining];p.write_text(json.dumps(d,indent=2));assert not remaining
  return result
