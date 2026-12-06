import unittest
from datetime import datetime, timezone, timedelta
from discipline import consequence

class DisciplineTests(unittest.TestCase):
    def test_first(self):
        now=datetime.now(timezone.utc)
        self.assertEqual(consequence(1,now),('sailing',now+timedelta(seconds=60)))
    def test_existing_delay(self):
        now=datetime.now(timezone.utc)
        self.assertEqual(consequence(1,now,now+timedelta(seconds=15)),('sailing',now+timedelta(seconds=75)))
    def test_second(self):
        self.assertEqual(consequence(2,datetime.now(timezone.utc)),('disqualified',None))
