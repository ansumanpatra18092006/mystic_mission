import unittest
from questions import question, correct, island, TOTAL, difficulty
class Puzzles(unittest.TestCase):
 def test_all_variants(self):
  for lang in ('python','c','java'):
   for seed in range(15):
    for route in ('safe','risky'):
     for i in range(TOTAL):
      q=question(i,seed,lang,route); a=q['answer']; self.assertTrue(correct(q,str(a) if q['kind']=='number' else a)); self.assertFalse(correct(q,'not a valid answer')); self.assertEqual(q,question(i,seed,lang,route))
      if q['options']: self.assertEqual(len(q['options']),len(set(q['options'])))
 def test_difficulty_distribution(self):
  self.assertEqual([sum(difficulty(i)==d for i in range(TOTAL)) for d in ('easy','medium','hard')],[8,14,8])
 def test_language_equivalence(self):
  for seed in range(100):
   for route in ('safe','risky'):
    for i in range(TOTAL):
     qs=[question(i,seed,lang,route) for lang in ('python','c','java')]
     for q in qs:
      if q['options']: self.assertEqual(len(q['options']),len(set(q['options'])))
      self.assertTrue(correct(q,str(q['answer']) if q['kind']=='number' else q['answer']))
     if qs[0]['kind']=='choice': self.assertEqual(len({q['options'].index(q['answer']) for q in qs}),1)
     else: self.assertEqual(qs[0]['answer'],qs[1]['answer']); self.assertEqual(qs[0]['answer'],qs[2]['answer'])
 def test_format_distribution(self):
  self.assertEqual([sum(question(i,0,'python')['kind']==k for i in range(TOTAL)) for k in ('number','choice','order')],[12,14,4])
 def test_islands(self):
  self.assertEqual([sum(island(i)==j for i in range(TOTAL)) for j in range(5)],[10,3,3,4,10])
if __name__=='__main__':unittest.main()
