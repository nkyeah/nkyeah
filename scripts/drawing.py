"""Monoline cats and yarn for the GitHub contribution chart."""
from html import escape


def at(x, y, markup, scale=1):
    return f'<g transform="translate({x} {y}) scale({scale})">{markup}</g>\n'


def group(markup, attrs):
    return f'<g {attrs}>{markup}</g>\n'


def text(x, y, content, size=15, weight=400, color='muted', anchor='start', tracking=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" class="{color}" letter-spacing="{tracking}">'
            + escape(str(content)) + '</text>\n')


def palette(night):
    colors = ({
        'paper': '#0d1117', 'ink': '#f5f5f7', 'muted': '#a6aab2', 'quiet': '#40454e',
        'blue': '#409cff', 'bits': ('#8097b1','#78bafa','#539fff','#2689ff')
    } if night else {
        'paper': '#ffffff', 'ink': '#1d1d1f', 'muted': '#68686e', 'quiet': '#d4d6dc',
        'blue': '#007aff', 'bits': ('#879eb7','#4099f0','#329aff','#0068df')
    })
    return colors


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
      {paw()}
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
      {paw()}
    </g>"""


def paw():
    return """
      <g class="bat">
        <path d="M121 88 C136 92 143 83 148 74
          C153 65 166 71 162 81 C156 97 145 106 121 105"/>
        <path d="M154 76 L156 73" stroke-width="2"/>
      </g>"""


def yarn(c, radius):
    ball = f"""<g class="turn" stroke="{c['blue']}" fill="{c['paper']}" stroke-width="2.2">
      <circle r="13"/>
      <path d="M-12 -4 C-6 -4 2 -7 5 -12 M-12 3 C-6 2 6 -3 10 -8
        M-5 12 Q-3 5 -8 2 M2 13 Q4 6 -2 0 M8 10 Q8 2 3 -3 M13 4 Q12 -2 8 -6" fill="none"/>
    </g>"""
    return at(0, 0, ball, round(radius / 13, 4))
