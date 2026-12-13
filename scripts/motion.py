"""Plan a closed path between the two paws and the tops of the weekly bars."""
import math

from drawing import at, group

SECONDS = 10.4
SAMPLES = 28


def trajectory(xs, tops, width, radius):
    # Follow the original beat unless new activity would put a bar in the way.
    end = len(xs)
    route = [-1, 3, 8, 13, 17, 22, end, 19, 16, 12, 7, 2, -1]
    points = {i: (x, top - radius - .5) for i, (x, top) in enumerate(zip(xs, tops))}
    points[-1], points[end] = (172, 132), (width - 172, 132)
    frames, hits = [], []
    cap = .3 * (xs[1] - xs[0])
    reach = radius + cap + .5

    def bounce(a, b, start):
        x1, y1 = points[a]
        x2, y2 = points[b]
        rise = 40 + abs(x2 - x1) * .145
        # For y(u) = lerp(y1,y2,u) - 4*rise*u*(1-u), this bound
        # keeps the entire ball below the top margin, even for uneven bars.
        margin = radius + 5
        limit = (math.sqrt(y1 - margin) + math.sqrt(y2 - margin)) ** 2 / 4
        for i in range(min(a, b) + 1, max(a, b)):
            u = (xs[i] - x1) / (x2 - x1)
            need = (y1 + (y2 - y1) * u - points[i][1] + 6) / (4 * u * (1 - u))
            if need > limit:
                # Bounce on the tallest obstruction instead of leaving the canvas.
                peak = min(range(min(a, b) + 1, max(a, b)), key=tops.__getitem__)
                middle = bounce(a, peak, start)
                return bounce(peak, b, middle)
            rise = max(rise, need)
        rise = min(rise, limit)
        duration = math.sqrt(rise)
        hits.append((start, a, x1, y1))
        for step in range(SAMPLES):
            u = step / SAMPLES
            x = x1 + (x2 - x1) * u
            y = y1 + (y2 - y1) * u - 4 * rise * u * (1 - u)
            # The edge of the ball must clear rounded bar caps as well as their centers.
            for cx, top in zip(xs, tops):
                if abs(x - cx) < reach:
                    ceiling = top + cap - math.sqrt(reach ** 2 - (x - cx) ** 2)
                    y = min(y, ceiling)
            frames.append((start + duration * u, x, y))
        return start + duration

    elapsed = 0
    for first, last in zip(route, route[1:]):
        elapsed = bounce(first, last, elapsed)
    frames.append((elapsed, *points[-1]))
    return frames, hits


def animation(c, xs, tops, width, radius):
    frames, hits = trajectory(xs, tops, width, radius)
    total = frames[-1][0]
    keys = ''.join(f'{t * 100 / total:.3f}%{{transform:translate({x:.2f}px,{y:.2f}px)}}'
                   for t, x, y in frames)
    right = next(t for t, i, _, _ in hits if i == len(xs))
    sparks, delays = [], []
    for j, (t, i, x, y) in enumerate(hits):
        if 0 <= i < len(xs):
            d = 'M-10 11 l-4 -4 M10 11 l4 -4 M-11 15h-6 M11 15h6'
        else:
            d = 'M-13 9 l-5 4 M13 9 l5 4 M-10 16 l-1 4 M10 16 l1 4'
        marks = f'<path d="{d}" stroke="{c["blue"]}" fill="none" stroke-width="2.2"/>'
        sparks.append(at(x, round(y, 2), group(marks, f'opacity="0" class="pop{j}"'), round(radius / 13, 4)))
        delays.append(f'.pop{j}{{animation:plink {SECONDS}s linear {SECONDS * (t / total - 1):.4f}s infinite}}')

    trail = ''.join(
        group(f'<circle r="{size}" fill="{c["blue"]}" opacity="{alpha}"/>',
              f'class="roll ghost" opacity="0" style="animation-delay:{lag - SECONDS:.3f}s"')
        for lag, size, alpha in [(.22, 2.2, .21), (.145, 3.4, .3), (.075, 4.5, .44)]
    )
    css = f"""
    <style>
    text{{font-family:-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif}}
    .muted{{fill:{c['muted']}}}
    @keyframes blink{{0%,19%,22%,68%,71%,100%{{transform:scaleY(1)}}20.5%,69.5%{{transform:scaleY(.08)}}}}
    @keyframes wag{{0%,100%{{transform:rotate(0deg)}}50%{{transform:rotate(8deg)}}}}
    @keyframes happy{{0%,36%,68%,100%{{opacity:1}}37%,67%{{opacity:0}}}}
    @keyframes look{{0%,36%,68%,100%{{opacity:0}}37%,67%{{opacity:1}}}}
    @keyframes roll{{{keys}}}
    @keyframes turn{{to{{transform:rotate(1440deg)}}}}
    @keyframes pat{{0%,100%{{transform:rotate(1deg)}}1.7%{{transform:rotate(-17deg)}}6%,95%{{transform:rotate(21deg)}}}}
    @keyframes up{{0%,100%{{transform:rotate(-5deg)}}7%{{transform:rotate(-8deg)}}23%,80%{{transform:rotate(0)}}95%{{transform:rotate(3deg)}}}}
    @keyframes plink{{0%,5%,100%{{opacity:0;transform:scale(.22)}}1%{{opacity:1;transform:scale(.72)}}4.99%{{opacity:0;transform:scale(1.45)}}}}
    @media (prefers-reduced-motion:no-preference){{
      .eyes{{animation:blink {SECONDS}s infinite;transform-origin:115px 45px}}
      .tail{{animation:wag {SECONDS / 4}s ease-in-out infinite;transform-origin:68px 126px}}
      .other .tail{{animation-delay:-.9s}}
      .smile{{animation:happy {SECONDS}s infinite}}
      .curious{{animation:look {SECONDS}s infinite}}
      .roll{{animation:roll {SECONDS}s linear infinite}}
      .ghost{{opacity:1}}
      .turn{{animation:turn {SECONDS}s linear infinite}}
      .bat{{animation:pat {SECONDS}s infinite;transform-origin:122px 95px}}
      .head{{animation:up {SECONDS}s infinite;transform-origin:104px 71px}}
      .other .bat,.other .head{{animation-delay:{SECONDS * (right / total - 1):.4f}s}}
      {''.join(delays)}
    }}
    </style>"""
    return css, ''.join(sparks) + trail
