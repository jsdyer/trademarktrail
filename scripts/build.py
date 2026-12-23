#!/usr/bin/env python3
"""Build the catalogue, paired comparison and permanent numbered trademark histories."""
from datetime import date
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode
import shutil
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from highlights import STORIES
from address_privacy import privacy_page
from fees import class_count, fee_page
from refresh import ATTRIBUTION, TERMS, ROOT, load_roster, source_url
from search_metadata import add_search_metadata

BASE = 'https://coolcode.ca/trademarktrail/'
MILESTONES = {'Filed','Advertised','Registered','Renewed','Opposed','Abandoned','Withdrawn',
              'Expunged','Expunged - Failure to Renew','Proposed Opposition','Change of Title Registered'}


def link(url, label, cls=''):
    css = f' class="{cls}"' if cls else ''
    return f'<a{css} href="{escape(url,quote=True)}">{escape(label)}</a>'


def sub(text):
    return escape(str(text),quote=True)


def display_date(day):
    d=date.fromisoformat(day)
    return f'{d.day} {d:%b %Y}'


def write(path, content):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(content,encoding='utf-8')


def page(route, title, desc, body, tool):
    prefix='../'*route.count('/') if route else './'
    canonical=BASE+route
    tags=(f'<link rel="canonical" href="{canonical}"><meta property="og:url" content="{canonical}">'
          f'<meta property="og:title" content="{sub(title)}"><meta property="og:description" content="{sub(desc)}">'
          f'<meta property="og:type" content="website">') if route else ''
    content=f'''<!doctype html>
<html lang="en-CA"><head><meta charset="utf-8"><meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{sub(title)} · CoolCode</title><meta name="description" content="{sub(desc)}">{tags}
<link rel="icon" type="image/svg+xml" href="{prefix}folio.svg"><meta name="theme-color" content="#412364">
<link rel="stylesheet" href="{prefix}style.css"><script type="module" src="{prefix}app.mjs"></script>
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></head>
<body data-tool-id="trademarktrail"><a class="skip" href="#main">Skip to content</a>
<header><div class="wrap mast"><a class="brand" href="{prefix}">Trademark Trail</a><nav aria-label="Site">
<a href="{prefix}highlights/">Highlights</a>
<a href="{prefix}records/">Selected records</a><a href="{prefix}fees/">Trademark fees</a><a href="https://coolcode.ca/">CoolCode.ca</a></nav></div></header>
<main id="main" class="wrap">{body}</main><footer><div class="wrap">
<p>{link(TERMS,ATTRIBUTION)}</p><p>{link('https://ised-isde.canada.ca/cipo/trademark-search/srch?lang=eng','Search the full Canadian Trademarks Database')} · {link('https://github.com/jsdyer/trademarktrail','Source and collection notes')} · {link('https://coolcode.ca/report/?tool=trademarktrail','Report a correction')}</p></div></footer></body></html>'''
    return content if route else add_search_metadata(content,tool, category='ReferenceApplication')


def first_action(record, label):
    return next((a['date'] for a in record['actions'] if a['label']==label),None)


def fmt(day):
    return display_date(day) if day else 'Unlisted'


def number_label(record):
    return record['name']+' · '+record['number']


def row_link(r,prefix):
    return link(prefix+r['number']+'/',r['name'])


NATIONAL = 'https://ised-isde.canada.ca/cipo/trademark-search/srch?lang=eng'


def find_form(records, root):
    def options(key):
        return ''.join(f'<option value="{sub(i)}">{sub(i)}</option>' for i in sorted({r[key] for r in records}))
    classes = sorted({int(n) for r in records for n in r["classes"]})
    class_options = "".join(f'<option value="{n}">Class {n}</option>' for n in classes)
    examples = ('Donair', 'TIMBITS', 'CANADARM', 'BLUENOSE', 'Robertson', 'Nanaimo', 'Hockey Night', 'Zellers')
    buttons = ''.join(f'<button type="button" data-example="{sub(q)}">{sub(q)}</button>' for q in examples
                      if any(q.casefold() in r['name'].casefold() for r in records))
    return (f'<p>{link(root+"address-privacy/", "Is your home address on a trademark document?")}</p>'
            f'<form class="finder" data-filter hidden><div class="examples"><strong>Try a name</strong>{buttons}</div>'
            '<p id="query-note" class="small">Your search appears in the page URL. Keep home addresses and other private details out of this box.</p>'
            '<div class="filters"><label>Find a mark or number<input name="q" type="search" aria-describedby="query-note" autocomplete="off" maxlength="500" placeholder="Try a brand, product or number"></label>'
            f'<label>Topic<select name="topic"><option value="">All topics</option>{options("topic")}</select></label>'
            f'<label>CIPO status<select name="status"><option value="">All statuses</option>{options("status")}</select></label>'
            f'<label>Nice class<select name="nice"><option value="">Any class</option>{class_options}<option value="missing">Unlisted</option></select></label>'
            '<label>Order by<select name="sort"><option value="">Mark name</option><option value="new">Newest filing</option><option value="old">Oldest filing</option></select></label>'
            '<button type="reset">Clear</button></div><p data-matches role="status"></p></form>'
            '<div class="national"><div><strong>Looking beyond this collection?</strong>'
            '<p class="small">Open the Canadian Intellectual Property Office (CIPO) to search its national database. '
            'The link sends your search text to CIPO when you open it. Filters apply only here. Nice classes group goods and services. Some records have no listed class.</p>'
            f'<a data-blank hidden href="{NATIONAL}">Open a blank CIPO search</a></div>'
            f'<div class="national-links"><a class="primary" data-national href="{NATIONAL}">Search all of Canada at CIPO</a>'
            '<a data-number hidden></a></div></div>')


def catalogue(records,prefix):
    cards=[]
    by_id={r['number']:r for r in records}
    for r in sorted(records,key=lambda r:(r['name'].casefold(),r['number'])):
        search=' '.join(map(str,[r['name'],r['number'],r.get('registration_number',''),r['topic'],r['scope']]))
        # Also match applications typed without leading zeroes.
        search += ' ' + str(int(r['number']))
        attrs=' '.join(f'data-{k}="{sub(v)}"' for k,v in [('filed',r.get('filed') or ''),('classes',' '.join(map(str,r['classes'])) or 'missing'),('search',search),('status',r['status']),('topic',r['topic'])])
        other = by_id.get(r.get('compare_with'))
        paired = ''
        if other:
            dest = ('../' if prefix == './' else '') + '?' + urlencode(dict(a=r['number'], b=other['number'])) + '#compare'
            paired = f'<p data-related-pair hidden>{link(dest, "Compare with " + number_label(other))}</p>'
        cards.append(f'<li class="card" data-mark {attrs}><span class="mono">No. {r["number"]} · {sub(r["topic"])}</span>'
                     f'<h3>{row_link(r,prefix)}</h3><p>{sub(r["scope"])}</p>'
                     + ('<p class="small">Nice classes · '+', '.join(map(str,r['classes']))+'</p>' if r['classes'] else '')
                     + (f'<p class="small">Registration {sub(r["registration_number"])}</p>' if r.get('registration_number') else '')
                     + f'<p class="cardend">{sub(r["status"])} · filed {fmt(r.get("filed"))}</p>{paired}</li>')
    return find_form(records, '../' if prefix == './' else './')+ '<ul class="cards">'+''.join(cards)+'</ul>'


def summary(r):
    filed=r.get('filed')
    registered=r.get('registered')
    if filed and registered:
        span=(date.fromisoformat(registered)-date.fromisoformat(filed)).days
        if span==0:
            return 'CIPO lists filing and registration on the same day, '+display_date(filed)+'.'
        return f'{span:,} days from filing to registration ({display_date(filed)} to {display_date(registered)}).'
    if filed:
        return f'CIPO lists the filing on {display_date(filed)}. Its action history records {len(r["actions"])} dated entries.'
    return f'CIPO publishes {len(r["actions"])} dated actions for this application.'


def comparison(records):
    by_id={r['number']:r for r in records}
    a=records[0]
    b=by_id.get(a.get('compare_with')) or next((r for r in records if r is not a),a)
    def ctrl(name,label,selected):
        options=''.join(f'<option value="{r["number"]}"'+(' selected' if r['number']==selected else '')+f'>{sub(number_label(r))}</option>' for r in records)
        return f'<label>{label}<select name="{name}">{options}</select></label>'
    pairs=[]
    seen=set()
    for r in records:
        second=by_id.get(r.get('compare_with'))
        if not second:
            continue
        key=frozenset([r['number'],second['number']])
        if key in seen:
            continue
        seen.add(key)
        href='?'+urlencode(dict(a=r['number'],b=second['number']))+'#compare'
        label=r['name'] if r['name']==second['name'] else r['name']+' / '+second['name']
        pairs.append(link(href,label))
    return ('<section id="compare"><h2>Compare two applications</h2><p>Choose a pair, then open either name for the full timeline. The dates and status belong to each individual filing.</p>'
            '<div class="examples pairs" data-pairs hidden>' + ''.join(pairs) + '</div>' +
            '<form data-compare hidden>'+ctrl('a','First mark',a['number'])+ctrl('b','Second mark',b['number'])+'</form>'
            '<div class="scroll" tabindex="0" aria-label="Trademark comparison"><table><caption>Dates and status from the register</caption>'
            '<thead><tr><th>Record</th><th data-field="name">'+link('records/'+a['number']+'/',number_label(a))+'</th>'
            '<th data-field="name">'+link('records/'+b['number']+'/',number_label(b))+'</th></tr></thead><tbody>'
            +''.join(f'<tr><th scope="row">{label}</th>'+''.join(f'<td data-field="{field}">{sub(r.get(field) or "Unlisted")}</td>' for r in (a,b))+'</tr>'
                     for field,label in [('scope','Goods or services (summary)'),('status','CIPO status'),('filed','Filed'),('advertised','First advertised'),('registered','Registered'),('registration_number','Registration number')])
            +'</tbody></table></div></section>')


def directory_intro(records, checked):
    from collections import Counter
    counts = Counter(r['status'] for r in records)
    bars = ''.join(
        f'<li><button type="button" data-status-choice="{sub(status)}" disabled>'
        f'<span>{sub(status)}</span><strong>{count}</strong>'
        f'<span class="status-track" aria-hidden="true"><span style="width:{100*count/len(records):.3f}%"></span></span>'
        '</button></li>' for status, count in counts.most_common()
    )
    return ('<h1>Search Canadian trademark histories</h1>'
            '<p class="lead">Find a filing by name or number. Open its timeline to see what CIPO recorded at each step.</p>'
            f'<p>{len(records):,} selected applications · checked {display_date(checked)} · '
            +link(NATIONAL,'Search the full Canadian Trademarks Database')+'</p>'
            '<section class="status-summary"><h2>Status in this collection</h2>'
            '<p>Each application counts once. A name can have several filings with different outcomes.</p>'
            f'<ul>{bars}</ul><p data-status-help hidden>Choose a status to start a new search below.</p></section>')


def highlights(records, checked):
    by_id = {r['number']:r for r in records}
    if len({s[0] for s in STORIES}) != len(STORIES):
        raise ValueError('Highlight anchors must be unique')
    title = 'Canadian trademark highlights'
    desc = 'Explore BLUENOSE rum, downloadable TIMBITS and Hockey Night in Canada board games through numbered Canadian trademark applications.'
    body = ['<h1>'+title+'</h1><p class="lead">'+desc+'</p>',
            '<p>Each entry describes what an application lists. A filing alone cannot tell you whether a product reached stores. Similar names can belong to different applicants. Check the official record for changes since '+display_date(checked)+'.</p>',
            '<nav class="story-nav" aria-label="Jump to a trademark">'+
            ''.join(link('#'+slug,label) for slug,label,*_ in STORIES)+'</nav>']
    for slug,label,heading,copy,numbers in STORIES:
        if len(set(numbers)) != len(numbers) or len(numbers)<2 or not set(numbers)<=by_id.keys():
            raise ValueError('Check the application numbers for '+slug)
        a,b = numbers[:2]
        body.append(f'<section class="story" id="{slug}"><h2>{sub(heading)}</h2><p>{sub(copy)}</p><ol>')
        for n in numbers:
            r = by_id[n]
            when = fmt(r.get('filed'))
            body.append('<li><span class="mono">Filed '+when+'</span><div><strong>'+
                        row_link(r,'../records/')+'</strong><br>'+sub(r['scope'])+
                        '</div><div>'+sub(r['status'])+'<br>'+link(r['source'],'CIPO '+n+' ↗')+'</div></li>')
        body.append('</ol>'+link('../?a='+a+'&b='+b+'#compare','Compare '+a+' and '+b,'secondary')+
                    ' '+link('#main','Back to highlights')+'</section>')
    return title,desc,''.join(body)


def overview(edition,records):
    feat=records[0]
    return ('<div class="hero"><div><h1>Follow a Canadian trademark</h1>'
            f'<p class="lead">Explore {len(records):,} handpicked applications here, or take any search to the full Canadian Trademarks Database.</p>'
            '<p class="actions">'+link('#records','Find a trademark','primary')+' '+link('#compare','Compare marks','secondary')+' '+link(NATIONAL,'Full CIPO database','secondary national-shortcut')+'</p></div>'
            '<aside><p class="mono">Application '+feat['number']+'</p><h2>'+sub(feat['name'])+'</h2><p>'+sub(feat.get('intro') or feat['scope'])+'</p>'
            +link('records/'+feat['number']+'/','Read the timeline →')+'</aside></div>'
            '<nav class="story-nav picks" aria-label="Featured trademark stories"><strong>Explore a filing</strong>'
            +link('highlights/#bluenose','BLUENOSE rum')+link('highlights/#hockey','Hockey Night board games')
            +link('highlights/#timbits','Downloadable TIMBITS')+link('highlights/','All highlights →')+'</nav>'
            '<section id="records"><h2>Search the CoolCode collection</h2><p>Try a name, registration number or product. Type an application number to open its official record directly. '
            'CIPO records checked '+display_date(edition['checked_at'])+'.</p>'
            +catalogue(records,'records/')+'</section>'+comparison(records))


def history(r,records,checked):
    name,number=r['name'],r['number']
    title=f'{name} Canadian trademark history · {number}'
    desc=f'Canadian application {number} for {name}. {summary(r)} CIPO status observed {checked}: {r["status"]}.'
    lead=(f'<p>{link("../","‹ All trademark records")}</p><h1>{sub(name)}</h1>'
          f'<p class="lead">{sub(r["scope"])}</p><p class="mono">Application {number} · {sub(r["topic"])}</p>'
          f'<div class="panel"><p class="state">{sub(r["status"])}</p><p>Status observed {display_date(checked)}. {sub(summary(r))}</p>'
          f'<p>{link(r["source"],"Open the official CIPO record →")}</p>'
          '<a href="../../address-privacy/">What can CIPO redact from a trademark document?</a></div>')
    for field,bio in r.get('date_conflicts',{}).items():
        lead+=(f'<p class="panel">CIPO gives two dates for “{sub(field)}”. Its biographical section shows {display_date(bio)}. '
               f'This timeline and the comparison use the action history date, {display_date(r[field])}. Check the original record.</p>')
    if r.get('registration_number'):
        lead+=f'<p>Registration {sub(r["registration_number"])}.</p>'
    if r['classes']:
        lead+=' <p>Nice classes published in the register: '+', '.join(map(str,r['classes']))+'.</p>'
    if class_count(r):
        lead+=f'<p><a href="../../fees/?record={number}">What would this class count cost to file or renew?</a></p>'
    body=lead+'<section><h2>Key dates</h2><ol class="timeline">'
    important=[a for a in r['actions'] if a['label'] in MILESTONES]
    for a in important or r['actions']:
        body+=f'<li><time datetime="{a["date"]}">{display_date(a["date"])}</time><strong>{sub(a["label"])}</strong></li>'
    body+='</ol>'
    if j:=r.get('journal'):
        body+='<p>Published '+display_date(j['published'])+' in the '+link(j['url'],j['label'])+' (PDF).</p>'
    body+=f'<details><summary>All {len(r["actions"])} dated register actions</summary><ol class="timeline">'
    for a in r['actions']:
        body+=f'<li><time datetime="{a["date"]}">{display_date(a["date"])}</time>{sub(a["label"])}</li>'
    body+='</ol></details></section><section><h2>Explore related records</h2>'
    by_id={x['number']:x for x in records}
    if other:=by_id.get(r.get('compare_with')):
        body+='<p>'+link('../'+other['number']+'/',number_label(other))+' · '+link('../../?a='+number+'&b='+other['number']+'#compare','Compare these two applications')+'</p>'
    else:
        body+='<p>'+link('../../?a='+number+'#compare','Compare this application with another mark')+'</p>'
    for slug,_,heading,_,numbers in STORIES:
        if number in numbers:
            body+='<p>'+link('../../highlights/#'+slug,heading)+'</p>'
    if r['topic']=='Food and drink':
        body+='<p>'+link('https://coolcode.ca/maplelabel/','Check Canadian origin claims for named products in Maple Label')+'. Product origin is a separate question from trademark registration.</p>'
    if r['topic']=='Space and robotics':
        body+='<p>'+link('https://coolcode.ca/patentattic/','Explore Canadian invention publications in Patent Attic')+'.</p>'
    return title,desc,body+'</section>'


def build(root=ROOT):
    tool=json.loads((root/'tool.json').read_text())
    edition=json.loads((root/'data/register.json').read_text())
    roster=load_roster(root/'data/roster.json')
    records_map={r['number']:r for r in edition['records']}
    if set(records_map)!={r['number'] for r in roster} or len(records_map)!=len(edition['records']):
        raise ValueError("Saved source edition must cover the complete current roster")
    checked=date.fromisoformat(edition['checked_at']).isoformat()
    records=[]
    for meta in roster:
        r=records_map[meta['number']] | meta
        if r.get('source')!=source_url(r['number']) or not r['actions']:
            raise ValueError("Expected a source-linked action history")
        r['advertised']=first_action(r,'Advertised')
        records.append(r)
    with TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)/'site'
        shutil.copytree(root/'web',stage)
        write(stage/'index.html',page('','Explore selected Canadian trademarks and search the CIPO register',tool['description'],overview(edition,records),tool))
        rates=json.loads((root/'data/fees.json').read_text())
        write(stage/'fees/index.html', page('fees/', *fee_page(rates, records, edition.get('fee_check',{})), tool))
        write(stage/'highlights/index.html',page('highlights/',*highlights(records,checked),tool))
        write(stage/'address-privacy/index.html',page('address-privacy/',*privacy_page(),tool))
        routes=['records/', 'fees/', 'highlights/', 'address-privacy/']
        directory=directory_intro(records,checked)+catalogue(records,'./')
        write(stage/'records/index.html',page('records/','Canadian trademark search and application histories',
              f'Search {len(records):,} selected Canadian trademark filings by name, number or status. See dated CIPO actions, compare applications and open the national register.',directory,tool))
        for rec in records:
            route='records/'+rec['number']+'/'
            write(stage/route/'index.html',page(route,*history(rec,records,checked),tool))
            routes.append(route)
        compact=[{k:r.get(k) for k in ('number','name','scope','status','filed','advertised','registered','registration_number')} for r in records]
        write(stage/'data/compare.json',json.dumps({'checked_at':checked,'attribution':ATTRIBUTION,'licence':TERMS,'records':compact},ensure_ascii=False)+'\n')
        write(stage/'data/status.json',json.dumps({'checked_at':checked,'record_count':len(records),'actions':sum(len(r['actions']) for r in records)},indent=2)+'\n')
        sitemap=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
        for route in sorted(routes):
            ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text=BASE+route
        (stage/'sitemap.xml').write_bytes(ET.tostring(sitemap,encoding='utf-8',xml_declaration=True))
        write(stage/'.nojekyll','')
        if (root/'dist').exists():
            shutil.rmtree(root/'dist')
        stage.rename(root/'dist')
    print(f'Built {len(records)} record timelines and {len(routes)} sitemap entries.')


if __name__=='__main__':
    build()
