"""Unit-only transport checks. These do not establish model or service acceptance."""
import io,sys,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/ai_runtime'))
from transport_bridge import read_body
class FramingTests(unittest.TestCase):
 def test_content_length(self):
  self.assertEqual(read_body(SimpleNamespace(headers={'Content-Length':'7'},rfile=io.BytesIO(b'{"a":1}'))),b'{"a":1}')
 def test_chunked_extensions_trailer(self):
  self.assertEqual(read_body(SimpleNamespace(headers={'Transfer-Encoding':'chunked'},rfile=io.BytesIO(b'3;foo=bar\r\n{"a\r\n4\r\n":1}\r\n0\r\nX-Test: one\r\n\r\n'))),b'{"a":1}')
 def test_truncated_chunk_rejected(self):
  with self.assertRaises(ValueError):read_body(SimpleNamespace(headers={'Transfer-Encoding':'chunked'},rfile=io.BytesIO(b'9\r\nabc')))
if __name__=='__main__':unittest.main(verbosity=2)
