import unittest
from datetime import datetime, timedelta, timezone
from ranking import rank_rows

T = datetime(2026,12,6,tzinfo=timezone.utc)
def team(name, **kw):
    return dict({'id':name,'captain':name,'status':'expired','progress':27,'incorrect_attempts':2,'advanced_at':T,'finished_at':None,'health':80,'fuel':50,'gold':40}, **kw)

class RankingTests(unittest.TestCase):
    def order(self, *rows): return [r['id'] for r in rank_rows(rows)]
    def test_no_finisher_progress(self):
        self.assertEqual(self.order(team('B',progress=27),team('A',progress=28,incorrect_attempts=99)),['A','B'])
    def test_finishers_first_and_time_over_errors(self):
        self.assertEqual(self.order(team('C',progress=29),team('B',status='finished',progress=30,finished_at=T+timedelta(seconds=1)),team('A',status='finished',progress=30,finished_at=T,incorrect_attempts=99)),['A','B','C'])
    def test_each_tiebreaker(self):
        for field,better,worse in [('incorrect_attempts',1,2),('advanced_at',T,T+timedelta(seconds=1)),('health',81,80),('fuel',51,50),('gold',41,40)]:
            self.assertEqual(self.order(team('Z',**{field:better}),team('A',**{field:worse})),['Z','A'],field)
    def test_mistakes_before_advance(self):
        self.assertEqual(self.order(team('Z',incorrect_attempts=1,advanced_at=T+timedelta(seconds=1)),team('A')),['Z','A'])
    def test_exclusion_and_shared_ranks(self):
        ranked=rank_rows([team('A'),team('B'),team('C',progress=26),team('D',status='defeated',progress=30),team('E',status='disqualified',progress=30),team('F',status='invited',progress=0)])
        self.assertEqual([r['rank'] for r in ranked],[1,1,3,None,None,None])
    def test_all_excluded_and_prelaunch(self):
        self.assertIsNone(rank_rows([team('A',status='disqualified')])[0]['rank'])
        self.assertIsNone(rank_rows([team('B',status='ready',progress=0)],started=False)[0]['rank'])
    def test_missing_advance(self):
        self.assertEqual(self.order(team('A',progress=0,advanced_at=None),team('B',progress=0,advanced_at=T)),['B','A'])
