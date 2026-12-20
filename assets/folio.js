const root = document.documentElement;
root.classList.add('js');
const language = document.querySelector('.language');
const theme = document.querySelector('.theme');
const menu = document.querySelector('.menu');
const nav = document.getElementById('contents');
const homeTitle = document.title;
// The heading stays selectable and readable if its lettering fails to load.
const lettering = document.querySelector('.intro h1 img');
const showLettering = () => lettering.parentElement.classList.add('lettered');
if (lettering.naturalWidth) showLettering();
else lettering.addEventListener('load', showLettering, {once:true});
// On a direct visit the URL fragment is available before CSS applies :target.
const hashTarget = () => document.getElementById(location.hash.slice(1));
const currentArticle = () => hashTarget()?.closest('main.detail');
const motion = document.querySelector('.motion');
const orbit = document.querySelector('.orbit');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
// A lightly ruled field, displaced by two moving wave packets and the pointer.
// Draw the grid at a low frame rate. The reading column stays almost unmarked.
function paperField(canvas) {
  const ctx = canvas.getContext('2d');
  let w = 0, h = 0, mask, running = false, timer = 0, time = 0, last = 0;
  let ink, accent;
  const mouse = { x: -500, y: -500, strength: 0, target: 0 };
  function resize() {
    w = canvas.clientWidth;
    h = canvas.clientHeight;
    const ratio = Math.min(devicePixelRatio, 1.5);
    canvas.width = Math.ceil(w * ratio);
    canvas.height = Math.ceil(h * ratio);
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    const margin = Math.max(.1, (w - 1160) / (2*w));
    mask = ctx.createLinearGradient(0,0,w,0);
    for (const [pos,alpha] of [[0,1],[margin*.7,.78],[margin+.1,.11],[.5,.055],[.9-margin,.11],[1-margin*.7,.78],[1,1]])
      mask.addColorStop(pos, 'rgba(0,0,0,' + alpha + ')');
    const css = getComputedStyle(root);
    ink = css.getPropertyValue('--engraving');
    accent = css.getPropertyValue('--accent');
    paint();
  }
  function paint() {
    const {sin,cos,exp,PI}=Math;
    const unit = w < 650 ? 33 : 44;
    const t = time + scrollY * .00053;
    const edge = Math.min(184,w*.105);
    const cx=w-edge*.55+edge*.32*cos(t*.68), cy=h*(.46+.22*sin(t*.47));
    const bx=edge*.38+edge*.31*sin(t*.64), by=h*(.67+.19*cos(.63*t));
    const radius=Math.min(300,.3*h,w*.24);
    ctx.clearRect(0,0,w,h);
    ctx.strokeStyle=ink;
    ctx.globalAlpha=.14;
    ctx.lineWidth=.66;
    ctx.beginPath();
    for (const vertical of [true,false]){
      const length = vertical ? h : w;
      for(let i=-unit;i<(vertical?w:h)+unit;i+=unit){
        for(let j=-unit;j<=length+unit;j+=12){
          const x=vertical?i:j,y=vertical?j:i;
          const u=x-cx,v=y-cy, a=x-bx,b=y-by;
          const g=.34*exp(-(u*u+v*v)/(radius*radius));
          const l=.27*exp(-(a*a+b*b)/(radius*radius));
          const m=mouse.strength*.24*exp(-((x-mouse.x)**2+(y-mouse.y)**2)/19000);
          const px=x+u*g-a*l+(x-mouse.x)*m;
          const py=y+v*g-b*l+(y-mouse.y)*m;
          if(j===-unit) ctx.moveTo(px,py);
          else ctx.lineTo(px,py);
        }
      }
    }
    ctx.stroke();
    for(const side of [1,-1]){
      const x=side===1?cx:bx, y=side===1?cy:by;
      for(let n=0;n<14;n++){
        ctx.beginPath();
        const phase=.3*n+side*t;
        for(let i=0;i<=100;i++){
          const theta=i*PI/50;
          const r=radius*(.21+n*.052)*(1+.105*cos(3*theta+phase)+.064*sin(5*theta-.8*phase));
          const px=x+r*cos(theta),py=y+r*sin(theta)*.87;
          if(i)ctx.lineTo(px,py);else ctx.moveTo(px,py);
        }
        ctx.strokeStyle=n===6?accent:ink;
        ctx.globalAlpha=n===6?.29:.19;
        ctx.lineWidth=n===6?1:.8;
        ctx.closePath();
        ctx.stroke();
      }
    }
    ctx.globalAlpha=1;
    ctx.globalCompositeOperation='destination-in';
    ctx.fillStyle=mask;
    ctx.fillRect(0,0,w,h);
    ctx.globalCompositeOperation='source-over';
  }
  function tick(now) {
    if (!running) return;
    if (now - last > 48) {
      time+=Math.min(100,now-last)*.00052;
      last=now;
      mouse.strength+=(mouse.target-mouse.strength)*.15;
      paint();
    }
    timer=requestAnimationFrame(tick);
  }
  window.addEventListener('resize',resize,{passive:true});
  document.addEventListener('pointermove',e=>{
    if(e.pointerType==='mouse'&&running) Object.assign(mouse,{x:e.clientX,y:e.clientY,target:1});
  },{passive:true});
  document.addEventListener('pointerleave',()=>{mouse.target=0;});
  new MutationObserver(resize).observe(root,{attributes:true,attributeFilter:['data-theme']});
  resize();
  return enabled=>{
    if(enabled===running)return;
    running=enabled;
    cancelAnimationFrame(timer);
    if(enabled) timer=requestAnimationFrame(tick);
  };
}
const animatePaper = paperField(document.querySelector('.field'));
let motionChoice;
try { motionChoice = localStorage.getItem('folio-motion'); } catch {}
function syncMotion() {
  const enabled = motionChoice ? motionChoice === 'on' : !reduce.matches;
  const playing = enabled && !document.hidden;
  animatePaper(playing);
  const label = enabled ? motion.dataset.pause : motion.dataset.resume;
  motion.title = label;
  motion.setAttribute('aria-label', label);
  root.classList.toggle('moving', playing);
  root.classList.toggle('paused', !enabled);
  if (playing && !currentArticle()) orbit.unpauseAnimations();
  else orbit.pauseAnimations();
}
motion.addEventListener('click', () => {
  motionChoice = root.classList.contains('paused') ? 'on' : 'off';
  try { localStorage.setItem('folio-motion', motionChoice); } catch {}
  syncMotion();
});
reduce.addEventListener('change', syncMotion);
document.addEventListener('visibilitychange', syncMotion);
// Hidden articles share the homepage DOM. Fetch only covers near the reader.
const covers = new IntersectionObserver(entries => {
  for (const {target, isIntersecting} of entries) {
    if (!isIntersecting) continue;
    covers.unobserve(target);
    target.poster = target.dataset.poster;
  }
}, {rootMargin: '600px 0px'});
for (const video of document.querySelectorAll('video[data-poster]')) covers.observe(video);

for (const player of document.querySelectorAll('.player')) {
  const video = player.querySelector('video');
  const play = player.querySelector('.play');
  video.controls = false;
  player.classList.add('ready');
  function start(at,focus){
    player.classList.remove('ready');
    video.controls = true;
    if(focus)video.focus({preventScroll:true});
    // WebKit may have chosen the desktop source before the viewport settled.
    if (!video.readyState) {
      const selected = [...video.querySelectorAll('source')].find(s=>!s.media || matchMedia(s.media).matches);
      if (selected && selected.src !== video.currentSrc) video.src = selected.src;
    }
    if (at !== undefined) {
      const seek = () => {video.currentTime = at};
      if (video.readyState) seek();
      else video.addEventListener('loadedmetadata', seek, {once:true});
    }
    video.play().catch(e=>{
      if(e.name!=='AbortError') player.closest('figure').classList.add('fallback');
    });
  }
  play.addEventListener('click', () => start(undefined,true));
  video.addEventListener('play',()=>{
    document.querySelectorAll('video').forEach(other=>{if(other!==video&&!other.paused)other.pause()});
  });
  const chapters=Array.from(player.closest('figure').querySelectorAll('[data-time]'));
  if(chapters.length){
    const peak = player.closest('figure').querySelector('output');
    chapters.forEach(b=>b.addEventListener('click',()=>start(Number(b.dataset.time),false)));
    video.addEventListener('timeupdate',()=>{
      const active=chapters.filter(b=>video.currentTime>=Number(b.dataset.time)).pop();
      if(!active || active.getAttribute('aria-pressed')==='true')return;
      if (peak) peak.value=active.dataset.result;
      chapters.forEach(b=>b.setAttribute('aria-pressed',String(b===active)));
    });
  }
}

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
  const article = currentArticle();
  const candidates = article ? [...article.querySelectorAll('.passage')] : anchors;
  const visible = candidates.filter(el => el.getBoundingClientRect().top <= 115).pop() || article;
  const id = visible?.id || 'home';
  const offset = (visible || document.getElementById(id)).getBoundingClientRect().top;
  try {
    sessionStorage.setItem('folio-position', JSON.stringify({ id, offset, to: language.href }));
  } catch {}
});
function route() {
  // The former piano study is now part of the tactile feedback project.
  if (location.hash === '#/work/piano' || location.hash === '#entry-piano') {
    location.replace(location.hash.replace('piano','tactile'));
    return;
  }
  syncMotion();
  const article = currentArticle();
  document.title = article ? article.querySelector('h1').textContent + ' · ' + homeTitle : homeTitle;
  language.hash = location.hash;
  document.querySelectorAll('video').forEach(video => {
    if (!video.paused && !video.closest('main').getClientRects().length) video.pause();
  });
  const entry=article ? document.getElementById('entry-'+article.id.split('/').pop()) : hashTarget();
  const active = entry?.closest('section')?.id;
  nav.querySelectorAll('a').forEach(link => {
    if (link.hash === '#' + active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  document.querySelector('.skip').href = article ? '#' + article.id : '#home';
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
