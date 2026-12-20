const root = document.documentElement;
root.classList.add('js');
const language = document.querySelector('.language');
const theme = document.querySelector('.theme');
const menu = document.querySelector('.menu');
const nav = document.getElementById('contents');
const homeTitle = document.title;
const motion = document.querySelector('.motion');
const orbit = document.querySelector('.orbit');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
let motionChoice;
try { motionChoice = localStorage.getItem('folio-motion'); } catch {}
function syncMotion() {
  const enabled = motionChoice ? motionChoice === 'on' : !reduce.matches;
  const playing = enabled && !document.hidden && !document.querySelector('.detail:target');
  const label = enabled ? motion.dataset.pause : motion.dataset.resume;
  motion.title = label;
  motion.setAttribute('aria-label', label);
  root.classList.toggle('moving', playing);
  root.classList.toggle('paused', !enabled);
  if (playing) orbit.unpauseAnimations();
  else orbit.pauseAnimations();
}
motion.addEventListener('click', () => {
  motionChoice = root.classList.contains('paused') ? 'on' : 'off';
  try { localStorage.setItem('folio-motion', motionChoice); } catch {}
  syncMotion();
});
reduce.addEventListener('change', syncMotion);
document.addEventListener('visibilitychange', syncMotion);
for (const player of document.querySelectorAll('.player')) {
  const video = player.querySelector('video');
  const play = player.querySelector('button');
  video.controls = false;
  player.classList.add('ready');
  play.addEventListener('click', () => {
    player.classList.remove('ready');
    video.controls = true;
    video.focus({preventScroll: true});
    video.play().catch(() => {
      player.closest('figure').classList.add('fallback');
    });
  });
}
const hashTarget = () => document.getElementById(location.hash.slice(1));

function applyTheme() {
  theme.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
}
applyTheme();
theme.addEventListener('click', () => {
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('jz-theme', root.dataset.theme); } catch {}
  applyTheme();
});

function expand(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
}
menu.addEventListener('click', () => expand(!nav.classList.contains('open')));
document.addEventListener('click', e => {
  if (!menu.contains(e.target)) expand(false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    expand(false);
    menu.focus();
  }
});
document.querySelector('.masthead').addEventListener('focusout', e => {
  if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) expand(false);
});

// Keep the same article or section when switching language, even if text wraps differently.
const anchors = Array.from(document.querySelectorAll('#home section[id], [id^="entry-"]'));
language.addEventListener('click', e => {
  if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
  const article = document.querySelector('.detail:target');
  const visible = article || anchors.filter(el => el.getBoundingClientRect().top <= 115).pop();
  const id = visible?.id || 'home';
  const offset = (visible || document.getElementById(id)).getBoundingClientRect().top;
  try {
    sessionStorage.setItem('folio-position', JSON.stringify({ id, offset, to: language.href }));
  } catch {}
});
function route() {
  syncMotion();
  const article = document.querySelector('.detail:target');
  document.title = article ? article.querySelector('h1').textContent + ' · ' + homeTitle : homeTitle;
  language.hash = location.hash;
  document.querySelectorAll('video').forEach(video => {
    if (!video.paused && !video.closest('main').getClientRects().length) video.pause();
  });
  const active = article ? (article.id.startsWith('/work/') ? 'work' : 'path') : location.hash.slice(1);
  nav.querySelectorAll('a').forEach(link => {
    if (link.hash === '#' + active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  const target = hashTarget();
  if (target) target.scrollIntoView({block: 'start'});
}
route();
window.addEventListener('hashchange', route);
try {
  const position = JSON.parse(sessionStorage.getItem('folio-position'));
  sessionStorage.removeItem('folio-position');
  if (position?.to === location.href) {
    const el = document.getElementById(position.id);
    window.addEventListener('load', async () => {
      await document.fonts.ready;
      requestAnimationFrame(() => window.scrollBy(0, el.getBoundingClientRect().top - position.offset));
    }, {once:true});
  }
} catch {}
