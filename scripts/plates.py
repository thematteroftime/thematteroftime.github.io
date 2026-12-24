"""Mathematical illustrations for the research links and page margins."""
from math import cos, sin, exp, pi, atan2, degrees

def curve(points):
    return "M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in points)

def piano():
    # One octave, C through C, viewed obliquely. Highlight the G key.
    keys=['<g transform="translate(51 53) skewX(-22)">']
    for i in range(8):
        y = 5 if i == 4 else 0
        keys.append(f'<path d="M{i*27} {y}h27v58h-27z m0 58v7h27v-7" class="{"rust" if i==4 else "ink"}"/>')
    keys.append('<rect x="108" y="5" width="27" height="58" fill="var(--accent)" fill-opacity=".12" stroke="none"/>')
    for i in (1,2,4,5,6):
        keys.append(f'<path d="M{i*27-7} -4h14v38h-14z m0 38v5h14v-5" fill="var(--paper)"/><path d="M{i*27-7} -4h14v38h-14Z" fill="url(#hatch)"/>')
    keys.append('</g>')
    keys.append('<path class="fine" d="M12 125H261M17 31H245M154 9V120" stroke-dasharray="2 4"/>')
    keys.append('<path d="M154 18V92M149 85L154 92 159 85" class="rust"/><circle cx="154" cy="98" r="3.2" class="point"/><text x="162" y="22">F(t)</text>')
    wave=curve((24+1.2*i,31-19*sin(.19*i)*exp(-.022*i)) for i in range(93))
    return ''.join(keys)+f'<path d="{wave}" class="ink"/>'

def planning():
    # Consecutive poses along the tangent to a smooth path.
    def point(t):
        return 33+214*t, 64+32*sin(2*pi*t-.68)
    scene = ['<path class="fine" d="M9 114H268M23 8V124M36 26H240M36 60H242" stroke-dasharray="2 4"/>']
    for x,y,r in [(84,52,19),(192,79,16)]:
        scene.append(f'<circle cx="{x}" cy="{y}" r="{r+5}" class="fine" stroke-dasharray="3 3"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#hatch)"/>')
    for i in range(21):
        t=i/20
        x,y=point(t)
        a=degrees(atan2(64*pi*cos(2*pi*t-.68),214))
        cls='ink' if i%5==0 else 'fine'
        scene.append(f'<rect x="-16" y="-9" width="32" height="18" rx="2" class="{cls}" transform="translate({x:.1f} {y:.1f}) rotate({a:.2f})"/>')
    scene.append(f'<path class="rust" d="{curve(point(i/100) for i in range(101))}"/>')
    for t in [0, .5, 1]:
        x,y=point(t)
        scene.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" class="point"/>')
    return ''.join(scene)+'<text x="43" y="30">q₀</text><text x="225" y="24">q₁</text>'

def vision():
    return """
    <path class="fine" d="M33 108 122 65 245 90 152 130ZM48 100 170 123M69 90 191 113M90 80 212 103M111 70 233 93M57 112 145 70M81 117 169 75M105 122 193 80M129 126 217 84"/>
    <path d="M35 19 141 94 244 29" class="rust" stroke-dasharray="4 3"/>
    <g class="ink">
      <path d="M35 19 78 24 85 57 51 52Z M35 19 85 57 159 102M35 19 51 52 118 106M78 24 171 85M35 19 50 10 78 24M50 10 114 88"/>
      <path d="M244 29 210 24 200 48 227 56ZM244 29 200 48 113 85M244 29 227 56 159 102M210 24 137 78M244 29 234 15 210 24M234 15 118 106"/>
      <path class="tint" d="M51 52 85 57 78 24 50 10Z M210 24 200 48 227 56 234 15Z"/>
    </g>
    <ellipse cx="141" cy="94" rx="27" ry="10" class="rust"/><ellipse cx="141" cy="94" rx="17" ry="6" class="rust"/>
    <path d="M141 94V22" stroke-dasharray="3 4"/><circle cx="141" cy="94" r="3.4" class="point"/>
    <circle cx="35" cy="19" r="3" class="point"/><circle cx="244" cy="29" r="3" class="point"/>
    <text x="12" y="20">C₁</text><text x="251" y="28">C₂</text><text x="145" y="22">z</text>"""

def field():
    # Oblique projection of a two-lobe potential with one highlighted level curve.
    def pos(x,y):
        z=exp(-((x+.36)**2*6+(y-.08)**2*3.7))-.83*exp(-((x-.39)**2*6+(y+.15)**2*4.9))
        return (140+x*84-y*41, 69+16*x+21*y-50*z)
    strokes=['<path class="fine" stroke-dasharray="3 3" d="M15 74 183 110 265 68M99 32V8"/>']
    for i in range(23):
        v=i/11-1
        for axis in (0,1):
            d=curve(pos(t/22-1,v) if axis else pos(v,t/22-1) for t in range(45))
            strokes.append(f'<path class="mesh" d="{d}"/>')
    d=curve(pos(t/36-1,0) for t in range(73))
    return ''.join(strokes)+f'<path class="rust" d="{d}"/><text x="153" y="24">φ(x, y)</text>'

def contact():
    arcs=[]
    for i in range(9):
        r=15+5*i
        arcs.append(f'<ellipse cx="78" cy="69" rx="{r}" ry="{r*.82}" transform="rotate(-32 78 69)" class="{"rust" if i==2 else "fine"}"/>')
    graph=curve((125+t,96-55*exp(-((t-62)/13)**2)-16*exp(-((t-94)/5)**2)) for t in range(135))
    return ''.join(arcs)+f'<circle class="point" cx="78" cy="69" r="3"/><path d="M78 69H261M125 96H261M187 27V104" class="fine" stroke-dasharray="3 3"/><path class="ink" d="{graph}"/><text x="192" y="32">F</text>'

def glasses():
    return """
    <g class="ink">
      <path d="M13 54Q14 47 28 47H68Q76 47 74 58L69 77Q66 83 57 83H34Q20 83 18 74Z M84 58Q82 47 90 47H130Q144 47 145 54L140 74Q138 83 124 83H101Q92 83 89 77Z M73 57Q79 53 85 57"/>
      <path d="M14 55L30 30 55 33M144 55L128 30 103 33M177 32h85v57h-85zM220 89v11m-24 0h48"/>
      <path class="fine" d="M29 68l14-14m-10 18 14-14m58 10 14-14m-10 18 14-14M21 95H266" stroke-dasharray="3 3"/>
      <ellipse cx="92" cy="111" rx="16" ry="8"/><ellipse cx="92" cy="111" rx="11" ry="5"/>
      <path class="rust" d="M95 107L119 91M146 62H177" stroke-dasharray="3 3"/>
      <path class="rust" d="M197 50l11-7q10 11 21 0l12 7-5 9-6-3v22h-22V56l-6 3Z"/>
      <circle cx="161" cy="62" r="2.5" class="point"/>
    </g>"""

def director():
    return """<g class="ink" stroke-linejoin="round">
    <rect x="13" y="71" width="56" height="34" rx="6"/>
    <path d="M69 82l22-11v34L69 94Z M41 105v9m-19 7h38"/>
    <path d="M179 29h84m-74 0V18m64 11V18M170 18h38m26 0h38M204 29l7 13h20l7-13"/>
    <path d="M98 83L139 61M98 94l43 22m71-70-41 17m51-15-55 67" stroke-dasharray="6 5"/>
    </g><g class="rust"><circle cx="160" cy="62" r="7"/>
    <path d="M127 88l17-14 13 2 11 13 15-6m-26-7-13 23-21 12h-14m35-12 20 5 9 20"/></g>"""

def plate(name):
    art={'tactile':contact,'rokid-review':glasses,'rokid-director':director,'piano':piano,'svsdf':planning,'active-vision':vision,'agentic-md':field}[name]()
    return f'<svg viewBox="0 0 280 136" fill="none" stroke="currentColor" aria-hidden="true" class="plate">{art}</svg>'

def margin():
    # A family of standing waves. The same plate is reused at each edge.
    return '<svg xmlns="http://www.w3.org/2000/svg" width="740" height="380" viewBox="0 0 740 380" fill="none" stroke="#59685e" stroke-width="0.8">'+''.join(
        f'<path d="M-4 {67+i*7} C180 {325-i*4} 355 {395-i*9} 484 {168+i*4} S730 {33+i*8} 790 {100+i*7}"/>'
        for i in range(32))+'</svg>'
