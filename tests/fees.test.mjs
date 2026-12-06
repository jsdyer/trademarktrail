import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {feeTotal} from '../web/model.mjs';

const {years} = JSON.parse(readFileSync(new URL('../data/fees.json', import.meta.url)));
test('filing and renewal use different extra-class rates in integer cents', () => {
  assert.equal(feeTotal(years[2026].application,'online',12).total,213050);
  assert.equal(feeTotal(years[2027].application,'online',12).total,216668);
  assert.equal(feeTotal(years[2026].renewal,'other',2).total,92959);
  assert.equal(feeTotal(years[2027].renewal,'online',2).total,79382);
  assert.equal(feeTotal(years[2027].application,'other',1).extra,0);
  assert.equal(feeTotal(years[2027].application,'other',45).extra,44*15157);
  for (const n of [NaN,0,1.5,46]) assert.throws(()=>feeTotal(years[2027].application,'online',n));
});
