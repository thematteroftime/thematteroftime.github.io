#!/usr/bin/env python3
"""Render a static, bilingual site from the same template and set of figure plates."""
from pathlib import Path
from html import escape as h
import hashlib
import json
import re
import struct
import sys
from functools import lru_cache

sys.dont_write_bytecode = True
from plates import margin, plate

ROOT = Path(__file__).resolve().parents[1]
template = (ROOT / 'src/page.html').read_text()
orbit = (ROOT / 'src/orbit.svg').read_text()
(ROOT / 'assets/waves.svg').write_text(margin())
languages = {code: json.loads((ROOT/f'content/{code}.json').read_text()) for code in ('en','zh')}
assert languages['en']['research'] == languages['zh']['research']

def structure(item):
    # Translation should preserve the order, media, poster selection and cut points.
    sections = item['sections']
    assert sum(bool(s.get('preview')) for s in sections) <= 1, item['id']
    count = 0
    outline = []
    for section in sections:
        figure = section.get('figure', {})
        if figure.get('plot') == 'matched-frame':
            # A single observation shown before and after the same-frame transform.
            assert len(figure['photos']) == 2 and figure['framing']
            count += 1
        elif figure:
            count += len(figure.get('photos', [figure]))
        outline.append((bool(section.get('heading')), bool(section.get('preview')),
                        [figure.get(k) for k in ('video','image','plot')],
                        [photo['image'] for photo in figure.get('photos', [])],
                        [t[0] for t in figure.get('steps', [])]))
    assert count <= 3, item['id']
    return item['id'], outline

for key in ('projects','experience'):
    assert list(map(structure,languages['en'][key])) == list(map(structure,languages['zh'][key])), key
assert [(p['image'],p.get('target')) for p in languages['en']['gallery']] == [
    (p['image'],p.get('target')) for p in languages['zh']['gallery']]

@lru_cache(None)
def fingerprint(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()[:12]

sources = [p for folder in ['src','scripts','assets','content'] for p in (ROOT/folder).rglob('*')
           if p.suffix in ('.html','.css','.js','.py','.svg','.json','.woff2')]
version = hashlib.sha256(''.join(fingerprint(p) for p in sorted(sources)).encode()).hexdigest()[:10]

def asset(path):
    return f'{path}?v={fingerprint(path)}'

# Keep the two small, render-critical files in the HTML on GitHub Pages.
styles = re.sub(r'url\(([^)]+)\)', lambda m: 'url('+asset('assets/'+m[1])+')',
                (ROOT/'assets/folio.css').read_text())
controls = (ROOT/'assets/folio.js').read_text()

def preview(path):
    small = 'assets/preview/' + Path(path).name
    return small if (ROOT/small).is_file() else path

def icon(d, cls=''):
    return f'<svg class="icon {cls}" aria-hidden="true" viewBox="0 0 24 24"><path d="{d}"/></svg>'

arrow = icon('M5 19 19 5M6 5H19V18','arrow')
mail = icon('M2 5h20v14H2ZM2 6l10 8L22 6')
github = '<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="M9 21.7v-3a3 3 0 0 1 .9-2.1c-4-.5-6.6-2-6.6-6.2 0-1.4.5-2.9 1.7-4.1a5 5 0 0 1 .2-4.1c1.8 0 3.7 1.4 4.3 1.7a14 14 0 0 1 5 0c.7-.4 2.5-1.7 4.3-1.7.5 1.1.7 2.6.2 4.1a6 6 0 0 1 1.7 4.1c0 4.2-2.7 5.7-6.6 6.2.7.5.9 1.3.9 2.1v3M9 20c-4 1-4.6-2.6-6.3-2.8"/></svg>'

@lru_cache(None)
def dimensions(path):
    # All site posters use lossy WebP. The native aspect ratio also reserves video space.
    with (ROOT/path).open('rb') as stream:
        header=stream.read(30)
    if header[12:16]==b'VP8 ':
        w,height=struct.unpack('<HH',header[26:30])
        return f'width="{w & 16383}" height="{height & 16383}"'
    return ''

def img(path, alt, *, full=False):
    path = path if full else preview(path)
    return f'<img src="{h(path)}" alt="{h(alt)}" loading="lazy" {dimensions(path)} decoding="async">'

def external(url, text, symbol=''):
    return f'<a href="{h(url)}" target="_blank" rel="noopener">{symbol}{h(text)}{arrow}</a>'

def build(code, dest):
    data = languages[code]
    u = data['ui']
    cn = code == 'zh'
    def heading(num, key):
        english = languages['en']['ui'][key]
        gloss = f'<i lang="en">{h(english)}</i>' if cn else ''
        return f'<div class="section-title"><span class="num">{num:02d}</span><h2>{h(u[key])}</h2>{gloss}</div>'

    def preview_panel(item):
        figures = [s for s in item['sections'] if s.get('figure')]
        return next((s['figure'] for s in figures if s.get('preview')), figures[0]['figure'])

    def research(item):
        ident=item['id']
        return f"""<article class="feature" id="entry-{ident}">
          <div class="folio-head"><span>{h(item['role'])}</span>{plate(ident)}</div>
          <h3><a href="#/work/{ident}">{h(item['name'])}{arrow}</a></h3>
          <p>{h(item['summary'])}</p>
          {media(preview_panel(item))}
          <a class="read" href="#/work/{ident}">{h(u['detailsLabel'])}{arrow}</a>
        </article>"""

    def pose_plot(caption):
        scenes=json.loads((ROOT/'content/pose-changes.json').read_text())
        rows=''
        for name,scene in scenes.items():
            n=scene['size']
            bars=''.join(f'M{(i+.5)*600/n:.2f} 48v{-angle/90*46:.2f}' for i,angle in scene['angles'])
            count=len(scene['angles'])
            largest=max(a for _,a in scene['angles'])
            rows+=f"""<div class="route-row">
              <span>{name}</span><svg aria-hidden="true" viewBox="0 0 600 48" preserveAspectRatio="none">
              <path d="M0 25H600" class="reference"/><path d="{bars}"/></svg>
              <span>{count} / {n}<small>max {largest:.2f}°</small></span></div>"""
        return f'<figure class="angles"><div class="scale"><b>{h(u["angleAxis"])}</b><span>{h(u["nodeCount"])}</span></div>{rows}<figcaption>{caption}</figcaption></figure>'

    def insertion_plot(item, in_article):
        # Ye et al., arXiv:2610.13345v4, Fig. 6a, first training round.
        values = [('RECAP',57.78), ('SFT + Int.',78.72), ('Evo-RL',88.24)]
        rows = ''.join(f'<div><span>{label}</span><i style="--asr:{rate}%" aria-hidden="true"></i><b>{rate}%</b></div>'
                       for label,rate in values)
        caption = f'<figcaption>{h(item["caption"])}</figcaption>' if in_article else ''
        return f'<figure class="insertion"><div class="rates"><span>{h(item["plotLabel"])}</span>{rows}</div>{caption}</figure>'

    def observation(item, thumbnail):
        # Same 96 px source square in each view. Bounds round outwards in the 224 px inputs.
        examples = [('locate', [(175, 149, 17, 31), (76, 74, 72, 73)]),
                    ('align', [(123, 116, 18, 31), (128, 102, 35, 35)])]
        assert len(item['stages']) == len(examples)
        switches, panels = [], []
        for i, (key, bounds) in enumerate(examples[:1] if thumbnail else examples):
            stage = item['stages'][i]
            if not thumbnail:
                switches.append(f"""<label><input type="radio" name="coin-phase" value="{key}"{' checked' if not i else ''}>
                  <span>{h(stage['name'])}</span></label>""")
            columns = []
            for j, (x, y, w, height) in enumerate(bounds):
                method = ('uniform', 'focus')[j]
                path = f'assets/vision/{key}-{method}.png'
                photo = f'<img src="{path}" alt="{h(stage["views"][j])}" loading="lazy" decoding="async" width="224" height="224">'
                box = f'<rect x="{x}" y="{y}" width="{w}" height="{height}"/>'
                label = h(item['methods'][j])
                detail = ''
                if not thumbnail:
                    label += f'<small>{h(stage["crop"] if j else item["baseline"])}</small>'
                    # A CSS viewport onto the original input pixels. Keep the native aspect ratio.
                    style = (f'aspect-ratio:{w}/{height};--scale:{22400/w:.4f}%;'
                             f'--x:{-100*x/w:.4f}%;--y:{-100*y/height:.4f}%')
                    detail = f"""<div class="enlargement">
                      <div class="pixel-window" style="{style}"><img src="{path}" loading="lazy" alt=""></div>
                      <span>{h(stage['subject'])}<b>{w} × {height} px</b></span></div>"""
                columns.append(f"""<div class="observation-column">
                  <div class="input-label">{label}</div>
                  <div class="policy-frame">{photo}<svg aria-hidden="true" viewBox="0 0 224 224">{box}</svg></div>
                  {detail}</div>""")
            source = '' if thumbnail else f'<div class="input-camera">{h(stage["camera"])} · 224 × 224</div>'
            panels.append(f'<div class="observation-pair {key}">{source}{"".join(columns)}</div>')
        if thumbnail:
            return f'<figure class="observation">{"".join(panels)}</figure>'
        return f"""<figure class="observation">
          <div class="stage-switch" role="radiogroup" aria-label="{h(item['selector'])}"><b>{h(item['selector'])}</b>{''.join(switches)}</div>
          {''.join(panels)}
          <figcaption>{h(item['caption'])}</figcaption>
        </figure>"""

    def stops(item):
        buttons = []
        for at, label, *result in item['steps']:
            minutes, seconds = int(at // 60), at % 60
            stamp = f'{minutes}:{seconds:02d}' if isinstance(at, int) else f'{minutes}:{seconds:04.1f}'
            reading = f' data-result="{h(result[0])}"' if result else ''
            buttons.append(f'<button type="button" data-time="{at}"{reading} aria-pressed="{str(at==0).lower()}"><i>{stamp}</i> {h(label)}</button>')
        bar = f'<div class="stops jumps" role="group" aria-label="{h(u["stageLabel"])}">{"".join(buttons)}</div>'
        if item.get('readout'):
            bar += f'<div class="sample travel"><span>{h(item["readout"])}</span><output>{h(item["steps"][0][2])}</output></div>'
        return bar

    def media(item, *, in_article=False, thumbnail=False):
        plot = item.get('plot')
        if plot == 'keystrokes':
            return strokes()
        if plot == 'observation':
            return observation(item, thumbnail)
        if plot == 'insertion':
            return insertion_plot(item, in_article)
        caption = h(item['caption'] if in_article else item.get('brief', item['caption']))
        if plot == 'poses':
            return pose_plot(caption)
        extra = ''
        if plot == 'views':
            sketch = (ROOT/'src/views.svg').read_text()
            labels = ''.join(f'<span>{h(t)}</span>' for t in item['labels'])
            return f'<figure class="views"><div>{sketch}<div>{labels}</div></div><figcaption>{caption}</figcaption></figure>'
        if 'photos' in item:
            pictures = []
            for photo in item['photos']:
                picture = img(photo['image'], photo['alt'], full=in_article)
                if item.get('framing'):
                    zoom, x, y = item['framing']
                    picture = f'<div class="framed" style="--zoom:{zoom};--origin:{x}% {y}%">{picture}</div>'
                label = f'<span>{h(photo["label"])}</span>' if photo.get('label') else ''
                if thumbnail:
                    pictures.append(f'<div>{picture}{label}</div>')
                else:
                    pictures.append(f'<a href="{h(photo["image"])}" target="_blank" rel="noopener">{picture}{label}</a>')
            layout = 'comparison' if all(p.get('label') for p in item['photos']) else 'setup'
            element = f'<div class="{layout}">{"".join(pictures)}</div>'
            if thumbnail:
                return f'<figure>{element}</figure>'
        elif 'video' in item:
            path = h(asset(item['video']))
            poster = item.get('poster', 'assets/'+Path(item['video']).stem+'.webp')
            cover = h(poster if in_article else preview(poster))
            compact = 'assets/video/compact/' + Path(item['video']).name
            src = f' src="{path}"'
            sources = ''
            if thumbnail and (ROOT/compact).is_file():
                src = f' src="{asset(compact)}"'
            elif (ROOT/compact).is_file():
                src = ''
                sources = f'<source media="(max-width: 900px)" src="{asset(compact)}" type="video/mp4"><source src="{path}" type="video/mp4">'
            element = f"""<div class="player"><video controls playsinline preload="none" data-poster="{cover}" {dimensions(poster)} aria-label="{caption}"{src}>{sources}</video>
            <button type="button" class="play" aria-label="{h(u['play'])} {caption}"><svg aria-hidden="true" viewBox="0 0 20 20"><path fill="currentColor" d="M5 2L18 10 5 18Z"/></svg></button></div>"""
            if item.get('steps') and not thumbnail:
                element += stops(item)
            extra = external(asset(item['video']), u['openVideo'])
        else:
            if 'credit' in item:
                extra = external(item['credit']['url'], item['credit']['label'])
            link = item.get('original',item['image'])
            element = f'<a href="{h(link)}" target="_blank" rel="noopener">{img(item["image"],item["caption"],full=in_article)}</a>'
        return f'<figure>{element}<figcaption>{caption} {extra}</figcaption></figure>'

    def entry(item):
        ident = item['id']
        target = f'#/work/{ident}'
        panel = preview_panel(item)
        if 'image' in panel:
            preview = f'<a class="still" href="{target}" tabindex="-1" aria-hidden="true">{img(panel["image"],"")}</a>'
        else:
            preview = media(panel, thumbnail=True)
        return f"""<article class="project {ident}" id="entry-{ident}">
          <div class="project-meta"><span class="date">{h(item['year'])}</span><span>{h(item['role'])}</span></div>
          <div class="project-text"><h3><a href="{target}">{h(item['name'])}{arrow}</a></h3>
          <p>{h(item['summary'])}</p></div>
          <div class="preview">{preview}</div>
        </article>"""

    def experience(item):
        org=h(item['org'])
        if cn and '·' in org:
            school,lab=org.split('·',1)
            org=f'<span class="org-name">{school.strip()}</span> <span class="org-name"><span class="dot">· </span>{lab.strip()}</span>'
        points=[]
        for point in item['points']:
            label=h(point['label'])
            if point.get('project'):
                label=f'<a href="#/work/{point["project"]}">{label}</a>'
            points.append(f'<li><strong>{label}</strong> {h(point["text"])}</li>')
        return f"""<article class="post" id="entry-{item['id']}">
          <span class="date">{h(item['year'])}</span>
          <h3><a href="#/exp/{item['id']}"><span>{org}</span>{arrow}</a></h3>
          <div class="role">{h(item['role'])}</div>
          <ul class="contributions">{''.join(points)}</ul></article>"""

    def school(item):
        if item.get('courses'):
            note=f'<details><summary>{h(u["showCourses"])}</summary><p>{h(item["courses"])}</p></details>'
        else:
            note=f'<p>{h(item["note"])}</p>'
        return f'<div class="school"><span class="date">{h(item["year"])}</span><h4>{h(item["school"])}</h4><p>{h(item["deg"])}</p>{note}</div>'

    def distinction(item):
        label = h(item['text'])
        if item.get('project'):
            label = f'<a href="#/work/{item["project"]}">{label}{arrow}</a>'
        return f'<li><span class="date">{h(item["date"])}</span>{label}</li>'

    def title(item):
        return h(item.get('name') or item['org']).replace('（广州）','<span class="org-name">（广州）</span>')

    def strokes():
        # Rounded peak forces and travel for tip and pad, in that order.
        tests=json.loads((ROOT/'content/keystrokes.json').read_text())
        labels=f'<th scope="col">{u["tip"]}</th><th scope="col">{u["pad"]}</th>'
        rows=''
        for t in tests:
            values=''.join(f'<td>{x:.2f}</td>' for x in t['forceN']+t['travelMM'])
            rows+=f'<tr><th scope="row">{t["ms"]} ms</th>{values}</tr>'
        return f"""<table class="measurements">
          <caption>{u['comparison']}</caption>
          <thead><tr><th scope="col" rowspan="2">{u['motionNote']}</th>
            <th scope="colgroup" colspan="2">{u['force']} (N)</th>
            <th scope="colgroup" colspan="2">{u['travel']} (mm)</th></tr>
            <tr>{labels}{labels}</tr></thead>
          <tbody>{rows}</tbody>
        </table>"""

    def detail(group, kind, i):
        items=data[group]
        item=items[i]
        prev,nxt=items[i-1],items[(i+1)%len(items)]
        ident=item['id']
        head=h(u['work' if kind=='work' else 'path'])
        blocks=[]
        for number, section in enumerate(item['sections']):
            parts = []
            if section.get('heading'):
                parts.append(f'<h2>{h(section["heading"])}</h2>')
            if section.get('text'):
                parts.append(f'<p>{h(section["text"])}</p>')
            if section.get('figure'):
                parts.append(media(section['figure'], in_article=True))
            blocks.append(f'<div class="passage" id="note-{ident}-{number}">{"".join(parts)}</div>')
        body=''.join(blocks)
        annotations=' · '.join(h(tag) for tag in item.get('tags',[]))
        link=''
        if item.get('paper'):
            link=external('https://'+item['paper'],u['paper'])
        if item.get('link'):
            link+=external('https://'+item['link'],u['code'])
        if item.get('award'):
            link+=external(item['award']['url'],item['award']['label'])
        for target in item.get('related', []):
            related=next(p for p in data['projects'] if p['id']==target)
            link+=f'<a href="#/work/{target}">{u["videoLink"]} · {title(related)}{arrow}</a>'
        if ident in data['research']:
            head=h(u['research'])
        headline=title(item)
        if cn and ' · ' in headline:
            label, topic = headline.split(' · ',1)
            headline=f'{label}<span class="divider"> · </span><span class="topic">{topic}</span>'
        illustration=plate(ident) if ident in ('svsdf','active-vision','agentic-md','tactile','rokid-review','rokid-director','piano') else ''
        return f"""<main id="/{kind}/{ident}" class="detail wrap" tabindex="-1">
          <div class="folio-head"><a class="back" href="#entry-{ident}">← {head}</a>{illustration}</div>
          <article>
            <div class="byline"><span class="date">{h(item['year'])}</span>{h(item['role'])}</div>
            <h1>{headline}</h1>
            <div class="copy">{body}</div>
            {f'<div class="references">{annotations}{link}</div>' if annotations or link else ''}
          </article>
          <nav class="turn">
            <a href="#/{kind}/{prev['id']}"><span>← {h(u['prev'])}</span>{title(prev)}</a>
            <a href="#/{kind}/{nxt['id']}"><span>{h(u['next'])} →</span>{title(nxt)}</a>
          </nav>
        </main>"""

    def gallery_card(photo):
        title = h(photo['title'])
        if photo.get('target'):
            title = f'<a href="{h(photo["target"])}">{title}{arrow}</a>'
        credit = photo.get('credit')
        source = external(credit['url'],credit['label']) if credit else ''
        return f"""<figure>
          <a href="{h(photo['image'])}" target="_blank" rel="noopener">{img(photo['image'],photo['alt'])}</a>
          <figcaption><strong>{title}</strong>{h(photo['caption'])}{source}</figcaption>
        </figure>"""

    endLinks=external('https://github.com/thematteroftime','GitHub',github)
    fields={k:h(v) for k,v in u.items() if isinstance(v,str)}
    ink_width = 960 if cn else 1536
    fields.update(version=version,orbit=orbit,arrow=arrow,endLinks=endLinks,
        lettering=asset(f'assets/lettering-{code}.webp'),inkWidth=str(ink_width),inkHeight=str(ink_width//3),
        inkSmall=asset(f'assets/preview/lettering-{code}.webp'),smallWidth='360' if cn else '528',
        inkSizes='(max-width: 800px) min(50vw, 240px), clamp(226px, 24vw, 315px)' if cn else 'min(52vw, 510px)',
        styles=styles,controls=controls,garamond=asset('assets/fonts/garamond.woff2'),
        preload=f'<link rel="preload" href="{asset("assets/fonts/serif-sc.woff2")}" as="font" crossorigin>' if cn else '',
        links=f'<a href="mailto:2107991398@qq.com">{mail}{h(u["email"])}{arrow}</a>'+endLinks,
        researchHeading=heading(1,'researchDirections'),workHeading=heading(2,'selectedWork'),
        pathHeading=heading(3,'experience'),honorsHeading=heading(4,'honors'),
        galleryHeading=heading(5,'fieldnotes'),contactHeading=heading(6,'getInTouch'),
        subjects=''.join(research(p) for p in data['projects'] if p['id'] in data['research']),
        projects=''.join(entry(p) for p in data['projects'] if p['id'] not in data['research']),
        experience=''.join(map(experience,data['experience'])),
        schools=''.join(map(school,data['education'])),
        distinctions=''.join(map(distinction,data['honors'])),
        photos=''.join(map(gallery_card,data['gallery'])),
        details=''.join(detail(group,kind,i) for group,kind in [('projects','work'),('experience','exp')] for i in range(len(data[group]))))
    page = re.sub(r'@@(\w+)@@',lambda m:fields[m[1]],template)
    (ROOT/dest).write_text(re.sub(r' +$', '', page, flags=re.M))
    print(f'Built {dest}: {len(page.encode()):,} bytes')

for language,filename in [('en','index.html'),('zh','zh.html')]:
    build(language,filename)
