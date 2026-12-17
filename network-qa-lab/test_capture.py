import unittest
from capture import audit,fixture

class CaptureTest(unittest.TestCase):
    def test_baseline(self):
        self.assertFalse(any(audit(fixture([1,2,3,4])).values()))
    def test_same_count_different_content(self):
        r=audit(fixture([1,2,2,4]))
        self.assertEqual(r['missing'],[3])
        self.assertEqual(r['duplicates'],[2])
    def test_tag(self):
        self.assertEqual(audit(fixture([1],99))['wrong_vlan'],[1])
    def test_extra(self):
        self.assertEqual(audit(fixture([1,5]))['unexpected'],[5])
    def test_truncated(self):
        with self.assertRaises(ValueError):
            audit(fixture([1])[:-1])
    def test_reordered(self):
        self.assertFalse(any(audit(fixture([4,3,1,2])).values()))
