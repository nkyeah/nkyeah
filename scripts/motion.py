"""Native SVG/CSS, no scripting or webfonts needed in a GitHub README."""
from math import atan2, degrees


def arc():
    # Rotate the fish tangent to the parabola, sampling at 40 ms intervals.
    keys = ['0%,28%{opacity:0;transform:translate(325px,151px) rotate(70deg)}']
    for i in range(1,40):
        t = i/40
        x, y = 325 - 118*t, 151 - 4*79*t*(1-t)
        a = degrees(atan2(316*(1-2*t),118))
        keys.append(f'{28+16*t:.2f}%{{opacity:1;transform:translate({x:.2f}px,{y:.2f}px) rotate({a:.2f}deg)}}')
    keys.append('44%,100%{opacity:0;transform:translate(207px,151px) rotate(-70deg)}')
    return '@keyframes catchFish{' + ''.join(keys) + '}'


def style(c):
    return '<style>' + arc() + """
    text{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Helvetica Neue",Arial,sans-serif;
         font-variant-numeric:tabular-nums}
    .muted{fill:MUTED}
    @keyframes tail{0%,100%{transform:rotate(0)}48%{transform:rotate(5deg)}}
    @keyframes blink{0%,12%,15%,74%,77%,100%{transform:scaleY(1)}
                     13.5%,75.5%{transform:scaleY(.1)}}
    @keyframes watch{0%,29%,47%,100%{transform:rotate(0)}
                     35%,38%{transform:rotate(-5deg)}}
    @keyframes smile{0%,31%,45%,100%{opacity:1}32%,44%{opacity:0}}
    @keyframes curious{0%,31%,45%,100%{opacity:0}32%,44%{opacity:1}}
    @keyframes bob{0%,24%,41%,55%,100%{transform:translateY(0)}
                   13%,30%,44%,73%{transform:translateY(-2px)}
                   28%,42%,84%{transform:translateY(2px)}}
    @keyframes ripple{0%,100%{transform:scaleX(.91)}50%{transform:scaleX(1.09)}}
    @keyframes pulse{0%,31%,59%,100%{transform:scale(.7);opacity:0}
                     35%,47%{transform:scale(.87);opacity:.88}
                     45%,57%{transform:scale(1.25);opacity:0}}
    @keyframes drop{0%,7%,100%{opacity:0;transform:translateY(11px) scale(.65)}
                    1%{opacity:.9;transform:translateY(0) scale(.8)}
                    3.5%{opacity:1;transform:translateY(-4px) scale(1)}
                    6.9%{opacity:0;transform:translateY(7px) scale(1.22)}}
    @keyframes ring{0%,12%,100%{opacity:0;transform:scale(.1)}
                    1%{opacity:.74;transform:scale(.47)}
                    11.9%{opacity:0;transform:scale(1.5)}}
    @keyframes floatFish{0%,100%{transform:translate(0,0)}50%{transform:translate(-1.3px,-1px)}}
    @media (prefers-reduced-motion:no-preference){
      .jump{animation:catchFish 10s linear infinite}
      .tail{animation:tail 5s ease-in-out infinite;transform-origin:68px 126px}
      .eyes{animation:blink 10s infinite;transform-origin:115px 45px}
      .head{animation:watch 10s infinite;transform-origin:104px 71px}
      .bob{animation:bob 10s infinite}
      .ripples{animation:ripple 5s ease-in-out infinite;transform-origin:302px 130px}
      .splash{animation:drop 10s ease-out infinite}
      .ring{animation:ring 10s ease-out infinite}
      .first{animation-delay:2.87s}.second{animation-delay:4.23s}
      .opposite .jump,.opposite .head,.opposite .bob{animation-delay:-5s}
      .opposite .first{animation-delay:-2.13s}.opposite .second{animation-delay:-.77s}
      .smile{animation:smile 10s -5s infinite}
      .curious{animation:curious 10s -5s infinite}
      .opposite .tail,.opposite .ripples{animation-delay:-1.75s}
      .pulse{animation:pulse 10s infinite}
      .swim{animation:floatFish 5s ease-in-out infinite}
      .s1{animation-delay:-1.25s}.s2{animation-delay:-2.5s}.s3{animation-delay:-3.75s}
    }
    </style>""".replace('MUTED',c['muted'])
