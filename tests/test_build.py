from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import sys
import unittest
from xml.etree import ElementTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build import ROOT, build
from refresh import ATTRIBUTION, parse_record, refresh

SAMPLE = b"""<h1 id="wb-cont">FRESH MARK &mdash; 9990001</h1><div id="details-bio-info">
<div><div><h3>Application number</h3></div><div>9990001</div></div>
<div><div><h3>CIPO Status</h3></div><div>OPPOSED</div></div>
<div><div><h3>Agent</h3></div><div>Private Street</div></div></div>
<div id="details-act-hist"><table><tbody><tr><td>Filed</td><td>2022-01-01</td><td>2030-01-01</td><td>Private Street</td></tr></tbody></table></div>"""

class TestRecords(unittest.TestCase):
    def test_parse_exact_identity_and_action_column(self):
        r=parse_record(SAMPLE,'9990001')
        self.assertEqual(r['actions'],[dict(date='2022-01-01',label='Filed')])
        self.assertEqual(r['filed'], '2022-01-01')
        self.assertNotIn('Private Street',json.dumps(r))
        with self.assertRaises(ValueError):
            parse_record(SAMPLE,'9990002')

    def test_conflicting_date_retains_both_observations(self):
        raw=SAMPLE.replace(b'<h3>Agent</h3></div><div>Private Street',b'<h3>Filed</h3></div><div>1907-01-09')
        r=parse_record(raw,'9990001')
        self.assertEqual(r['filed'],'2022-01-01')
        self.assertEqual(r['date_conflicts'],{'filed':'1907-01-09'})

    def test_validation_retains_previous_complete_edition(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/'register.json'
            p.write_text('unchanged')
            with self.assertRaises(ValueError):
                refresh([dict(number='9990001'),dict(number='9990002')],p,lambda _: SAMPLE)
            self.assertEqual(p.read_text(),'unchanged')

    def test_new_number_builds_its_own_canonical_page_and_sitemap_entry(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            for name in ('data','web'):
                shutil.copytree(ROOT/name,root/name)
            shutil.copy(ROOT/'tool.json',root)
            roster=root/'data/roster.json'
            rows=json.loads(roster.read_text())+[dict(number='9990001',topic='Test',scope='New test mark.')]
            roster.write_text(json.dumps(rows))
            reg=root/'data/register.json'
            edition=json.loads(reg.read_text());edition['records'].append(parse_record(SAMPLE,'9990001'));reg.write_text(json.dumps(edition))
            build(root)
            xml=ElementTree.parse(root/'dist/sitemap.xml')
            urls=[e.text for e in xml.findall('.//{*}loc')]
            self.assertEqual(len(urls),len(rows)+4)
            privacy='https://coolcode.ca/trademarktrail/address-privacy/'
            self.assertIn(privacy,urls)
            guide=(root/'dist/address-privacy/index.html').read_text()
            self.assertIn('rel="canonical" href="'+privacy+'"',guide)
            self.assertIn('Request to redact or remove documents',guide)
            self.assertIn('Demande de caviardage ou de retrait de documents',guide)
            self.assertIn('automatically publish your request',guide)
            self.assertIn('trademarks/practice-notices/requests-redact-postal-addresses',guide)
            self.assertIn('trademarks/trademark-online-services-release-notes',guide)
            for path in ('index.html','records/index.html'):
                search=(root/'dist'/path).read_text()
                self.assertIn('name="referrer" content="no-referrer"',search)
                self.assertIn('aria-describedby="query-note"',search)
                self.assertIn('Your search appears in the page URL',search)
            self.assertIn("https://coolcode.ca/trademarktrail/fees/",urls)
            self.assertIn("https://coolcode.ca/trademarktrail/highlights/",urls)
            stories=(root/'dist/highlights/index.html').read_text()
            self.assertIn('id="bluenose"',stories)
            self.assertIn('../records/0234232/',stories)
            self.assertIn('trademark-search/234232?lang=eng',stories)
            self.assertIn('?a=0170580&amp;b=0234232#compare',stories)
            url='https://coolcode.ca/trademarktrail/records/9990001/'
            self.assertIn(url,urls)
            text=(root/'dist/records/9990001/index.html').read_text()
            self.assertIn('rel="canonical" href="'+url+'"',text)
            self.assertIn(ATTRIBUTION,text)
            self.assertIn('New test mark.',text)
            self.assertIn('href="../../address-privacy/"',text)

            # Withdrawing an application must clear old files as well as search results.
            roster.write_text(json.dumps(rows[:-1]))
            edition['records'].pop()
            reg.write_text(json.dumps(edition))
            build(root)
            self.assertFalse((root/'dist/records/9990001').exists())
            for path in ('index.html','records/index.html','sitemap.xml','data/compare.json'):
                self.assertNotIn('9990001',(root/'dist'/path).read_text())
