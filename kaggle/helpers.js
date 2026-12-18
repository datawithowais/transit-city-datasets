window.__K = (function () {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const setIn = (el, v) => {
    const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, v);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
  };
  const btnText = (t, root) => [...(root || document).querySelectorAll('button')].filter(b => (b.innerText || '').trim() === t && b.offsetParent);
  const LIC = {
    'ODbL': /^Database: Open Database, Contents: Database Contents/,
    'CC BY 4.0': /^Attribution 4\.0 International \(CC BY 4\.0\)/,
    'CC BY-SA 4.0': /^CC BY-SA 4\.0/,
    'Other': /^Other \(specified in description\)/,
    'Other (non-commercial)': /^Other \(specified in description\)/
  };
  async function create(url, title) {
    const nb = [...document.querySelectorAll('button')].find(b => /^\s*\S*\s*New Dataset\s*$/.test(b.innerText));
    if (!nb) return 'no new btn';
    nb.click(); await sleep(2500);
    const tab = [...document.querySelectorAll('[role=tab]')].find(t => t.innerText.trim() === 'Link');
    if (!tab) return 'no link tab';
    tab.click(); await sleep(1500);
    const u = [...document.querySelectorAll('input')].find(i => /remote URL/i.test(i.placeholder || ''));
    if (!u) return 'no url input';
    u.focus(); setIn(u, url); u.blur(); await sleep(800);
    for (let k = 0; k < 8; k++) {
      const c = btnText('Continue')[0];
      if (c && !c.disabled) c.click();
      await sleep(4000);
      if ([...document.querySelectorAll('input')].some(i => /dataset title/i.test(i.placeholder || ''))) break;
    }
    const ti = [...document.querySelectorAll('input')].find(i => /dataset title/i.test(i.placeholder || ''));
    if (!ti) return 'no title input';
    ti.focus(); setIn(ti, title); await sleep(1500);
    const files = (document.body.innerText.match(/Files\s*\n[^\n]*/) || [''])[0];
    const panel = ti.closest('[role=dialog], [class*=Drawer], [class*=drawer]') || document;
    let cr = btnText('Create', panel).pop() || btnText('Create').pop();
    if (!cr || cr.disabled) return 'create not ready | ' + files;
    cr.click();
    for (let k = 0; k < 15; k++) { await sleep(2000); if (/created successfully/.test(document.body.innerText)) return 'created | ' + files.replace(/\s+/g, ' '); }
    return 'unknown after create | ' + files.replace(/\s+/g, ' ');
  }
  async function subtitle(sub) {
    const i = [...document.querySelectorAll('input')].find(e => /snappy subtitle/i.test(e.placeholder || ''));
    if (!i) return 'no subtitle input';
    i.focus(); setIn(i, sub); await sleep(800);
    const b = btnText('Save Changes')[0];
    if (!b || b.disabled) return 'save not ready';
    b.click(); await sleep(3000);
    return 'subtitle ok';
  }
  async function desc(slug) {
    let md = await (await fetch(`https://raw.githubusercontent.com/datawithowais/transit-city-datasets/main/${slug}/README.md?x=` + Date.now())).text();
    md = md.replace(/^Subtitle:.*\n+/, '').split('\n').filter(l => !/Suggested Kaggle licence/.test(l)).join('\n').replace(/ ?On Kaggle choose[^.\n]*\.?/g, '');
    const eb = [...document.querySelectorAll('button')].find(b => b.getAttribute('aria-label') === 'Edit description');
    if (!eb) return 'no edit btn';
    eb.click(); await sleep(2500);
    const ta = [...document.querySelectorAll('textarea')].find(t => t.offsetParent && t.getBoundingClientRect().height > 60) || (document.activeElement.tagName === 'TEXTAREA' ? document.activeElement : null);
    if (!ta) return 'no textarea';
    ta.focus(); setIn(ta, md); await sleep(1000);
    const sv = btnText('Save')[0];
    if (!sv) return 'no save';
    sv.click(); await sleep(3500);
    return 'desc ' + md.length;
  }
  async function licence(name) {
    const nb = [...document.querySelectorAll('button')].find(b => b.getAttribute('aria-label') === 'Navigate and edit license');
    if (!nb) return 'no lic btn';
    nb.click(); await sleep(2500);
    const sel = [...document.querySelectorAll('[aria-haspopup=listbox],[role=combobox]')].filter(e => e.offsetParent).find(e => /Unknown|Other|CC|Database|Attribution|MIT|Apache/.test(e.innerText || ''));
    if (!sel) return 'no select';
    sel.scrollIntoView({ block: 'center' });
    ['mousedown', 'mouseup', 'click'].forEach(t => sel.dispatchEvent(new MouseEvent(t, { bubbles: true })));
    await sleep(1200);
    const o = [...document.querySelectorAll('[role=option],li')].find(o => LIC[name].test(o.innerText.trim()));
    if (!o) return 'no option ' + name;
    o.click(); await sleep(1000);
    btnText('Save')[0].click(); await sleep(3000);
    return 'licence ' + ((document.body.innerText.match(/Successfully updated the license/) || ['?'])[0]);
  }
  async function tags(pairs) {
    const ab = btnText('Add Tags')[0];
    if (!ab) return 'no add tags';
    ab.scrollIntoView({ block: 'center' }); await sleep(500); ab.click(); await sleep(2000);
    const r = [];
    for (const [q, p] of pairs) {
      const i = [...document.querySelectorAll('input')].find(e => /Search Tags/i.test(e.placeholder || ''));
      if (!i) { r.push('noinput'); break; }
      setIn(i, q); await sleep(1500);
      const c = [...document.querySelectorAll('li,[role=option],button,div')].filter(e => e.children.length <= 2 && e.innerText && e.innerText.trim() === p);
      if (!c.length) { r.push('x' + p); continue; }
      c[c.length - 1].click(); await sleep(700); r.push('+' + p);
    }
    const ap = btnText('Apply')[0];
    if (ap) { ap.click(); await sleep(3000); }
    return r.join(' ');
  }
  async function publish() {
    const sel = [...document.querySelectorAll('[aria-haspopup=listbox],[role=combobox]')].find(e => /Private/.test(e.innerText));
    if (!sel) return /can not be made private/.test(document.body.innerText) ? 'already public' : 'no select';
    sel.scrollIntoView({ block: 'center' });
    ['mousedown', 'mouseup', 'click'].forEach(t => sel.dispatchEvent(new MouseEvent(t, { bubbles: true })));
    await sleep(1200);
    const o = [...document.querySelectorAll('li,[role=option]')].find(o => /Public$/.test(o.innerText.trim()) && o.innerText.trim().length < 20);
    if (!o) return 'no public option';
    o.click(); await sleep(2000);
    const b = [...document.querySelectorAll('button')].find(b => /Make Dataset Public/.test(b.innerText));
    if (!b) return 'no confirm';
    b.click(); await sleep(5000);
    return (document.body.innerText.match(/Successfully published your dataset|can not be made private/) || ['?'])[0];
  }
  return { create, subtitle, desc, licence, tags, publish, sleep };
})();
'helpers loaded';
