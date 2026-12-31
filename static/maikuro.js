/* Maikuro, the homepage goose. Built by build/pet.py from kosmo's pet widget. */
(() => {
  const script = document.currentScript;
  const image = new URL('img/maikuro.webp', script.src).href;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const host = document.createElement('div');
  host.id = 'maikuro-pet';
  const root = host.attachShadow({mode: 'open'});
  root.innerHTML = `
    <style>
      :host { all: initial; position:fixed; z-index:39; width:var(--size); height:calc(var(--size)*.47);
        color:#103e85; font: 16px/1.4 var(--f-body,system-ui),sans-serif; isolation:isolate; }
      * {box-sizing:border-box}
      [hidden] {display:none!important}
      button {font:inherit;color:inherit}
      button {cursor:pointer; border:0; background:transparent; padding:0; touch-action:manipulation}
      button:focus-visible {outline:3px solid #2173ff; outline-offset:3px}
      #goose {position:relative; width:100%; height:100%; cursor:grab; touch-action:none; user-select:none;
        -webkit-user-select:none; -webkit-tap-highlight-color:transparent}
      #goose:focus-visible {outline:none}
      #goose:focus-visible::before {background:#0b50b7}
      #goose:active {cursor:grabbing}
      #goose::before {content:"";position:absolute;bottom:1%;left:13%;width:74%;height:10%;
        background:#0036742b;border-radius:100%; filter:blur(2px)}
      #sprite {position:absolute; bottom:0; left:0; width:100%; aspect-ratio:192/208;
        background-size:800% 1100%; pointer-events:none}
      #menu {position:absolute;display:flex;flex-direction:column-reverse;text-align:center;white-space:nowrap}
      #menu.below {flex-direction:column}
      #menu.below #hint {margin:3px auto 0}
      #actions {display:flex;align-items:center;justify-content:center;gap:3px;border:2px solid #0b50b7;
        border-radius:30px;background:#fff;box-shadow:0 4px 0 #0b50b722;padding:5px;white-space:nowrap}
      #menu button {padding:7px 13px; font-weight:700; border-radius:22px; font-size:15px}
      #pet {background:#ffdf21;color:#123a76}
      #menu button:hover {background:#0b50b7;color:#fff}
      #hint {display:table;margin:0 auto 3px;padding:1px 10px;border-radius:12px;background:#ffffffd1;font-size:14px;font-weight:500;color:#254c7d;cursor:default;user-select:none}
      #menu::after {content:"";position:absolute;left:0;right:0;top:100%;height:4px}
      #menu.below::after {top:auto;bottom:100%}
      #heart {position:absolute; z-index:1; bottom:65%; left:24%; color:#ffcd00; font-size:30px; line-height:1;
        -webkit-text-stroke:2px #0b50b7; pointer-events:none; animation:rise 950ms ease-out both}
      @keyframes rise {0%{opacity:0;transform:scale(.6)} 20%{opacity:1} 100%{transform:translateY(-16px);opacity:0}}
      @media (prefers-reduced-motion: reduce) {#heart {animation:none}}
    </style>
    <button id="goose" aria-expanded="false" aria-controls="menu">
      <span id="sprite"></span>
    </button>
    <div id="menu" hidden>
      <div id="actions"><button id="pet"></button><button id="talk"></button></div>
      <span id="hint"></span>
    </div>`;
  const byId = id => root.getElementById(id);
  const goose = byId('goose'), sprite = byId('sprite'), menu = byId('menu');
  const talk = byId('talk');
  const chat = () => document.getElementById('qq');
  const chatting = () => !!chat() && !chat().hidden;
  function labels() {
    const zh = document.documentElement.lang !== 'en';
    byId('pet').textContent = zh ? '摸摸' : 'Pet';
    talk.textContent = zh ? '聊天' : 'Chat';
    byId('hint').textContent = zh ? '拖我去别处' : 'Drag to move';
    goose.setAttribute('aria-label', zh ? 'Maikuro，打开选项，方向键移动' : 'Maikuro, open pet options. Use arrow keys to move.');
    if (!menu.hidden) position(x,y);
  }
  new MutationObserver(labels).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  sprite.style.backgroundImage = 'url("' + image + '")';
  const delay = {
    0:[280,110,110,140,140,320], 1:[120,120,120,120,120,120,120,220],
    2:[120,120,120,120,120,120,120,220], 3:[140,140,140,280],
    4:[140,140,140,140,280], 6:[150,150,150,150,150,260]
  };
  let animation, row, frame, petTimer, hideTimer, drag, x, y, moved = false, grounded = true;
  function animate(next) {
    clearTimeout(animation);
    row = next;
    frame = 0;
    function tick() {
      const index = reduced.matches ? 0 : frame;
      sprite.style.backgroundPosition = (index*100/7)+'% '+(row*10)+'%';
      if (reduced.matches) return;
      animation = setTimeout(() => {
        frame = (frame+1) % delay[row].length;
        if (!frame && (row === 3 || row === 4)) animate(chatting() ? 6 : 0);
        else tick();
      }, delay[row][index]);
    }
    tick();
  }
  reduced.addEventListener('change', () => animate(row));
  const clamp = (n, lo, hi) => Math.min(Math.max(lo, n), Math.max(lo,hi));
  // the goose stands on the taskbar; on phones the bar is only in view at the end of the page
  function ground() {
    const bar = document.querySelector('.taskbar');
    const top = bar && bar.offsetHeight ? bar.getBoundingClientRect().top : innerHeight;
    return top < innerHeight-5 ? top+3 : innerHeight-8;
  }
  function position(left, top) {
    const w = host.offsetWidth, h = host.offsetHeight;
    x = clamp(left, 8, document.documentElement.clientWidth-w-8);
    y = clamp(top, 8, ground()-h);
    host.style.left = x+'px';
    host.style.top = y+'px';
    if (!menu.hidden) {
      const below = y < menu.offsetHeight + 18;
      menu.classList.toggle('below', below);
      menu.style.left = (clamp(x+(w-menu.offsetWidth)/2, 8, innerWidth-menu.offsetWidth-8)-x)+'px';
      menu.style.top = (below ? h+4 : -menu.offsetHeight+5)+'px';
    }
  }
  function settle() {moved = true; home = x; grounded = y >= ground()-host.offsetHeight-1;}
  function resize() {
    stopWalk();
    const full = Number(script.dataset.size)||150;
    const size = clamp(innerWidth <= 620 || innerHeight < 820 ? full*.73 : full, 88, Math.min(240, innerWidth-24));
    host.style.setProperty('--size',size+'px');
    position(x === undefined || !moved ? innerWidth : x, y === undefined || grounded ? innerHeight : y);
    grounded = y >= ground()-host.offsetHeight-1;
    home = moved ? clamp(home, 8, document.documentElement.clientWidth-host.offsetWidth-8) : x;
  }
  function showMenu(open) {
    if (open) stopWalk();
    clearTimeout(hideTimer);
    menu.hidden = !open;
    goose.setAttribute('aria-expanded',String(open));
    position(x,y);
  }
  document.addEventListener('maikuro:chat', event => {
    stopWalk();
    if (!drag) animate(event.detail.open ? 6 : 0);
    if (!event.detail.open) goose.focus({preventScroll:true});
  });
  talk.onclick = () => {showMenu(false); document.dispatchEvent(new CustomEvent('maikuro:open-chat'));};
  byId('pet').onclick = () => {
    clearTimeout(petTimer);
    byId('heart')?.remove();
    const heart = document.createElement('span');
    heart.id = 'heart';
    heart.textContent = '♥';
    heart.setAttribute('aria-hidden','true');
    goose.append(heart);
    animate(3);
    petTimer = setTimeout(() => heart.remove(),1000);
  };
  goose.addEventListener('pointerenter', event => {
    if (event.pointerType === 'mouse' && !drag) showMenu(true);
  });
  host.addEventListener('pointerenter', () => clearTimeout(hideTimer));
  host.addEventListener('pointerleave', event => {
    if (event.pointerType === 'mouse' && !drag && !menu.querySelector(':focus-visible')) hideTimer = setTimeout(() => showMenu(false),250);
  });
  goose.onclick = event => {
    if (event.detail === 0) showMenu(!menu.hidden);
  };
  function startDrag(event) {
    if (drag || event.button !== 0) return;
    stopWalk();
    clearTimeout(hideTimer);
    drag = {id:event.pointerId, startX:event.clientX, startY:event.clientY, x,y, moved:false};
    event.currentTarget.setPointerCapture(event.pointerId);
  }
  function move(event) {
    if (event.pointerId !== drag?.id) return;
    const dx = event.clientX-drag.startX, dy = event.clientY-drag.startY;
    if (!drag.moved && Math.hypot(dx,dy)<5) return;
    drag.moved = true;
    if (!menu.hidden) showMenu(false);
    position(drag.x+dx,drag.y+dy);
    const next = event.movementX < 0 ? 2 : event.movementX > 0 ? 1 : row === 2 ? 2 : 1;
    if (row !== next) animate(next);
  }
  function finish(event) {
    if (event.pointerId !== drag?.id) return;
    const dragged = drag.moved;
    drag = null;
    if (dragged) {
      settle();
      showMenu(false);
      animate(chatting() ? 6 : 0);
    } else if (event.type === 'pointerup') {
      showMenu(true);
    }
  }
  host.addEventListener('mousedown', event => event.preventDefault());
  goose.onpointerdown = startDrag;
  goose.onpointermove = move;
  goose.onpointerup = goose.onpointercancel = goose.onlostpointercapture = finish;
  goose.onkeydown = event => {
    const keys = {ArrowLeft:[-15,0],ArrowRight:[15,0],ArrowUp:[0,-15],ArrowDown:[0,15]};
    const delta = keys[event.key];
    if (!delta) return;
    stopWalk();
    event.preventDefault();
    position(x+delta[0],y+delta[1]);
    settle();
  };
  document.addEventListener('pointerdown', event => {
    if (event.composedPath().includes(host)) return;
    showMenu(false);
  },true);
  root.addEventListener('focusout', () => {
    if (!root.activeElement && !drag) hideTimer = setTimeout(() => {
      if (!root.activeElement) showMenu(false);
    },150);
  });
  root.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      showMenu(false); goose.focus();
    }
  });
  const [walkMin, walkMax] = (script.dataset.walk || '8,20').split(',').map(Number);
  let walkTimer, walkFrame, home;
  const resting = () => !drag && menu.hidden && !chatting() && row === 0 && !document.hidden && !reduced.matches &&
    !goose.matches(':hover') && document.getElementById('smenu')?.hidden !== false;
  function planWalk(seconds = walkMin+Math.random()*(walkMax-walkMin)) {
    clearTimeout(walkTimer);
    walkTimer = setTimeout(walk, seconds*1000);
  }
  function stopWalk() {
    if (!walkFrame) return;
    cancelAnimationFrame(walkFrame);
    walkFrame = 0;
    if (row === 1 || row === 2) animate(0);
    planWalk();
  }
  function walk() {
    if (!resting()) return planWalk();
    // never far from the resting place: home is where the goose was last put down
    const w = host.offsetWidth, reach = Math.min(w*2, innerWidth*.35);
    const lo = Math.max(8, home-reach), hi = Math.min(document.documentElement.clientWidth-w-8, home+reach);
    const left = x-lo, right = hi-x, goLeft = Math.random()*(left+right) < left, room = goLeft ? left : right;
    if (room < 20) return planWalk();
    const target = x+(goLeft ? -1 : 1)*Math.min(room, w*(.6+Math.random()*.9));
    const speed = w*.42;
    let last = performance.now();
    animate(goLeft ? 2 : 1);
    function step(now) {
      if (drag || !menu.hidden || chatting() || document.hidden) return stopWalk();
      const next = x+(goLeft ? -1 : 1)*speed*Math.min(now-last, 100)/1000;
      last = now;
      const done = goLeft ? next <= target : next >= target;
      position(done ? target : next, grounded ? innerHeight : y);
      if (done) stopWalk();
      else walkFrame = requestAnimationFrame(step);
    }
    walkFrame = requestAnimationFrame(step);
  }
  function mount() {
    if (document.getElementById(host.id)) return;
    document.body.append(host);
    labels();
    resize();
    animate(0);
    window.addEventListener('resize',resize);
    planWalk(3+Math.random()*2);
    window.addEventListener('scroll',() => {if (grounded && !drag) position(x,innerHeight);},{passive:true});
  }
  if (document.body) mount();
  else document.addEventListener('DOMContentLoaded',mount,{once:true});
})();
