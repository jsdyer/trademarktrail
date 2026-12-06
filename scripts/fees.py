"""Dated CIPO rates and a separate comparison against the reviewed source text."""
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
from http.client import HTTPException
import json
from urllib.request import Request, urlopen


def inspect(data):
    from lxml import html
    day = datetime.now(timezone.utc).date().isoformat()
    try:
        req = Request(data['source'], headers={'User-Agent':'CoolCode Trademark Trail (+https://coolcode.ca/trademarktrail/)'})
        with urlopen(req, timeout=30) as response:
            raw = response.read(2_000_000)
        content = html.fromstring(raw).xpath('string(//main)')
        digest = sha256(' '.join(content.split()).encode()).hexdigest()
        state = 'matched' if digest == data['sha256'] else 'review'
    except (OSError, HTTPException, ValueError, html.etree.ParserError):
        state = 'unavailable'
    if state != 'matched':
        print('::warning::Check the CIPO fee schedule against data/fees.json')
    return dict(day=day, state=state, reviewed_hash=data['sha256'])


def money(cents):
    return f'${cents/100:,.2f}'


def class_count(record):
    classes = set(map(int, record['classes']))
    return len(classes) if classes and min(classes) >= 1 and max(classes) <= 45 else 0


def fee_page(data, records, check):
    years = data['years']
    state = check.get('state') if check.get('reviewed_hash') == data['sha256'] else None
    note = {'matched':'CIPO’s published schedule matched the rates reviewed here', 'review':'Source changed. Verify rates before using them',
            'unavailable':'Could not verify the latest source'}.get(state, 'No automated comparison for this edition')
    stamp = f' ({escape(check["day"])})' if state else ''
    presets = {r['number']:dict(name=r['name'], count=class_count(r)) for r in records if class_count(r)}
    buttons = ''.join(f'<button type="button" data-example="{n}">{escape(p["name"])} · {p["count"]}</button>'
                      for n,p in presets.items() if p['name'] in data['examples'])
    config = json.dumps(dict(years=years,presets=presets)).replace('<',r'\u003c')
    cards = ''
    for year,rates in years.items():
        lines = ''.join(f'<li>{name.title()} · {money(row["online"])} online or {money(row["other"])} by other means for the first class, plus {money(row["extra"])} per additional class.</li>'
                        for name,row in rates.items() if name in ('application','renewal'))
        cards += f'<div><h3>{year}</h3><ul>{lines}<li>Statement of opposition · {money(rates["opposition"])} to file.</li></ul></div>'
    title = 'How much does a Canadian trademark cost? CIPO fees for 2026 and 2027'
    desc = 'Calculate Canadian trademark application and renewal fees by Nice class and payment year. Try the class counts listed for Canadian brands and compare online filing with other methods.'
    body = f'''<article class="fee-guide">
<p class="mono">Trademark Trail · Government fees in Canadian dollars</p>
<h1>How much does a Canadian trademark cost?</h1>
<p class="lead">One class costs <strong>$491.06</strong> to apply online through CIPO in 2026, or <strong>$499.41</strong> in 2027. A single brand can cover several classes of goods and services. Count each distinct class once per mark.</p>
<p>{note}{stamp}. <a href="#schedule">See rates and source</a>.</p>
<div id="fee-tool" hidden>
<div class="fee-input">
<h2>Price one mark</h2>
<label>Service<select id="service"><option value="application">New application</option><option value="renewal">Renewal</option></select></label>
<label>Submission and payment<select id="channel"><option value="online">Through CIPO online</option><option value="other">Other means</option></select></label>
<label>Number of Nice classes (1–45)<input id="count" type="number" min="1" max="45" step="1" value="1" required></label>
<p>Try the number of classes on a real filing</p><div class="actions">{buttons}</div>
<p id="example"></p>
</div>
<div class="fee-slip" role="status" aria-atomic="true" id="totals"></div>
</div>
<noscript>Use the rates below to calculate a total, or enable JavaScript to try examples.</noscript>
<p>Each example borrows only the listed class count. A company can own several marks, and the classes on a record can change. The totals show what one filing with that many classes would cost under each schedule. The owner’s actual payment is unknown. The calculations run in your browser.</p>
<h2>Can one application use two years of fees?</h2>
<p>Yes. For these adjusted fees the date the Registrar receives payment matters. Suppose CIPO receives the first online class fee in December 2026 and payment for a second class in January 2027. That adds up to $491.06 + $151.57 = <strong>$642.63</strong>. The calculator assumes all payments arrive in the same year for each comparison.</p>
<h2>What if another company objects?</h2>
<p>Filing a statement of opposition alone costs the opposing party <strong>$1,115.08 in 2026</strong>, more than twice a one-class online application. This separate proceeding is outside the estimate, as are professional fees, extensions and other charges. An application can still be refused or abandoned.</p>
<h2 id="schedule">CIPO fee schedule</h2><div class="fee-years">{cards}</div>
<p>Reviewed {escape(data["reviewed"])} against the <a href="{escape(data["source"])}">Canadian Intellectual Property Office fee schedule</a>. Check its payment rules and special cases, including older filings, before acting.</p>
<p><a href="../records/">Browse the trademark timelines</a> · <a href="../">Compare two filings</a></p>
</article><script type="application/json" id="fee-data">{config}</script><script type="module" src="../fees.mjs"></script>'''
    return title, desc, body
