import { matches, sourceURL, nationalURL } from './model.mjs';

const $ = selector => document.querySelector(selector);
const url = new URL(location.href);
const filters = $('[data-filter]');
if (filters) {
  const cards = [...document.querySelectorAll('[data-mark]')];
  const fields = filters.elements;
  let lastOrder = '';
  function filter() {
    const order=fields.sort.value;
    if (order!==lastOrder) {
      // Start from the permanent alphabetical order so tied dates stay stable.
      const sorted=[...cards];
      if (order) sorted.sort((a,b)=>{
        const x=a.dataset.filed, y=b.dataset.filed;
        if (!x || !y) return Number(!x)-Number(!y);
        return order==='old' ? x.localeCompare(y) : y.localeCompare(x);
      });
      $('.cards').append(...sorted);
      lastOrder=order;
    }
    let count = 0;
    for (const card of cards) {
      card.hidden = !matches(card.dataset,fields.q.value,fields.status.value,fields.topic.value,fields.nice.value);
      if (!card.hidden) count++;
    }
    const q = fields.q.value.trim();
    const elsewhere = $('[data-national]');
    elsewhere.href = nationalURL(q);
    const carried = new URL(elsewhere.href).searchParams.has('payload');
    elsewhere.textContent = carried ? 'Search this text at CIPO →' : 'Search all of Canada at CIPO →';
    const shortcut = $('.national-shortcut');
    if (shortcut) {
      shortcut.href = elsewhere.href;
      shortcut.textContent = carried ? 'Search this text at CIPO' : 'Full CIPO database';
    }
    $('[data-blank]').hidden = !carried;
    const direct = $('[data-number]');
    const href = sourceURL(q);
    direct.hidden = !href;
    if (href) {
      direct.href = href;
      direct.textContent = 'Open application ' + q + ' directly at CIPO';
    } else direct.removeAttribute('href');
    const total = cards.length.toLocaleString('en-CA');
    const filtered = fields.status.value || fields.topic.value || fields.nice.value;
    const message = count ? 'Showing ' + count + ' of ' + total + ' selected applications.'
      : 'No match among these ' + total + ' selected applications' + (filtered ? ' with these filters' : '') +
        '. ' + (filtered ? 'Try clearing the filters. ' : '') + 'Other applications may exist in the national database.';
    $('[data-matches]').textContent = message + (q && !carried ? ' Enter up to 500 characters to carry your text to CIPO.' : '');
    for (const button of filters.querySelectorAll('[data-example]')) {
      button.setAttribute('aria-pressed',String(!filtered && q === button.dataset.example));
    }
    for (const key of ['q','topic','status','nice','sort']) {
      if (fields[key].value) url.searchParams.set(key,fields[key].value);
      else url.searchParams.delete(key);
    }
    url.hash=location.hash;
    history.replaceState(null,'',url);
  }
  for (const key of ['q','topic','status','nice','sort']) fields[key].value = url.searchParams.get(key) || '';
  for (const pair of document.querySelectorAll('[data-related-pair]')) pair.hidden=false;
  for (const button of document.querySelectorAll('[data-status-choice]')) {
    button.disabled=false;
    button.addEventListener('click',()=>{
      fields.q.value=fields.topic.value=fields.nice.value='';
      fields.status.value=button.dataset.statusChoice;
      filter();
      fields.status.focus({preventScroll:true});
      filters.scrollIntoView();
    });
  }
  if ($('[data-status-help]')) $('[data-status-help]').hidden=false;
  filters.hidden = false;
  filters.addEventListener('click',event=>{
    const button=event.target.closest('[data-example]');
    if (!button) return;
    fields.q.value=button.dataset.example;
    fields.status.value=fields.topic.value=fields.nice.value='';
    filter();
  });
  filters.addEventListener('input',filter);
  filters.addEventListener('submit',e=>{e.preventDefault();filter();});
  filters.addEventListener('reset',()=>setTimeout(filter,0));
  filter();
}

const form = $('[data-compare]');
if (form) {
  const response = await fetch(new URL('./data/compare.json',import.meta.url)).catch(()=>null);
  if (response?.ok) {
    const { records: rows } = await response.json();
    const records = new Map(rows.map(r=>[r.number,r]));
    const fields = form.elements;
    for (const k of ['a','b']) if (records.has(url.searchParams.get(k))) fields[k].value=url.searchParams.get(k);
    if (fields.a.value===fields.b.value && records.size>1) fields.b.value=rows.find(r=>r.number!==fields.a.value).number;
    function compare(update) {
      const selections = [fields.a.value,fields.b.value];
      for (const [index, num] of selections.entries()) {
        const r=records.get(num);
        for (const tr of document.querySelectorAll('#compare tr')) {
          const cell=tr.querySelectorAll('[data-field]')[index];
          const key=cell.dataset.field;
          if (key==='name') {
            const a=document.createElement('a');
            a.href='records/'+r.number+'/';
            a.textContent=r.name+' · '+r.number;
            cell.replaceChildren(a);
          } else cell.textContent=r[key] || 'Unlisted';
        }
      }
      if (update) {
        url.searchParams.set('a',fields.a.value);url.searchParams.set('b',fields.b.value);
        url.hash='compare';history.replaceState(null,'',url);
      }
    }
    $('[data-pairs]').hidden=false;
    form.hidden=false;
    form.addEventListener('change',event=>{
      if (fields.a.value===fields.b.value && records.size>1) {
        const other=event.target===fields.a ? fields.b : fields.a;
        other.value=rows.find(r=>r.number!==event.target.value).number;
      }
      compare(true);
    });
    compare(false);
  }
}
