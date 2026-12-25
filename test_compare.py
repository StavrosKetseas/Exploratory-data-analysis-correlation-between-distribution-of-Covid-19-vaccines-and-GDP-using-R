import unittest
from pathlib import Path
import csv
import math

from compare import records


def rows(name):
    with Path(__file__).with_name(name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.vax = rows('sample_vaccines.csv')
        self.income = rows('sample_gdp.csv')

    def test_scoring_and_order(self):
        result = records(reversed(self.vax), self.income)
        self.assertEqual([x[0] for x in result], ['AA', 'BB', 'CC'])
        self.assertEqual(result[0][2], 0)
        self.assertEqual(result[-1][2], 1)
        scores = [math.log(n) for n in [335, 480, 770]]
        self.assertAlmostEqual(result[1][2], (scores[1] - scores[0]) / (scores[2] - scores[0]), places=6)

    def test_duplicate_and_gap(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            records(self.vax + self.vax[:1], self.income)
        with self.assertRaisesRegex(ValueError, 'missing'):
            records(self.vax[:2] + self.vax[3:], self.income)
        self.assertEqual(len(records(self.vax[1:], self.income)), 3)

    def test_country_and_year_matching(self):
        self.income[0]['date'] = '2019'
        self.vax.append(dict(self.vax[-1], combined_key='Local district'))
        self.assertEqual([x[0] for x in records(self.vax, self.income)], ['BB', 'CC'])


if __name__ == '__main__':
    unittest.main()
