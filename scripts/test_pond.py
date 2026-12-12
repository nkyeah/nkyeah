"""Offline checks for dates, data integrity, both themes and both layouts."""
import datetime as dt
import json
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import pond


def samples(end, fill=0):
    return {str(end-dt.timedelta(days=i)): fill for i in range(370)}


class PondTests(unittest.TestCase):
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
        end = dt.date(2028, 3, 4)
        raw = samples(end)
        values = [0,1,4,5,19,20,49,50,208]
        for i,n in enumerate(values):
            raw[str(end-dt.timedelta(days=8-i))] = n
        days = pond.calendar_window(raw)
        for mobile in (False, True):
            for night in (False, True):
                with self.subTest(mobile=mobile,night=night):
                    svg = pond.render(days, night, mobile)
                    root = ET.fromstring(svg)
                    cells = root.findall('.//*[@data-day]')
                    self.assertEqual([(c.get('data-day'),int(c.get('data-count'))) for c in cells],
                                     [(str(d),n) for d,n in days])
                    self.assertEqual(len(cells), 182)
                    self.assertEqual(cells[-5].get('data-day'), '2028-02-29')
                    heads = root.findall('.//*[@class="head"]')
                    self.assertEqual(len(heads), 2)
                    self.assertNotEqual(heads[0][0].get('d'), heads[1][0].get('d'))
                    self.assertIsNotNone(heads[0].find('.//*[@class="eyes"]'))
                    self.assertIsNotNone(heads[1].find('.//*[@class="smile"]'))
                    self.assertIsNotNone(heads[1].find('.//*[@class="curious"]'))
                    self.assertEqual(len(root.findall('.//*[@class="jump"]')), 2)
                    labels = [e.text for e in root.findall('.//{*}text')]
                    for label in labels:
                        self.assertNotIn('Commit Pond', label)
                        self.assertNotIn('contributions', label)
                        self.assertNotIn(label, ('0','1+','5+','20+','50+'))
                    self.assertEqual(len(root.findall('.//{*}use')), len(values)-1)
                    self.assertIn('prefers-reduced-motion',svg)
                    self.assertNotIn('<script', svg)
                    ids = [e.get('id') for e in root.iter() if e.get('id')]
                    self.assertEqual(len(ids),len(set(ids)))
                    for elem in root.iter():
                        href = elem.get('href')
                        if href:
                            self.assertIn(href,['#'+ident for ident in ids])
                    found = [c.find('.//{*}use').get('href') for c in cells[-8:]]
                    self.assertEqual(found, ['#fish0','#fish0','#fish1','#fish1',
                                             '#fish2','#fish2','#fish3','#fish3'])

    def test_no_activity(self):
        days = pond.calendar_window(samples(dt.date(2026, 1, 1)))
        svg = pond.render(days, False)
        self.assertNotIn('class="peak"',svg)
        self.assertNotIn('class="swim ',svg)
        self.assertEqual(len(ET.fromstring(svg).findall('.//*[@data-count="0"]')),len(days))


if __name__ == '__main__':
    unittest.main()
