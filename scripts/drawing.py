"""Original monoline illustration and four contribution symbols for Commit Pond."""
from html import escape


def at(x, y, markup, scale=1):
    return f'<g transform="translate({x} {y}) scale({scale})">{markup}</g>\n'


def group(markup, attrs):
    return f'<g {attrs}>{markup}</g>\n'


def text(x, y, content, size=15, weight=400, color='muted', anchor='start', tracking=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" class="{color}" letter-spacing="{tracking}">'
            + escape(str(content)) + '</text>\n')


def use(name, x=0, y=0):
    return f'<use href="#{name}" xlink:href="#{name}" x="{x}" y="{y}"/>'


def palette(night):
    colors = ({
        'paper': '#0d1117', 'ink': '#f5f5f7', 'muted': '#a6aab2', 'quiet': '#40454e',
        'rule': '#353942', 'blue': '#409cff', 'bits': ('#8097b1','#78bafa','#539fff','#2689ff')
    } if night else {
        'paper': '#ffffff', 'ink': '#1d1d1f', 'muted': '#68686e', 'quiet': '#d4d6dc',
        'rule': '#d8dde4', 'blue': '#007aff', 'bits': ('#879eb7','#4099f0','#329aff','#0068df')
    })
    return colors


def symbols(c):
    # Widen the body and change from contour to solid at the two highest levels.
    parts = []
    for i, color in enumerate(c['bits']):
        fill = c['paper'] if i < 2 else color
        eye = color if i < 2 else c['paper']
        scale = (.77, .88, .97, 1.07)[i]
        w = (1.95, 1.85, 1.15, 1.30)[i]
        fish = f"""
          <path d="M4 0 C6 -1.2 7.2 -2.65 9.2 -3.7 Q10.3 -4.3 10 -2.9
                   Q9.25 0 10 2.9 Q10.3 4.3 9.2 3.7 Q6.6 2.25 4 0Z"/>
          <path d="M4.5 0 C1.4 -5.8 -5.35 -6.6 -9.55 -.85 Q-10.2 0 -9.55 .85
                   C-5.35 6.6 1.4 5.8 4.5 0Z"/>
          <circle cx="-5.6" cy="-.42" r="1.03" fill="{eye}" stroke="none"/>"""
        parts.append(group(at(0, 0, fish, scale),
                           f'id="fish{i}" stroke="{color}" stroke-width="{w}" fill="{fill}"'))
    return ''.join(parts) + '<clipPath id="above"><rect x="-50" y="-40" width="500" height="170"/></clipPath>'


def kitten(c):
    """Pointed ears, open eyes, a tiny bell and a slim curling tail."""
    ink, paper, blue = c['ink'], c['paper'], c['blue']
    return f"""
    <g stroke="{ink}" stroke-width="2.8" fill="{paper}">
      <path class="tail" d="M78 119 C59 125 27 120 31 104
        C32 99 38 99 39 94 C41 86 33 83 26 87 C7 98 17 132 56 132 H86"/>
      <path d="M86 64 C83 80 67 92 67 113 Q67 132 83 132 H122
         Q134 132 133 119 L130 73 Z"/>
      <path d="M83 102 Q97 99 97 119 Q111 119 110 128
         Q110 132 106 132 H88" fill="none"/>
      <path d="M109 93 L110 124 Q110 132 119 132 H126
         C134 132 134 120 124 119 L124 99" />
      <path d="M83 72 Q105 82 130 74" fill="none" stroke="{blue}" stroke-width="4.2"/>
      <circle cx="116" cy="79" r="4.2" fill="{blue}" stroke="{paper}" stroke-width="1.5"/>
      <g class="head">
        <path d="M68 33 L69 10 Q70 3.4 76 7 L95 20 Q107 17 119 20
          L136 7 Q142 2.7 143 10 L145 35
          C157 54 145 73 117 74 L98 74
          C73 73 59 62 63 44 Q64 38 68 33Z"/>
        <g class="eyes" fill="{ink}" stroke="none">
          <ellipse cx="98" cy="45" rx="2.55" ry="3.5"/>
          <ellipse cx="132" cy="45" rx="2.55" ry="3.5"/>
        </g>
        <g fill="none" stroke-width="2.2">
          <path d="M109 54 Q112 59 116 53 Q120 59 123 54"/>
          <path d="M113 50 Q116 49 119 50 L116 53Z" fill="{ink}"/>
          <path d="M80 51 L57 48 M80 57 L58 60 M142 51 L155 49 M142 57 L155 60" stroke-width="2.05"/>
        </g>
      </g>
      {rod_and_paw()}
    </g>"""


def tabby(c):
    """A round-cheeked kitten with soft ears, a striped tail and a neckerchief."""
    ink, paper, blue = c['ink'], c['paper'], c['blue']
    return f"""
    <g stroke="{ink}" stroke-width="2.8" fill="{paper}">
      <g class="tail">
        <path d="M80 132 H53 C24 132 12 118 15 98
          C16 88 24 79 35 77 C48 75 51 91 40 95
          C25 100 33 117 58 115 L82 114Z"/>
        <path d="M23 83 Q32 83 35 97 M15 103 Q23 99 32 104
          M29 126 Q28 117 40 112 M47 131 Q44 123 52 116" fill="none" stroke-width="2.5"/>
      </g>
      <path d="M78 70 C69 81 56 92 56 110 Q56 132 80 132 H123
        Q137 132 135 113 Q133 86 126 69Z"/>
      <path d="M76 104 C85 101 95 106 94 119
        C106 118 110 132 100 132 H80" fill="none"/>
      <path d="M107 100 V123 Q107 132 115 132 H126
        C137 132 134 119 122 119 L122 98"/>
      <path d="M66 86 Q74 86 79 91 M60 96 Q66 96 70 100" fill="none"/>
      <path d="M76 71 Q106 80 133 71 Q128 85 116 94
        Q114 96 111 94 L79 79Z" fill="{blue}" stroke="{blue}" stroke-width="1.6"/>
      <g class="head">
        <path d="M62 37 C59 26 60 12 66 9 Q75 5 91 21
          Q106 17 120 21 C128 14 138 9 143 13 Q149 19 146 37
          C165 64 143 79 113 79 H98 C65 79 44 65 62 37Z"/>
        <path d="M94 21 Q94 27 98 31 M106 20 V34 M118 21 Q119 26 115 31"
              fill="none" stroke-width="3.35"/>
        <g class="smile" stroke-width="3" fill="none">
          <path d="M91 50 Q96 42 102 50 M125 50 Q131 42 136 50"/>
        </g>
        <g class="curious" fill="{ink}" stroke="none" opacity="0">
          <ellipse cx="97" cy="48" rx="3" ry="3.7"/>
          <ellipse cx="131" cy="48" rx="3" ry="3.7"/>
        </g>
        <g fill="none" stroke-width="2.3">
          <path d="M106 58 Q109 64 114 57 Q118 64 122 58"/>
          <path d="M111 54 Q114 53 117 54 L114 57Z" fill="{ink}"/>
          <path d="M74 53 49 50 M75 60 52 64 M143 54 159 52 M142 60 158 64" stroke-width="2.05"/>
        </g>
      </g>
      {rod_and_paw()}
    </g>"""


def rod_and_paw():
    return """
      <path d="M132 109 Q208 -1 302 38" stroke-width="2.85" fill="none"/>
      <path d="M132 109 L144 92" stroke-width="4.8" fill="none"/>
      <path d="M123 86 C130 92 137 88 143 84
               C153 78 160 90 150 97 Q137 108 119 101" />
      <path d="M145 88 L149 86" stroke-width="1.8" fill="none"/>"""


def jump(c):
    # Keep the calendar symbols stationary while the independent fish leaps.
    blue, paper = c['blue'], c['paper']
    return f"""
    <g clip-path="url(#above)">
      <g class="jump" opacity="0" fill="{paper}" stroke="{blue}" stroke-width="2.7">
        <path d="M8 0 Q13 -5 19 -7 Q21 -8 20 -5 Q18 0 20 5 Q21 8 19 7 Q13 5 8 0Z"/>
        <path d="M9 0 C1 -14 -12 -11 -19 -1 Q-20 0 -19 1 C-12 11 1 14 9 0Z"/>
        <circle cx="-11" cy="-1.5" r="1.85" fill="{blue}" stroke="none"/>
      </g>
      <g stroke="{blue}" stroke-width="2.1" fill="none">
       <g transform="translate(320 129)"><path class="splash first" opacity="0"
         d="M-12 -8 l-4 -4 M-6 -13 l-1.5 -5 M10 -9 l4 -5"/></g>
       <g transform="translate(213 129)"><path class="splash second" opacity="0"
         d="M-12 -8 l-4 -4 M-6 -13 l-1.5 -5 M10 -9 l4 -5"/></g>
      </g>
    </g>
    <g fill="none" stroke="{blue}" stroke-width="1.65">
      <g transform="translate(320 130)"><ellipse class="ring first" rx="23" ry="4" opacity="0"/></g>
      <g transform="translate(213 130)"><ellipse class="ring second" rx="23" ry="4" opacity="0"/></g>
    </g>"""


def sketch(c, character):
    ink, blue, rule = c['ink'], c['blue'], c['rule']
    water = f"""
    <g fill="none" stroke-width="2.15" stroke="{ink}">
      <path d="M-11 132 H169 Q177 132 177 140 V146" stroke-width="2.65"/>
      <path d="M166 146 Q166 142 162 142 H128"/>
      <path d="M196 130 H276 M327 130 H371 M270 138 H282 M321 138 H338"
            stroke="{rule}" stroke-width="1.85"/>
      <path d="M278 130 H292 M312 130 H326 M296 138 H308" stroke="{blue}" class="ripples"/>
      <path d="M302 38 Q307 70 302 123" stroke-width="1.65"/>
      <g class="bob">
        <path d="M302 112 V120" stroke="{blue}" stroke-width="2.5"/>
        <path d="M296 125 A6 6 0 1 1 308 125 L308 129 H296Z" stroke="none" fill="{blue}"/>
      </g>
    </g>"""
    return group(water + character(c) + jump(c),
                 'stroke-linejoin="round" stroke-linecap="round"')
