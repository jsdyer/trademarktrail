import {feeTotal} from './model.mjs';

const el = id => document.getElementById(id);
const {years,presets} = JSON.parse(el('fee-data').textContent);
const count = el('count'), totals = el('totals'), example = el('example');
const cad = new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'});
const money = cents => cad.format(cents/100);

function add(parent,tag,text,cls) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  parent.append(node);
  return node;
}
function render() {
  totals.replaceChildren();
  if (!count.validity.valid) {
    totals.textContent = 'Enter a whole number of classes from 1 to 45.';
    return;
  }
  const n = count.valueAsNumber, service = el('service').value, channel = el('channel').value;
  const quotes = Object.entries(years).map(([year,row]) => {
    const rates = row[service];
    return {year,rates,...feeTotal(rates,channel,n)};
  });
  const scale = Math.max(...quotes.map(q => q.total));
  add(totals,'h2',`One ${service} · ${n} class${n===1?'':'es'}`);
  for (const q of quotes) {
    add(totals,'div',`Received in ${q.year}`);
    add(totals,'strong',money(q.total),'fee-amount');
    const bar = add(totals,'div','','fee-bar');
    bar.setAttribute('aria-hidden','true');
    for (const key of ['first','extra']) add(bar,'span','',key).style.width = (100*q[key]/scale)+'%';
    add(totals,'div','First class · '+money(q.first),'fee-key first');
    add(totals,'p',`${n-1} extra × ${money(q.rates.extra)} = ${money(q.extra)}`,'fee-key extra');
  }
  const first = quotes[0], last = quotes.at(-1);
  add(totals,'strong',`Difference (${last.year} minus ${first.year}) · ${money(last.total-first.total)}`);
}
function useRecord(id) {
  if (!Object.hasOwn(presets,id)) return;
  const record = presets[id];
  count.value = record.count;
  example.replaceChildren();
  add(example,'a',`See ${record.name} · application ${id}`).href = '../records/'+id+'/';
  render();
}
for (const btn of document.querySelectorAll('[data-example]')) btn.onclick = () => useRecord(btn.dataset.example);
count.oninput = () => {example.replaceChildren(); render();};
el('channel').onchange = el('service').onchange = render;
useRecord(new URLSearchParams(location.search).get('record'));
render();
el('fee-tool').hidden = false;
