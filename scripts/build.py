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
for key in ('projects','experience'):
    assert [p['id'] for p in languages['en'][key]] == [p['id'] for p in languages['zh'][key]], key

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

def img(path, alt, *, full=False):
    assert (ROOT/path).is_file(), path
    if not full:
        path = preview(path)
    # Reserve space for the WebP plates so late loads do not displace a bookmark.
    with (ROOT/path).open('rb') as stream:
        header=stream.read(30)
    dims=''
    if header[12:16]==b'VP8 ':
        w,height=struct.unpack('<HH',header[26:30])
        dims=f'width="{w & 16383}" height="{height & 16383}"'
    return f'<img src="{h(path)}" alt="{h(alt)}" loading="lazy" {dims} decoding="async">'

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

    def research(item):
        ident=item['id']
        return f"""<article class="feature" id="entry-{ident}">
          <div class="folio-head"><span>{h(item['role'])}</span>{plate(ident)}</div>
          <h3><a href="#/work/{ident}">{h(item['name'])}{arrow}</a></h3>
          <p>{h(item['summary'])}</p>
          {media(item.get('featureMedia',item))}
          <a class="read" href="#/work/{ident}">{h(u['detailsLabel'])}{arrow}</a>
        </article>"""

    def storyboard(item):
        buttons=''
        frames=''
        for i,step in enumerate(item['steps']):
            buttons+=f'<button type="button" aria-pressed="{str(i==0).lower()}"><i>0{i+1}</i> {h(step["label"])}</button>'
            picture=img(step['image'],step['alt'])
            if step.get('focus'):
                left,right=u['focusLabels']
                picture=f'<div class="pair"><div>{picture}<span>{h(left)}</span></div><div>{img(step["focus"],step["alt"]+" · "+right)}<span>{h(right)}</span></div></div>'
            frames+=f'<div class="frame">{picture}<div class="decision">{h(step["note"])}</div></div>'
        return f"""<figure class="story">
          <div class="stops" role="group" aria-label="{h(u['stepsLabel'])}">{buttons}</div>
          <div class="frames" aria-live="polite">{frames}</div>
          <figcaption>{h(item["caption"])}</figcaption></figure>"""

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

    def media(item, *, in_article=False):
        if item.get('plot')=='insertion':
            return insertion_plot(item, in_article)
        if 'steps' in item:
            return storyboard(item)
        caption = h(item['caption'])
        if 'photos' in item:
            pictures=''.join(f'<a href="{h(x["image"])}" target="_blank" rel="noopener">{img(x["image"],x["alt"])}</a>' for x in item['photos'])
            return f'<figure><div class="setup">{pictures}</div><figcaption>{caption}</figcaption></figure>'
        if item.get('plot')=='poses':
            return pose_plot(caption)
        extra = ''
        if 'video' in item:
            path = h(asset(item['video']))
            poster = h(item['poster'] if in_article else preview(item['poster']))
            assert all((ROOT/item[k]).is_file() for k in ('poster','video'))
            compact = 'assets/video/compact/' + Path(item['video']).name
            src = f' src="{path}"'
            sources = ''
            if (ROOT/compact).is_file():
                src = ''
                sources = f'<source media="(max-width: 900px)" src="{asset(compact)}" type="video/mp4"><source src="{path}" type="video/mp4">'
            element = f'''<div class="player"><video controls playsinline preload="none" data-poster="{poster}" aria-label="{caption}"{src}>{sources}</video>
            <button type="button" class="play" aria-label="{h(u['play'])} {caption}"><svg aria-hidden="true" viewBox="0 0 20 20"><path fill="currentColor" d="M5 2L18 10 5 18Z"/></svg></button></div>'''
            extra = external(asset(item['video']), u['openVideo'])
            if item.get('jumps') and (in_article or item['id'] in data['research']):
                buttons=''.join(f'<button type="button" data-time="{at}" aria-pressed="{str(at==0).lower()}"><i>0:{at:04.1f}</i> {h(label)}</button>' for at,label in item['jumps'])
                element=f'<div class="stops jumps" role="group" aria-label="{h(u["stageLabel"])}">{buttons}</div>'+element
            if item.get('chapters'):
                buttons=''.join(f'<button type="button" data-time="{s}" data-result="{h(peak)}" aria-pressed="{str(s==0).lower()}"><i>0:{s:02d}</i> {h(label)}</button>' for s,label,peak in item['chapters'])
                element=f'''<div class="stops" role="group" aria-label="{u["stageLabel"]}">{buttons}</div>{element}
                  <div class="sample travel"><span>{h(item['depthLabel'])}</span><output>{h(item['chapters'][0][2])}</output></div>
                  <div class="decision">{h(item['observation'])}</div>'''
        else:
            element = f'<a href="{h(item["image"])}" target="_blank" rel="noopener">{img(item["image"],item["caption"],full=in_article)}</a>'
        return f'<figure>{element}<figcaption>{caption} {extra}</figcaption></figure>'

    def entry(item):
        ident = item['id']
        target = f'#/work/{ident}'
        if item.get('video') or item.get('plot'):
            preview = media(item)
        elif 'image' in item:
            preview = f'<a class="still" href="{target}" tabindex="-1" aria-hidden="true">{img(item["image"],"")}</a>'
        else:
            preview = f'<div class="score" aria-hidden="true">{h(item["score"][0])}<span> / {h(item["score"][1])}</span></div>'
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
        paragraphs=[f'<p>{h(p)}</p>' for p in item['body'].split('\n\n')]
        if ident=='piano':
            paragraphs.insert(2, f'<h2>{h(item["secondTitle"])}</h2>')
            paragraphs.insert(4, media(item['extraStudy'])+strokes()+f'<h2>{h(item["thirdTitle"])}</h2>')
        if 'video' in item or 'image' in item or 'steps' in item or 'plot' in item:
            paragraphs.insert(1,media(item, in_article=True))
        for section in item.get('sections',[]):
            if section.get('heading'):
                paragraphs.append(f'<h2>{h(section["heading"])}</h2>')
            paragraphs.append(f'<p>{h(section["text"])}</p>')
            if section.get('figure'):
                paragraphs.append(media(section['figure']))
        body=''.join(paragraphs)
        annotations=' · '.join(h(tag) for tag in item.get('tags',[]))
        link=''
        if item.get('paper'):
            link=external('https://'+item['paper'],u['paper'])
        if item.get('link'):
            link+=external('https://'+item['link'],u['code'])
        if item.get('related'):
            related=next(p for p in data['projects'] if p['id']==item['related'])
            link=f'<a href="#/work/{related["id"]}">{u["videoLink"]} · {title(related)}{arrow}</a>'
        figures=''
        if item.get('moreVideos'):
            figures+=f'<h2>{h(u["moreVideos"])}</h2><div class="clips">'+''.join(media(v) for v in item['moreVideos'])+'</div>'
        if ident in data['research']:
            head=h(u['research'])
        illustration=plate(ident) if ident in ('svsdf','active-vision','agentic-md','tactile','rokid-review','piano') else ''
        return f"""<main id="/{kind}/{ident}" class="detail wrap" tabindex="-1">
          <div class="folio-head"><a class="back" href="#entry-{ident}">← {head}</a>{illustration}</div>
          <article>
            <div class="byline"><span class="date">{h(item['year'])}</span>{h(item['role'])}</div>
            <h1>{title(item)}</h1>
            <div class="copy">{body}</div>
            {figures}
            {f'<div class="references">{annotations}{link}</div>' if annotations or link else ''}
          </article>
          <nav class="turn">
            <a href="#/{kind}/{prev['id']}"><span>← {h(u['prev'])}</span>{title(prev)}</a>
            <a href="#/{kind}/{nxt['id']}"><span>{h(u['next'])} →</span>{title(nxt)}</a>
          </nav>
        </main>"""

    endLinks=external('https://github.com/thematteroftime','GitHub',github)
    fields={k:h(v) for k,v in u.items() if isinstance(v,str)}
    fields.update(version=version,orbit=orbit,arrow=arrow,endLinks=endLinks,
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
        distinctions=''.join(f'<li><span class="date">{h(d["date"])}</span>{h(d["text"])}</li>' for d in data['honors']),
        photos=''.join(f'<figure><a href="{h(p["image"])}" target="_blank" rel="noopener">{img(p["image"],p["alt"])}</a><figcaption>{h(p["caption"])}</figcaption></figure>' for p in data['gallery']),
        details=''.join(detail(group,kind,i) for group,kind in [('projects','work'),('experience','exp')] for i in range(len(data[group]))))
    page = re.sub(r'@@(\w+)@@',lambda m:fields[m[1]],template)
    (ROOT/dest).write_text(re.sub(r' +$', '', page, flags=re.M))
    print(f'Built {dest}: {len(page.encode()):,} bytes')

for language,filename in [('en','index.html'),('zh','zh.html')]:
    build(language,filename)
