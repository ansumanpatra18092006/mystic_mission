import unittest
from questions import question, correct, island, TOTAL
class Puzzles(unittest.TestCase):
 def test_all_variants(self):
  for lang in ('python','c','java'):
   for seed in range(15):
    for route in ('safe','risky'):
     for i in range(TOTAL):
      q=question(i,seed,lang,route); a=q['answer']; self.assertTrue(correct(q,str(a) if q['kind']=='number' else a)); self.assertFalse(correct(q,'not a valid answer')); self.assertEqual(q,question(i,seed,lang,route))
      if q['options']: self.assertEqual(len(q['options']),len(set(q['options'])))
 def test_islands(self):
  self.assertEqual([sum(island(i)==j for i in range(TOTAL)) for j in range(5)],[10,3,3,4,10])
if __name__=='__main__':unittest.main()
