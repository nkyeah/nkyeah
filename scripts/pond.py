"""Render the 26 most recent GitHub calendar columns into four animated SVGs.

Run with GITHUB_TOKEN set, or pass --input dates.json (ISO date to public
contribution count). Uses only the Python standard library.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from drawing import at, group, palette, sketch, symbols, text, use
from motion import style

COLUMNS = 26
PROFILE_TZ = dt.timezone(dt.timedelta(hours=8))
THRESHOLDS = (1, 5, 20, 50)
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
                  'Content-Type': 'application/json', 'User-Agent': 'commit-pond'})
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


def date_label(day):
    return f'{MONTHS[day.month-1]} {day.day}'


def masthead(days, best, mobile):
    total = sum(n for _, n in days)
    left, y, h, small = (21, 40, 30, 15.5) if mobile else (42, 86, 48, 21)
    baseline = y + (26 if mobile else 37)
    title = text(left, y, 'Commit Pond', h, 600, 'ink', tracking=-h*.045)
    info = text(left, baseline, f'{total:,} contributions in 26 weeks', small, tracking=-.35)
    if not total:
        return title + info
    day, count = best
    peak = text(left, baseline, f'{date_label(day)}  ·  {count:,} contributions',
                small, 500, 'blue', tracking=-.35)
    return (title + group(info, 'class="total"')
            + group(peak,'class="peak" opacity="0"'))


def school(days, best, c, mobile, top):
    labels, cells, months = [], [], []
    x0, dx, dy = (58,25,22) if mobile else (105,32,26)
    size = 13 if mobile else 16
    for i, (day, n) in enumerate(days):
        col, row = divmod(i,7)
        x, y = x0 + dx*col, top + dy*row
        if not i or day.day == 1:
            if months and x - months[-1][0] < 40:
                months.pop()
            months.append((x, MONTHS[day.month-1]))
        level = sum(n >= cutoff for cutoff in THRESHOLDS) - 1
        if n:
            glyph = group(use(f'fish{level}'),f'class="swim s{(row+col*2)%4}"')
            if (day, n) == best:
                glyph += (f'<ellipse rx="13" ry="10" class="pulse" fill="none" '
                          f'stroke="{c["blue"]}" stroke-width="1.4" opacity="0"/>')
        else:
            glyph = f'<circle r="2.6" fill="{c["quiet"]}"/>'
        description = f'{day.isoformat()} · {n} contribution' + ('' if n == 1 else 's')
        cell = f'<title>{description}</title>' + at(0,0,glyph,.86 if mobile else 1)
        cells.append(group(cell, f'transform="translate({x} {y})" data-day="{day}" data-count="{n}"'))
    for x, month in months:
        labels.append(text(x, top-dy, month, size, 500, anchor='middle', tracking=-.15))
    for i, day_name in enumerate(('Mon','Wed','Fri')):
        labels.append(text(17 if mobile else 42, top+(2*i+1)*dy+size*.34,
                           day_name, size, tracking=-.12))
    return ''.join(labels + cells)


def legend(c, days, mobile):
    first, last = days[0][0], days[-1][0]
    since = date_label(first)
    if first.year != last.year:
        since += f', {first.year}'
    dates = f'{since} – {date_label(last)}, {last.year}'
    y = 605 if mobile else 436
    items = []
    if not mobile:
        items.append(text(42,y, dates,16, tracking=-.18))
    locations = (36,90,153,220,293) if mobile else (530,589,665,746,837)
    for i,x in enumerate(locations):
        glyph = use(f'fish{i-1}') if i else f'<circle r="2.6" fill="{c["quiet"]}"/>'
        items.append(at(x,y-5,glyph,.87 if mobile else 1))
        name = f'{THRESHOLDS[i-1]}+' if i else '0'
        items.append(text(x+(16 if i else 10),y,name,14 if mobile else 16))
    return ''.join(items)


def render(days, night, mobile=False):
    total = sum(n for _,n in days)
    best = max(days, key=lambda d: d[1])
    title = f'Commit Pond · {total:,} contributions'
    desc = (f'{days[0][0]} to {days[-1][0]}. A line drawing of a cat fishing. '
            'One column per week, Sunday at the top. A dot means no activity. '
            'Each fish represents one active day. Fish grow larger and turn '
            'from outlines to solid blue at 1, 5, 20 and 50 contributions.')
    if total:
        desc += f' Peak: {best[1]:,} on {best[0]}.'
    c = palette(night)
    if mobile:
        width,height = 380,630
        art = at(82,86,sketch(c),.74)
        grid = school(days[:91],best,c,True,240) + school(days[91:],best,c,True,430)
    else:
        width,height = 960,472
        art = at(542,17,sketch(c))
        grid = school(days,best,c,False,228)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           'role="img" aria-labelledby="title desc" stroke-linejoin="round" stroke-linecap="round">\n'
           f'<title id="title">{title}</title><desc id="desc">{desc}</desc>\n'
           f'<defs>{symbols(c)}</defs>{style(c)}\n'
           f'<rect width="{width}" height="{height}" fill="{c["paper"]}"/>\n'
           + masthead(days,best,mobile) + art + grid + legend(c,days,mobile) + '</svg>\n')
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
    for night,filename in ((False,'pond.svg'),(True,'pond-dark.svg')):
        for mobile in (False,True):
            target = filename.replace('.svg','-mobile.svg') if mobile else filename
            (args.out/target).write_text(render(days,night,mobile),encoding='utf-8')


if __name__ == '__main__':
    main()
