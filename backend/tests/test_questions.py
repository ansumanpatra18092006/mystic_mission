import unittest
from questions import question
class QuestionTests(unittest.TestCase):
 def test_all_configurations(self):
  for i in range(10):
   for v in range(3):
    q=question(i,v)
    self.assertEqual(q['id'],i)
    self.assertGreaterEqual(len(q['tests']),5)
    self.assertEqual(q['example']['input'],q['tests'][0][0])
    self.assertEqual(q['example']['output'],q['tests'][0][1])
 def test_pair_count(self):
  for v,k in enumerate([2,3,5]):
   for raw,expected in question(8,v)['tests']:
    n=int(raw)
    count=sum(1 for a in range(k,n//2+1,k) if a<n-a and (n-a)%k==0)
    self.assertEqual(int(expected),count)
if __name__=='__main__': unittest.main()
