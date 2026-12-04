import test from 'node:test';
import assert from 'node:assert/strict';
import { matches, sourceURL, nationalURL } from '../web/model.mjs';

test('searches apply all filters and fold accents', () => {
  const row={search:'Étoile 9990001',topic:'Space',status:'OPPOSED'};
  assert.ok(matches(row,'etoile','OPPOSED','Space'));
  assert.ok(matches(row,'9990001','',''));
  assert.equal(matches(row,'','REGISTERED','Space'),false);
});
test('arbitrary application number opens the fixed official host', () => {
  assert.equal(sourceURL('0,170,580'),'https://ised-isde.canada.ca/cipo/trademark-search/170580?lang=eng');
  assert.equal(sourceURL('2660012'),'https://ised-isde.canada.ca/cipo/trademark-search/2660012?lang=eng');
  for (const invalid of ['','.','0','-1','foo.ca','1?lang=fra','12345678']) assert.equal(sourceURL(invalid),null);
});
test('the CIPO link uses the national form’s encoded All-field search', () => {
  const text = 'Café & Tea + 50% "Été" #1';
  const url = new URL(nationalURL('  ' + text + ' '));
  assert.equal(url.origin + url.pathname,'https://ised-isde.canada.ca/cipo/trademark-search/srch');
  assert.equal(url.searchParams.get('lang'),'eng');
  assert.deepEqual(JSON.parse(decodeURIComponent(url.searchParams.get('payload'))),{
    domIntlFilter:'1',searchfield1:'all',textfield1:text,display:'list',maxReturn:'1000',
    nicetextfield1:null,cipotextfield1:null
  });
  for (const q of ['  ','a'.repeat(501)]) assert.equal(nationalURL(q),url.origin+url.pathname+'?lang=eng');
});
test('formatted application and registration numbers match saved cards', () => {
  const row={search:'0871883 871883 TMA510375'};
  for (const q of ['0,871,883','871883','TMA 510,375']) assert.ok(matches(row,q,'',''));
});
