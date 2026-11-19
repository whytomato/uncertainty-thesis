"""Original admin proxy -> product service -> AI service -> actual Ollama."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 e=Evidence(Path(__file__).resolve().parents[1]/'evidence/aks-store/ai-events.json')
 s,b=e.request('POST','http://127.0.0.1:45381/api/ai/generate/description',{'name':'Research Pet Brush','tags':['pet','brush']},timeout=300)
 assert s==200 and b.get('description'),(s,b)
 e.verified('aks_original_ai_description',model='qwen3-vl:8b-instruct',description=b['description'])
 print('PASS actual LLM description; not an image-generation acceptance test')
if __name__=='__main__':main()
