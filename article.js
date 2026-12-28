// Small script for the article pages (/a/<slug>/): theme switch, mobile menu and share buttons.
// The article itself is plain HTML and reads fine without JavaScript.
(function () {
  const $ = id => document.getElementById(id);
  const root = document.documentElement;
  root.classList.add('js');

  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  $('theme-btn').addEventListener('click', () => {
    const t = isDark() ? 'light' : 'dark';
    root.dataset.theme = t;
    try { localStorage.setItem('theme', t); } catch (e) {}
    const m = document.querySelector('meta[name="theme-color"]'); if (m) m.content = t === 'dark' ? '#0A0F14' : '#F5F7F8';
  });

  const nav = $('site-nav'), menuBtn = $('menu-btn');
  const setMenu = open => {
    nav.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  menuBtn.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  nav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  const header = $('site-header');
  const onScroll = () => header.classList.toggle('scrolled', window.scrollY > 8);
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  const url = $('r-share').dataset.url, copy = $('r-copy'), more = $('r-native');
  copy.hidden = false;
  copy.addEventListener('click', () => {
    const ok = () => { copy.textContent = 'Link copied'; setTimeout(() => { copy.textContent = 'Copy link'; }, 1800); };
    const fail = () => { window.prompt('Copy this link:', url); };
    try { navigator.clipboard.writeText(url).then(ok, fail); } catch (e) { fail(); }
  });
  if (navigator.share) {
    more.hidden = false;
    more.addEventListener('click', () => { navigator.share({ title: document.querySelector('h1').textContent, url }).catch(() => {}); });
  }
})();
