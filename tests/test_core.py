import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','src'))
from ps_edition_gap.core import parse_manifest,classify,track_b,strip_comments
class T(unittest.TestCase):
 def test_declared(self):
  p=parse_manifest("@{ CompatiblePSEditions=@('Desktop','Core'); PowerShellVersion='5.1' }")
  self.assertEqual(p['compatible'],['Core','Desktop']); self.assertFalse(classify(p,[])['unresolved'])
 def test_commented(self):
  p=parse_manifest("@{\n# CompatiblePSEditions=@('Core')\nPowerShellVersion='5.1'}")
  self.assertTrue(classify(p,['PSModule'])['unresolved'])
 def test_tag(self):
  p=parse_manifest("@{ PowerShellVersion='5.1' }")
  self.assertEqual(classify(p,['PSEdition_Core'])['leaf'],'tag_only')
 def test_floor(self):
  p=parse_manifest("@{ PowerShellVersion='7.2' }")
  self.assertEqual(classify(p,[])['leaf'],'floor_only')
 def test_empty_compat(self):
  p=parse_manifest("@{ CompatiblePSEditions=@(); PowerShellVersion='5.1' }")
  self.assertTrue(classify(p,[])['unresolved'])
 def test_track_b(self):
  self.assertEqual(len(track_b("Get-WmiObject Win32_OS\n# Get-EventLog x\nif($PSEdition -eq 'Desktop'){Get-EventLog y}")),1)
 def test_block_comment(self):
  self.assertNotIn('Core',strip_comments("<# CompatiblePSEditions Core #> @{ }"))
if __name__=='__main__': unittest.main()
