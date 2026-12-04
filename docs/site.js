// colour mode: one button that goes round system, light, dark. When the theme changes, the new colours open in a circle from it.
{
  const r = document.documentElement, dark = matchMedia('(prefers-color-scheme: dark)'), b = document.getElementById('theme');
  const NEXT = { system: 'light', light: 'dark', dark: 'system' }, SAY = { system: 'follows this device', light: 'light', dark: 'dark' };
  const theme = (m) => (m === 'system' ? (dark.matches ? 'dark' : 'light') : m);
  const set = (m) => { r.dataset.mode = m; r.dataset.theme = theme(m); b.setAttribute('aria-label', `Colour mode: ${SAY[m]}. Press for ${SAY[NEXT[m]]}.`); };
  const go = (m, x, y) => {
    if (theme(m) === r.dataset.theme || !document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) return set(m);
    r.style.setProperty('--vx', x + 'px'); r.style.setProperty('--vy', y + 'px');
    r.style.setProperty('--vr', Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) + 'px');
    r.classList.add('vt');   // the bar is see-through glass; a snapshot of it loses what is behind, so it goes solid for the change
    document.startViewTransition(() => set(m)).finished.finally(() => r.classList.remove('vt'));
  };
  b.addEventListener('click', () => {
    const q = b.getBoundingClientRect(), m = NEXT[r.dataset.mode];
    localStorage.setItem('theme', m); go(m, q.left + q.width / 2, q.top + q.height / 2);
  });
  dark.addEventListener('change', () => { if (r.dataset.mode === 'system') go('system', innerWidth / 2, 0); });
  set(r.dataset.mode);
}
// phones: the three lines open the menu under the bar and turn into a cross
{
  const top = document.querySelector('.top'), b = document.getElementById('burger');
  const open = (on) => { top.classList.toggle('open', on); b.setAttribute('aria-expanded', on); b.setAttribute('aria-label', on ? 'Close menu' : 'Menu'); };
  b.addEventListener('click', () => open(!top.classList.contains('open')));
  document.getElementById('nav').addEventListener('click', (e) => { if (e.target.closest('a')) open(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') open(false); });
}
// each paper link gets its glyph in front of the word; the part marked mv is the one that moves under the pointer
{
  const G = {
    'Project page': ['g-page', '<path d="M10 5.5H6.5a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V14"/><path class="mv" d="M13.5 4.5h6v6M19.5 4.5l-8 8"/>'],
    Paper: ['g-doc', '<path d="M13.5 3.5h-6A1.5 1.5 0 0 0 6 5v14a1.5 1.5 0 0 0 1.5 1.5h9A1.5 1.5 0 0 0 18 19V8z"/><path class="mv" d="M13.5 3.5V8H18"/><path d="M9 12.5h6M9 16h4"/>'],
    Code: ['g-code', '<path class="mv l" d="M8.5 7.5 4 12l4.5 4.5"/><path class="mv r" d="M15.5 7.5 20 12l-4.5 4.5"/>'],
    Video: ['g-play', '<rect x="3.5" y="5.5" width="17" height="13" rx="3"/><path class="mv" d="M10.5 9.3v5.4l4.4-2.7z"/>'],
    Data: ['g-data', '<ellipse cx="12" cy="6.5" rx="7" ry="3"/><path d="M5 6.5v11c0 1.7 3.1 3 7 3s7-1.3 7-3v-11"/><path class="mv" d="M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/>'],
    Poster: ['g-post', '<rect x="5" y="3.5" width="14" height="17" rx="1.5"/><rect class="mv" x="8" y="6.5" width="8" height="5.5" rx="0.5"/><path d="M8 15.5h8"/>'],
    Supp: ['g-clip', '<path class="mv" d="m19 11.5-7 7a4.5 4.5 0 0 1-6.4-6.4l7.5-7.5a3 3 0 0 1 4.3 4.3l-7.5 7.4a1.5 1.5 0 0 1-2.1-2.1l6.8-6.8"/>'],
    'Challenge paper': ['g-cup', '<g class="mv"><path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5.5a2.5 2.5 0 0 0 2.7 3.3M16 6h2.5a2.5 2.5 0 0 1-2.7 3.3"/></g><path d="M12 13v4M8.5 20h7"/>'],
  };
  for (const a of document.querySelectorAll('.links a')) {
    const g = G[a.textContent]; if (g) a.insertAdjacentHTML('afterbegin', `<svg class="${g[0]}" viewBox="0 0 24 24" aria-hidden="true">${g[1]}</svg>`);
  }
}
// papers on a wide screen: one is on show at a time (refine.css). The row of small pictures under it is made here from the papers themselves;
// the paper whose picture is pressed, or pointed at for a moment, goes on show. If this never runs, the papers stay a plain list.
{
  const pubs = document.querySelector('.pubs');
  if (pubs) {
    const rows = [...pubs.querySelectorAll('.row')], strip = document.createElement('ol'); let wait;
    const show = (i) => rows.forEach((r, k) => { r.classList.toggle('on', k === i); strip.children[k].firstChild.setAttribute('aria-current', k === i); });
    strip.className = 'strip'; strip.setAttribute('aria-label', 'Choose a paper');
    rows.forEach((r, i) => {
      // its short name is the title up to the colon, unless the paper gives one; its picture is the paper's own, or the still it names
      strip.insertAdjacentHTML('beforeend', `<li><button type="button"><img src="${r.dataset.still || r.querySelector('.thumb img').getAttribute('src')}" alt="" loading="lazy"><b>${r.dataset.short || r.querySelector('h3').textContent.split(':')[0]}</b> <span>${r.querySelector('.venue').textContent}</span></button></li>`);
      const b = strip.lastChild.firstChild;
      b.addEventListener('click', () => show(i));
      b.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') wait = setTimeout(show, 110, i); });   // a pointer only passing over chooses nothing
      b.addEventListener('pointerleave', () => clearTimeout(wait));
    });
    pubs.append(strip); pubs.classList.add('stage'); show(0);
  }
}
// films: YouTube is loaded only when the still is pressed; the short LSMI clips play while they are in view
for (const a of document.querySelectorAll('a.video')) a.addEventListener('click', (e) => {
  e.preventDefault();
  a.outerHTML = `<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/${a.dataset.yt}?autoplay=1" title="${a.getAttribute('aria-label')}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>`;
});
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const io = new IntersectionObserver((es) => es.forEach((e) => (e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause())), { threshold: 0.25 });
  document.querySelectorAll('video.clip').forEach((v) => io.observe(v));
}
// gallery: a photo opens large over the page. The arrows, the arrow keys or a sideways swipe go to the next one;
// the photo on show slips away as the next comes in from the side it was called from (the movement itself is in refine.css)
{
  const shots = [...document.querySelectorAll('.shots a')], n = shots.length;
  if (n) {
    document.body.insertAdjacentHTML('beforeend', `<dialog class="lb" aria-label="Photo viewer">
<img alt="">
<button type="button" class="x" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button>
<button type="button" class="prev" aria-label="Previous photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5.5 8 12l6.5 6.5"/></svg></button>
<button type="button" class="next" aria-label="Next photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5.5 16 12l-6.5 6.5"/></svg></button>
</dialog>`);
    const lb = document.body.lastElementChild;
    let big = lb.firstElementChild, at = 0, x0 = 0, y0 = 0, slid = 0, still;
    // photo i takes the place of the one on show; d says which side it comes in from (1 from the right, -1 from the left, 0 neither)
    const put = async (i, d) => {
      const img = new Image(); img.draggable = false; img.alt = shots[i].firstElementChild.alt; img.style.setProperty('--dir', d); img.src = shots[at = i].href;
      await img.decode().catch(() => {});
      if (i !== at) return;   // another photo was asked for while this one was loading
      const old = big; big = img; old.after(img);
      old.style.setProperty('--dir', d); old.classList.add('out'); setTimeout(() => old.remove(), 600);   // out of the page once it has gone (0.5 s in refine.css)
      for (const k of [1, n - 1]) new Image().src = shots[(i + k) % n].href;   // the photos either side, fetched before they are asked for
    };
    const step = (d) => put((at + d + n) % n, d);
    shots.forEach((el, i) => el.addEventListener('click', (ev) => {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;   // a new tab or window was asked for: the link does that itself
      ev.preventDefault(); big.removeAttribute('src'); put(i, 0); lb.showModal();   // whatever was on show last time is not shown again
    }));
    lb.querySelector('.x').addEventListener('click', () => lb.close());
    lb.querySelector('.prev').addEventListener('click', () => step(-1));
    lb.querySelector('.next').addEventListener('click', () => step(1));
    lb.addEventListener('click', (ev) => { if (ev.target === lb) lb.close(); });   // the dark around the photo closes it too
    lb.addEventListener('close', () => shots[at].focus());   // back on the page, at the photo last looked at
    lb.addEventListener('keydown', (ev) => { if (ev.key === 'ArrowRight') step(1); else if (ev.key === 'ArrowLeft') step(-1); });
    // a finger across the screen
    lb.addEventListener('pointerdown', (ev) => { x0 = ev.clientX; y0 = ev.clientY; });
    lb.addEventListener('pointerup', (ev) => {
      const dx = ev.clientX - x0; if (ev.pointerType !== 'mouse' && Math.abs(dx) > 40 && Math.abs(dx) > 2 * Math.abs(ev.clientY - y0)) step(dx < 0 ? 1 : -1);
    });
    // two fingers across a trackpad: one photo for each swipe, however long it glides on. Nothing behind the photo scrolls, and the browser does not go back a page.
    lb.addEventListener('wheel', (ev) => {
      if (ev.ctrlKey) return;   // a pinch: the browser's own zoom
      ev.preventDefault(); clearTimeout(still); still = setTimeout(() => (slid = 0), 140);
      if (slid === null || Math.abs(ev.deltaX) <= Math.abs(ev.deltaY)) return;
      slid += ev.deltaX; if (Math.abs(slid) > 60) { step(slid > 0 ? 1 : -1); slid = null; }
    }, { passive: false });
  }
}
// visits are counted with Google Analytics (the old site's own property), loaded once the page has finished so it never holds the page up; not on local previews
if (/(^|\.)dykim\.me$/.test(location.hostname)) addEventListener('load', () => setTimeout(() => {
  window.dataLayer = window.dataLayer || []; window.gtag = function () { dataLayer.push(arguments); };
  gtag('js', new Date()); gtag('config', 'G-KL3H68XLCP');
  const s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=G-KL3H68XLCP'; document.head.append(s);
}, 0));
// entrances: things ease up into place the first time they come into view, neighbours a beat apart
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('main h2, .exp > li, .pubs .row, .pubs .strip, .list > li, .foot, .paper header, .paper section, .gallery > p, .shots').forEach((el) => {
    const sibs = [...el.parentElement.children].filter((s) => s.tagName === el.tagName); el.style.setProperty('--d', `${Math.min(sibs.indexOf(el), 3) * 0.07}s`);
    el.classList.add('rv'); io.observe(el);
  });
}
