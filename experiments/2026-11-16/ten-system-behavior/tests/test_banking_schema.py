import ast,re,unittest
from pathlib import Path
BASE=Path('/Users/whytomato/Documents/Codex/2026-10-28/zai/work/services-behavior-2026-11-04')
class BankingSchemaSmoke(unittest.TestCase):
 def test_fresh_database_provisioning_matches_original_schema(self):
  text=(BASE/'repos/banking/infra/cloud/cosmos.tf').read_text()
  expected=[{'name':m.group(1),'partition':m.group(2)} for m in re.finditer(r'resource "azurerm_cosmosdb_sql_container" "[^"]+"\s*\{\s*name\s*=\s*"([^"]+)".*?partition_key_paths\s*=\s*\["([^"]+)"\]',text,re.S)]
  nodes=[n for n in ast.parse((BASE/'provision_banking_cosmos.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='specs' for t in n.targets)]
  self.assertEqual(len(nodes),1);self.assertEqual(len(expected),12);self.assertEqual(ast.literal_eval(nodes[0].value),expected)
if __name__=='__main__':unittest.main()
