// Phone menu, click-to-play video and the home page search.
const bar = document.querySelector('.bar'), burger = bar.querySelector('.burger');
const menu = o => { bar.classList.toggle('open', o); burger.setAttribute('aria-expanded', o); };
document.addEventListener('click', e => {
  menu(burger.contains(e.target) && !bar.classList.contains('open'));
  const v = e.target.closest('a[data-embed]');
  if (!v || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  const f = document.createElement('iframe'), box = document.createElement('div');
  f.src = v.dataset.embed; f.title = v.dataset.title; f.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture'; f.allowFullscreen = true;
  f.referrerPolicy = 'strict-origin-when-cross-origin'; box.className = 'video'; box.append(f); v.replaceWith(box); f.focus();
});
document.addEventListener('keydown', e => { if (e.key === 'Escape' && bar.classList.contains('open')) { menu(false); burger.focus(); } });
document.getElementById('q')?.addEventListener('input', e => {
  const words = e.target.value.toLowerCase().split(/\s+/);
  let any = false;
  document.querySelectorAll('main section').forEach(s => {
    let hit = false;
    s.querySelectorAll('li').forEach(li => { li.hidden = !words.every(w => li.textContent.toLowerCase().includes(w)); hit ||= !li.hidden; });
    s.hidden = !hit; any ||= hit;
  });
  document.getElementById('none').hidden = any;
});
