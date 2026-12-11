(() => {
  const box = document.querySelector('#pretraga');
  const filter = document.querySelector('#vrsta');
  const yearSelect = document.querySelector('#razred');
  const cards = [...document.querySelectorAll('.course')];
  const years = [...document.querySelectorAll('.year')];
  const status = document.querySelector('#rezultat');
  const norm = (val) => val.toLowerCase().replace(/đ/g,'d').normalize('NFD').replace(/\p{Diacritic}/gu,'');
  const args = new URLSearchParams(location.search);
  if ([...filter.options].some(o => o.value === args.get('vrsta'))) filter.value = args.get('vrsta');
  if ([...yearSelect.options].some(o => o.value === args.get('razred'))) yearSelect.value = args.get('razred');
  if (args.has('q')) box.value = args.get('q').slice(0,120);
  function apply(write = false) {
    const query = norm(box.value).trim();
    const terms = query.split(/\s+/).filter(Boolean);
    const short = cards.find(c => norm(c.dataset.short || '') === query && query);
    let links = 0, courses = 0;
    for (const card of cards) {
      let count = 0;
      const rightYear = (!yearSelect.value || yearSelect.value === card.dataset.year) && (!short || short === card);
      const main = norm(card.querySelector('.card-head').textContent);
      for (const row of card.querySelectorAll('.resource')) {
        const match = (!filter.value || filter.value === row.dataset.kind) && terms.every(t => (main + ' ' + norm(row.textContent + ' ' + row.dataset.label)).includes(t));
        row.hidden = !rightYear || !match;
        count += Number(!row.hidden);
      }
      card.hidden = !count;
      if (count) courses++;
      links += count;
      for (const group of card.querySelectorAll('.resource-block')) group.hidden = !group.querySelector('.resource:not([hidden])');
    }
    for (const year of years) year.hidden = !year.querySelector('.course:not([hidden])');
    document.querySelector('#prazno').hidden = links !== 0;
    const nominative = (n, arr) => n % 100 >= 11 && n % 100 <= 14 ? arr[2] : [1,2,3,4].includes(n%10) ? arr[n%10 === 1 ? 0 : 1] : arr[2];
    status.textContent = links ? links + ' ' + nominative(links,['poveznica','poveznice','poveznica']) + ' · ' + courses + ' ' + nominative(courses,['skupina','skupine','skupina']) : 'Nema rezultata.';
    if (write) {
      const now = new URL(location.href);
      for (const [k,v] of [['q',box.value.trim()],['vrsta',filter.value],['razred',yearSelect.value]]) v ? now.searchParams.set(k,v) : now.searchParams.delete(k);
      history.replaceState(null,'',now);
    }
  }
  for (const input of [box,filter,yearSelect]) input.addEventListener('input', () => apply(true));
  for (const a of document.querySelectorAll('[data-quick]')) a.addEventListener('click', e => {
    e.preventDefault(); box.value=''; yearSelect.value=''; filter.value = a.dataset.quick; apply(true);
    document.querySelector('#katalog').scrollIntoView(); filter.focus({preventScroll:true});
  });
  for (const a of document.querySelectorAll('.top nav a, [data-course-link]')) a.addEventListener('click', () => {
    box.value=''; yearSelect.value=''; filter.value=''; apply(true);
  });
  document.querySelector('#ponisti').addEventListener('click', () => { box.value=''; filter.value=''; yearSelect.value=''; apply(true); box.focus(); });
  apply();
})();
