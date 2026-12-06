export function fold(value) {
  return (value || '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
}
export function matches(row, query, status, topic, nice) {
  if (nice && !(row.classes || "").split(" ").includes(nice)) return false;
  const normalized = fold(query).replace(/^(tma)?([0-9, ]+)$/, (_,prefix,digits)=>(prefix || '') + digits.replace(/[, ]/g,''));
  return fold(row.search).includes(normalized) && (!status || row.status === status) && (!topic || row.topic === topic);
}
export function sourceURL(raw) {
  const number = raw.trim().replaceAll(',', '');
  if (!/^\d{1,7}$/.test(number) || Number(number) < 1) return null;
  return 'https://ised-isde.canada.ca/cipo/trademark-search/' + Number(number) + '?lang=eng';
}

// CIPO's own share links encode the search JSON, then serialize it as a URL parameter.
// Only the text travels. A local status or topic has no exact national equivalent.
export function nationalURL(raw) {
  const url = new URL('https://ised-isde.canada.ca/cipo/trademark-search/srch?lang=eng');
  const text = raw.trim();
  if (text && text.length <= 500) {
    const criteria = {domIntlFilter:'1', searchfield1:'all', textfield1:text,
      display:'list', maxReturn:'1000', nicetextfield1:null, cipotextfield1:null};
    url.searchParams.set('payload',encodeURIComponent(JSON.stringify(criteria)));
  }
  return url.href;
}

// All amounts are integer Canadian cents. Each comparison assumes one payment year.
export function feeTotal(rates, channel, classes) {
  if (!Number.isInteger(classes) || classes < 1 || classes > 45 || !['online','other'].includes(channel)) {
    throw new RangeError('Choose a submission channel and a whole class count from 1 to 45.');
  }
  const first = rates[channel], extra = (classes - 1) * rates.extra;
  return {first, extra, total:first + extra};
}
