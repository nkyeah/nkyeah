"""Offline checks for dates, data integrity, both themes and both layouts."""
import datetime as dt
import json
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import pond
from motion import trajectory


def samples(end, fill=0):
    return {str(end-dt.timedelta(days=i)): fill for i in range(370)}


class YarnTests(unittest.TestCase):
    def test_current_week(self):
        for offset in range(7):
            end = dt.date(2026, 12, 13)+dt.timedelta(days=offset)
            days = pond.calendar_window(samples(end))
            self.assertEqual(days[0][0].weekday(), 6)
            self.assertEqual(len(days), 176+offset)
            self.assertEqual(days[-1][0], end)

    def test_local_sunday_rollover(self):
        midnight = dt.datetime(2026, 12, 12, 16, tzinfo=dt.timezone.utc)
        self.assertEqual(pond.query_dates(midnight - dt.timedelta(seconds=1)),
                         {'start': '2026-06-14T00:00:00Z', 'end': '2026-12-12T23:59:59Z'})
        self.assertEqual(pond.query_dates(midnight),
                         {'start': '2026-06-21T00:00:00Z', 'end': '2026-12-13T23:59:59Z'})

    def test_checked_source(self):
        today = dt.datetime.now(pond.PROFILE_TZ).date()
        rows = [{'date': str(today), 'contributionCount': 10}]
        cal = {'totalContributions': 10, 'weeks': [{'contributionDays': rows}]}
        payload = {'data': {'user': {'contributionsCollection': {'contributionCalendar': cal}}}}
        with patch.dict('os.environ', {'GITHUB_TOKEN': 'offline'}), patch('pond.urlopen') as request:
            result = request.return_value.__enter__.return_value
            result.read.return_value = json.dumps(payload)
            self.assertEqual(pond.download('sample'), {str(today): 10})
            variables = json.loads(request.call_args.args[0].data)['variables']
            self.assertEqual(variables['end'], f'{today}T23:59:59Z')
            cal['totalContributions'] = 0
            result.read.return_value = json.dumps(payload)
            with self.assertRaises(ValueError):
                pond.download('sample')

    def test_bad_source(self):
        end = dt.date(2026, 12, 13)
        raw = samples(end)
        for invalid in (None, -3, '4', True):
            raw[str(end)] = invalid
            with self.assertRaises(ValueError):
                pond.calendar_window(raw)
        raw = samples(end)
        del raw['2026-10-14']
        with self.assertRaises(ValueError):
            pond.calendar_window(raw)

    def test_svg(self):
        for offset in (0, 3, 6):
            end = dt.date(2028, 2, 27) + dt.timedelta(days=offset)
            raw = samples(end)
            for i in range(182):
                raw[str(end - dt.timedelta(days=i))] = i % 17
            days = pond.calendar_window(raw)
            expected = [sum(n for _, n in days[i:i + 7]) for i in range(0, len(days), 7)]
            for mobile in (False, True):
                for night in (False, True):
                    with self.subTest(offset=offset, mobile=mobile, night=night):
                        svg = pond.render(days, night, mobile)
                        root = ET.fromstring(svg)
                        cells = root.findall('.//*[@data-week]')
                        self.assertEqual(len(cells), 26)
                        self.assertEqual([int(c.get('data-total')) for c in cells], expected)
                        self.assertEqual(root.get('width'), '788' if mobile else '960')
                        heads = root.findall('.//*[@class="head"]')
                        self.assertEqual(len(heads), 2)
                        self.assertNotEqual(heads[0][0].get('d'), heads[1][0].get('d'))
                        self.assertIsNotNone(heads[0].find('.//*[@class="eyes"]'))
                        self.assertIsNotNone(heads[1].find('.//*[@class="smile"]'))
                        self.assertEqual(len(root.findall('.//*[@class="bat"]')), 2)
                        self.assertEqual(len(root.findall('.//*[@class="roll"]')), 1)
                        labels = [e.text for e in root.findall('.//{*}text')]
                        self.assertTrue(labels)
                        self.assertTrue(all(label in pond.MONTHS for label in labels))
                        self.assertIn('prefers-reduced-motion:no-preference', svg)
                        self.assertNotIn('<script', svg)

    def test_no_activity(self):
        days = pond.calendar_window(samples(dt.date(2026, 1, 1)))
        root = ET.fromstring(pond.render(days))
        self.assertEqual(len(root.findall('.//*[@data-total="0"]/{*}circle')), 26)

    def test_arc_endpoints_and_clearance(self):
        cases = [[0] * 26, [15] * 26, [0, 150] * 13]
        for i in range(26):
            totals = [1] * 26
            totals[i] = 10000
            cases.append(totals)
        for totals in cases:
            for mobile in (False, True):
                width, xs, tops, radius = pond.layout(totals, mobile)
                frames, hits = trajectory(xs, tops, width, radius)
                self.assertEqual(frames[0][1:], frames[-1][1:])
                self.assertTrue(all(a[0] < b[0] for a, b in zip(frames, frames[1:])))
                self.assertTrue(all(radius < y < pond.BASELINE for _, _, y in frames))
                cap = 4.8 if mobile else 6.6
                for _, x, y in frames:
                    for cx, top in zip(xs, tops):
                        if abs(x - cx) <= radius + cap:
                            self.assertGreaterEqual((cx-x)**2 + max(0, top+cap-y)**2,
                                                    (radius + cap)**2)
                self.assertEqual([i for _, i, _, _ in hits if i in (-1, 26)], [-1, 26])
                for t, i, x, y in hits:
                    self.assertIn((t, x, y), frames)
                    if 0 <= i < len(xs):
                        self.assertAlmostEqual(y + radius + .5, tops[i])
                        self.assertEqual(x, xs[i])


if __name__ == '__main__':
    unittest.main()
