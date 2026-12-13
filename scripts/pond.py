"""Render the 26 most recent GitHub calendar columns into four animated SVGs.

Run with GITHUB_TOKEN set, or pass --input dates.json (ISO date to public
contribution count). Uses only the Python standard library.
"""
import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from drawing import at, group, kitten, palette, tabby, text, yarn
from motion import animation

COLUMNS = 26
PROFILE_TZ = dt.timezone(dt.timedelta(hours=8))
BASELINE = 191
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
QUERY = """
query calendar($login: String!, $start: DateTime!, $end: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $start, to: $end) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def first_sunday(last):
    return last - dt.timedelta(days=(last.weekday()+1) % 7 + 7*(COLUMNS-1))


def query_dates(now):
    # Select GitHub date labels through today's date in Beijing, even on UTC runners.
    last = now.astimezone(PROFILE_TZ).date()
    return {'start': f'{first_sunday(last)}T00:00:00Z', 'end': f'{last}T23:59:59Z'}


def download(login):
    dates = query_dates(dt.datetime.now(dt.timezone.utc))
    req = Request('https://api.github.com/graphql', json.dumps({
        'query': QUERY, 'variables': {'login': login, **dates}
    }).encode(), {'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'],
                  'Content-Type': 'application/json', 'User-Agent': 'yarn-rally'})
    with urlopen(req, timeout=30) as response:
        payload = json.load(response)
    if payload.get('errors'):
        raise ValueError('GitHub could not return a full contribution calendar')
    calendar = payload['data']['user']['contributionsCollection']['contributionCalendar']
    rows = [d for w in calendar['weeks'] for d in w['contributionDays']]
    counts = {d['date']: d['contributionCount'] for d in rows}
    if len(counts) != len(rows) or sum(counts.values()) != calendar['totalContributions']:
        raise ValueError('Inconsistent calendar')
    if not counts or max(counts) != dates['end'][:10]:
        raise ValueError('Unexpected end date in GitHub calendar')
    return counts


def calendar_window(raw):
    by_day = {dt.date.fromisoformat(day): n for day,n in raw.items()}
    if not by_day or not all(type(n) is int and n >= 0 for n in by_day.values()):
        raise ValueError('Missing or invalid daily totals')
    last = max(by_day)
    first = first_sunday(last)
    dates = [first + dt.timedelta(days=d) for d in range((last-first).days + 1)]
    if any(day not in by_day for day in dates):
        raise ValueError('Incomplete calendar, refusing to fill gaps with empty days')
    return [(day, by_day[day]) for day in dates]


def layout(values, mobile):
    width, start, step, radius = (788, 194, 16, 10.5) if mobile else (960, 205, 22, 13)
    xs = [start + i * step for i in range(COLUMNS)]
    peak = max(values) or 1
    # Square-root scaling keeps quiet weeks visible beside a busy one.
    tops = [BASELINE - (10 + 99 * math.sqrt(n / peak) if n else 7.4) for n in values]
    return width, xs, tops, radius


def render(days, night=False, mobile=False):
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    totals = [sum(n for _, n in week) for week in weeks]
    width, xs, tops, radius = layout(totals, mobile)
    c = palette(night)
    css, effects = animation(c, xs, tops, width, radius)
    half = 4.8 if mobile else 6.6
    art = []
    for i, (week, n, x, y) in enumerate(zip(weeks, totals, xs, tops)):
        first, last = week[0][0], week[-1][0]
        if n:
            color = c['bits'][sum(n >= step for step in (6, 35, 130))]
            bar = (f'<rect x="{x - half:.1f}" y="{y:.2f}" width="{2 * half}" '
                   f'height="{BASELINE - y:.2f}" rx="{half}" fill="{color}"/>')
        else:
            bar = f'<circle cx="{x}" cy="{BASELINE - 3.8}" r="3.6" fill="{c["quiet"]}"/>'
        art.append(group(f'<title>{first} to {last} · {n}</title>' + bar,
                         f'data-week="{i}" data-total="{n}"'))
        if i and first.month != weeks[i - 1][0][0].month:
            art.append(text(x, 217, MONTHS[first.month - 1], 17 if mobile else 14,
                            500, 'muted', 'middle', -.1))

    art.append(at(4, 59, kitten(c)))
    art.append(group(at(4, 59, tabby(c)), f'class="other" transform="translate({width} 0) scale(-1 1)"'))
    art.append(f'<path d="M15 {BASELINE}H170 M{width - 170} {BASELINE}H{width - 15}" '
               f'fill="none" stroke="{c["ink"]}" stroke-width="2.7"/>')
    art.append(effects)
    # A safe static position when animation is disabled.
    art.append(group(yarn(c, radius), f'class="roll" transform="translate({width // 2} 52)"'))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="238" '
           f'viewBox="0 0 {width} 238" role="img" stroke-linecap="round" stroke-linejoin="round">'
           '<title>Two kittens playing with yarn across 26 weeks of GitHub contributions</title>'
           f'{css}<rect width="{width}" height="238" fill="{c["paper"]}"/>\n'
           + ''.join(art) + '</svg>\n')
    ET.fromstring(svg)
    return svg


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--user', default=os.getenv('GITHUB_REPOSITORY_OWNER', 'nkyeah'))
    cli.add_argument('--input', type=Path, help='offline JSON input')
    cli.add_argument('--out', type=Path, default=Path('dist'))
    args = cli.parse_args()
    raw = json.loads(args.input.read_text(encoding='utf-8')) if args.input else download(args.user)
    days = calendar_window(raw)
    print(f'{days[0][0]} to {days[-1][0]}: {sum(n for _, n in days)} contributions, '
          f'{sum(n > 0 for _,n in days)} active days.')
    args.out.mkdir(parents=True, exist_ok=True)
    for night,filename in ((False, 'yarn.svg'), (True, 'yarn-dark.svg')):
        for mobile in (False,True):
            target = filename.replace('.svg','-mobile.svg') if mobile else filename
            (args.out/target).write_text(render(days,night,mobile),encoding='utf-8')


if __name__ == '__main__':
    main()
