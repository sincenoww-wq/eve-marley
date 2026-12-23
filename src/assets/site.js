(function(){
'use strict';
var $ = function(s, r){ return (r || document).querySelector(s); }, $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
var html = document.documentElement, body = document.body, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* Photo allégée indisponible : on charge l'originale */
document.addEventListener('error', function(e){ var i = e.target; if(i.tagName === 'IMG' && /_\d+x\d+\.(jpg|png)$/.test(i.src)) i.src = i.src.replace(/_\d+x\d+\.(jpg|png)$/, ''); }, true);

/* En-tête de l'accueil */
var nav = $('.nav');
if(body.classList.contains('home')){ var onNav = function(){ nav.classList.toggle('solid', scrollY > innerHeight * .55); }; addEventListener('scroll', onNav, {passive:true}); onNav(); }

/* Menu mobile */
(function(){
  var b = $('.burger'), m = $('#menu');
  function set(o){ html.classList.toggle('menu-open', o); m.hidden = !o; b.setAttribute('aria-expanded', String(o)); b.setAttribute('aria-label', o ? 'Fermer le menu' : 'Ouvrir le menu'); }
  b.addEventListener('click', function(){ set(m.hidden); });
  m.addEventListener('click', function(e){ if(e.target.closest('a')) set(false); });
  addEventListener('keydown', function(e){ if(e.key === 'Escape' && !m.hidden){ set(false); b.focus(); } });
  matchMedia('(min-width:901px)').addEventListener('change', function(q){ if(q.matches) set(false); });
})();

/* Le seuil : la limite jour / nuit suit la souris */
(function(){
  var s = $('.seuil'); if(!s || reduce || !matchMedia('(hover:hover)').matches) return;
  s.addEventListener('animationend', function(e){ if(e.target === s) s.style.animation = 'none'; });
  s.addEventListener('pointermove', function(e){ s.style.setProperty('--s', (60 - e.clientX / innerWidth * 20).toFixed(1) + '%'); });
  s.addEventListener('pointerleave', function(){ s.style.setProperty('--s', '50%'); });
})();

/* Mes envies : gardées dans le navigateur */
(function(){
  var K = 'em-envies', dlg = $('.envies'), ul = $('.env-l'), L = [];
  try{ L = JSON.parse(localStorage.getItem(K)) || []; }catch(e){}
  function draw(){
    try{ localStorage.setItem(K, JSON.stringify(L)); }catch(e){}
    var n = $('.envies-b .n'); n.textContent = L.length; n.hidden = !L.length; $('.env-v').hidden = !!L.length;
    $('.envies-b').setAttribute('aria-label', 'Mes envies, ' + L.length + (L.length > 1 ? ' pièces' : ' pièce'));
    $$('.coeur').forEach(function(b){ var on = L.some(function(x){ return x.slug === b.dataset.slug; }); b.setAttribute('aria-pressed', String(on)); var t = $('span', b); if(t) t.textContent = on ? 'Dans mes envies' : 'Garder dans mes envies'; });
    ul.textContent = '';
    L.forEach(function(x){
      var li = document.createElement('li'), im = new Image(), a = document.createElement('a'), b = document.createElement('b'), r = document.createElement('button');
      im.referrerPolicy = 'no-referrer'; im.src = x.img; im.alt = ''; a.href = '/produit/' + encodeURIComponent(x.slug) + '/'; b.textContent = x.name; a.append(b, x.price);
      r.type = 'button'; r.className = 'x'; r.textContent = '×'; r.setAttribute('aria-label', 'Retirer ' + x.name); r.onclick = function(){ L = L.filter(function(y){ return y.slug !== x.slug; }); draw(); };
      li.append(im, a, r); ul.append(li);
    });
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest('.coeur'); if(!b) return;
    var d = b.dataset, had = L.some(function(x){ return x.slug === d.slug; });
    L = L.filter(function(x){ return x.slug !== d.slug; }); if(!had) L.unshift({slug:d.slug, name:d.name, price:d.price, img:d.img}); draw();
  });
  $('.envies-b').addEventListener('click', function(){ dlg.showModal(); });
  dlg.addEventListener('click', function(e){ if(e.target === dlg || e.target.closest('.env-h .x')) dlg.close(); });
  draw(); window.emDraw = draw;
})();

/* Couleur et tri : chaque pièce s'affiche dans la couleur choisie */
var filtre = (function(){
  var bs = $$('.couleurs button'), sel = $('.tri select'), cur = '';
  function apply(){
    var tot = 0;
    $$('.rayon').forEach(function(r){
      if(!r.dataset.rayon && !r.dataset.salon) return;
      var n = 0;
      $$('.pc', r).forEach(function(c){
        if(c.hasAttribute('data-m')) return;
        var co = {}; try{ co = JSON.parse(c.dataset.co || '{}'); }catch(e){}
        var ok = !cur || cur in co, im = $('img', c); if(!im.dataset.o) im.dataset.o = im.getAttribute('src');
        c.hidden = !ok; if(ok) n++;
        var want = cur && co[cur] ? co[cur] : im.dataset.o; if(ok && im.getAttribute('src') !== want) im.src = want;
      });
      r.hidden = !n; tot += n;
    });
    bs.forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.c === cur)); });
    var res = $('.res'); if(res) res.textContent = tot + (tot > 1 ? ' pièces' : ' pièce');
    var v = $('.vide'); if(v) v.hidden = tot > 0;
  }
  if(bs.length){
    var q = new URLSearchParams(location.search).get('couleur'); if(q && bs.some(function(b){ return b.dataset.c === q; })) cur = q;
    bs.forEach(function(b){ b.addEventListener('click', function(){ cur = cur === b.dataset.c ? '' : b.dataset.c; apply(); var u = new URL(location.href); if(cur) u.searchParams.set('couleur', cur); else u.searchParams.delete('couleur'); history.replaceState(null, '', u); var ba = $('.barre'), m = ba.previousElementSibling, y = m.offsetTop + m.offsetHeight - nav.offsetHeight; if(scrollY > y) scrollTo({top:y, behavior:'instant'}); }); });
    apply();
  }
  if(sel){ var g = $('.grille'), base = $$('.pc', g); sel.addEventListener('change', function(){ var l = base.slice(); if(sel.value) l.sort(function(a, b){ return (a.dataset.prix - b.dataset.prix) * (sel.value === 'up' ? 1 : -1); }); l.forEach(function(c){ g.appendChild(c); }); }); }
  return bs.length ? apply : function(){};
})();

/* Rail du Boudoir : collection en cours */
(function(){
  var l = $$('.p-boudoir .rail a'); if(!l.length || !('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function(es){ es.forEach(function(en){ if(!en.isIntersecting) return; l.forEach(function(a){ var on = a.hash === '#' + en.target.id; if(on){ a.setAttribute('aria-current', 'true'); var p = a.parentNode; p.scrollTo({left:a.offsetLeft - p.clientWidth / 2 + a.offsetWidth / 2, behavior:'smooth'}); } else a.removeAttribute('aria-current'); }); }); }, {rootMargin:'-30% 0px -65% 0px'});
  $$('.rayon[id]').forEach(function(r){ io.observe(r); });
})();

/* La photo de la carte devient celle de la fiche */
document.addEventListener('click', function(e){ var a = e.target.closest('.pc a'); if(a && !reduce) $('img', a).style.viewTransitionName = 'piece'; });
addEventListener('pageshow', function(){ $$('.pc img').forEach(function(i){ i.style.viewTransitionName = ''; }); });

/* Fiche : photos et coloris */
(function(){
  var main = $('.pdp-main img'); if(!main) return; var th = $$('.thumb');
  function show(src){ main.classList.add('swap'); setTimeout(function(){ main.src = src; main.classList.remove('swap'); }, 160); th.forEach(function(t){ if(t.dataset.src === src) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current'); }); }
  th.forEach(function(t, i){ if(!i) t.setAttribute('aria-current', 'true'); t.addEventListener('click', function(){ show(t.dataset.src); }); });
  $$('input[name=couleur][data-img]').forEach(function(r){ r.addEventListener('change', function(){ if(r.checked) show(r.dataset.img); }); });
})();

/* Calcul de la taille : tour = dessous + 15 arrondi à 5, un bonnet tous les 2 cm à partir de 12 */
(function(){
  var d = $('#c-d'), p = $('#c-p'); if(!d) return;
  function go(){
    var a = +d.value, b = +p.value; $('#c-do').textContent = a + ' cm'; $('#c-po').textContent = b + ' cm';
    var tour = Math.round(a / 5) * 5 + 15, i = Math.floor((b - a - 12) / 2), B = 'ABCDEFG', t = $('#c-t'), s = $('#c-s');
    if(i < 0 || i > 6){ t.textContent = tour; s.textContent = i < 0 ? 'L’écart est faible : essayez un bonnet A, ou une brassière.' : 'Au-delà du G, écrivez-nous : nous vérifions les tailles avec vous.'; return; }
    t.textContent = tour + B[i]; s.textContent = i < 6 && tour > 80 ? 'Trop large dans le dos ? Essayez aussi le ' + (tour - 5) + B[i + 1] + '. En taille européenne : ' + (tour - 15) + B[i] + '.' : 'En taille européenne : ' + (tour - 15) + B[i] + '.';
  }
  d.addEventListener('input', go); p.addEventListener('input', go); go();
})();

/* Liste d'attente */
$$('form.wl').forEach(function(f){
  f.addEventListener('submit', function(e){
    e.preventDefault();
    var i = $('input', f), m = $('.msg', f.parentNode), v = i.value.trim(), ko = 'L’inscription n’a pas fonctionné. Réessayez dans un instant ou écrivez à contact@evemarly.com.';
    if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)){ m.textContent = 'Il manque quelque chose dans cette adresse. Vérifiez-la et réessayez.'; i.focus(); return; }
    m.textContent = 'Envoi…';
    fetch('/api/waitlist', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({email:v, source:location.pathname})})
      .then(function(r){ return r.json().catch(function(){ return {}; }).then(function(x){ if(r.ok){ m.textContent = 'C’est noté. Nous vous écrirons à l’ouverture.'; i.value = ''; } else m.textContent = x.error || ko; }); })
      .catch(function(){ m.textContent = ko; });
  });
});

/* Filtres du Journal */
$$('.filters button').forEach(function(b, _, all){ b.addEventListener('click', function(){ all.forEach(function(x){ x.setAttribute('aria-pressed', String(x === b)); }); $$('.posts .post').forEach(function(p){ p.hidden = b.dataset.cat !== 'all' && p.dataset.cat !== b.dataset.cat; }); }); });

/* Boudoir : porte d'âge */
(function(){
  var g = $('#agegate'), ok = false; if(!g) return;
  try{ ok = localStorage.getItem('em-18') === '1'; }catch(e){} if(ok) return;
  g.hidden = false; html.classList.add('verrou'); var y = $('#ag-yes'), rest = [$('.nav'), $('main'), $('.pied')]; rest.forEach(function(x){ x.inert = true; }); y.focus();
  y.addEventListener('click', function(){ try{ localStorage.setItem('em-18', '1'); }catch(e){} g.classList.add('out'); html.classList.remove('verrou'); rest.forEach(function(x){ x.inert = false; }); setTimeout(function(){ g.hidden = true; }, reduce ? 0 : 1200); });
})();

/* Film au défilement : chargé seulement à l'approche, une image sur deux */
(function(){
  var film = $('.film'); if(!film) return;
  var cv = $('canvas', film), cx = cv.getContext('2d'), N = Math.ceil(film.dataset.frames / 2), dir = innerWidth < 760 ? film.dataset.m : film.dataset.d, F = [], sc = $$('.scene', film), cur = -1, pos = 0, on = false, started = false;
  function near(i){ for(var k = 0; k < N; k++){ if(F[i-k] && F[i-k].ok) return F[i-k]; if(F[i+k] && F[i+k].ok) return F[i+k]; } }
  function draw(i){ var f = near(i); if(!f || f === cur) return; cur = f; var w = f.naturalWidth, h = f.naturalHeight, s = Math.max(cv.width / w, cv.height / h); cx.drawImage(f, (cv.width - w*s) / 2, (cv.height - h*s) / 2, w*s, h*s); }
  function size(){ var d = Math.min(devicePixelRatio || 1, 2); cv.width = cv.clientWidth * d; cv.height = cv.clientHeight * d; cur = -1; draw(Math.round(pos)); }
  function load(){
    started = true; var o = [], seen = {}, q = 0; [8,4,2,1].forEach(function(st){ for(var i = 0; i < N; i += st) if(!seen[i]){ seen[i] = 1; o.push(i); } });
    if(reduce) o = [N - 1];
    function next(){ if(q >= o.length) return; var i = o[q++], im = new Image(); im.onload = function(){ im.ok = true; if(Math.abs(i - pos) < 9) { cur = -1; draw(Math.round(pos)); } next(); }; im.onerror = next; im.src = dir + ('00' + (i * 2 + 1)).slice(-3) + '.webp'; F[i] = im; }
    for(var k = 0; k < 6; k++) next();
  }
  function tick(){
    if(!on) return; var p = Math.min(1, Math.max(0, -film.getBoundingClientRect().top / (film.offsetHeight - innerHeight))), t = p * (N - 1);
    pos += (t - pos) * .2; if(Math.abs(t - pos) < .05) pos = t; draw(Math.round(pos));
    sc.forEach(function(s, k){ var c = (k + .5) / 3, o = 1 - Math.max(0, Math.abs(p - c) - .1) / .06; if(k === 0 && p < c) o = 1; if(k === 2 && p > c) o = 1; s.style.opacity = Math.max(0, Math.min(1, o)); });
    requestAnimationFrame(tick);
  }
  addEventListener('resize', size); size();
  if(reduce){ load(); pos = N - 1; sc[2].style.opacity = 1; return; }
  new IntersectionObserver(function(es){ var v = es[0].isIntersecting; if(v && !started) load(); if(v && !on){ on = true; tick(); } else if(!v) on = false; }, {rootMargin:'100% 0px'}).observe(film);
})();

/* Mesure d'audience maison : sans cookie, sans adresse IP conservée */
(function(){
  if(location.pathname.indexOf('/admin') === 0) return;
  var sid; try{ sid = sessionStorage.getItem('em-s'); if(!sid){ sid = Math.random().toString(36).slice(2) + Date.now().toString(36); sessionStorage.setItem('em-s', sid); } }catch(e){ sid = Math.random().toString(36).slice(2) + Date.now().toString(36); }
  function send(t){
    var d = JSON.stringify({t:t, s:sid, p:location.pathname, r:t === 'pv' ? document.referrer : ''});
    try{ if(navigator.sendBeacon){ navigator.sendBeacon('/api/t', d); return; } }catch(e){}
    try{ fetch('/api/t', {method:'POST', body:d, keepalive:true}); }catch(e){}
  }
  send('pv');
  setInterval(function(){ if(document.visibilityState === 'visible') send('hb'); }, 20000);
})();

/* Catalogue dynamique : suit ce qui est masqué, réaffiché ou ajouté dans l'administration */
(function(){
  if(!$('.pc')) return;
  fetch('/api/catalog').then(function(r){ return r.json(); }).then(function(c){
    var H = c.hidden || [];
    $$('.pc').forEach(function(a){ if(H.indexOf(a.dataset.slug) > -1) a.remove(); else if(a.hasAttribute('data-m')){ a.removeAttribute('data-m'); a.hidden = false; } });
    (c.added || []).slice().reverse().forEach(function(p){
      if(H.indexOf(p.slug) > -1) return;
      var nuit = p.cat === 'Le Boudoir' || p.cat === 'Porte-jarretelles', sec;
      if(nuit) sec = p.cat === 'Porte-jarretelles' ? $('[data-salon=Jarretelles]') : $$('[data-salon]').filter(function(s){ return s.dataset.salon === 'Dentelle nue'; })[0]; else sec = $$('[data-rayon]').filter(function(s){ return s.dataset.rayon === p.cat; })[0];
      var g = sec && $('.grille', sec), mod = g && $('.pc', g); if(!mod) return;
      var a = mod.cloneNode(true), prix = Number(p.price).toFixed(2).replace('.', ',') + ' €', b = $('.coeur', a), im = $('img', a);
      a.dataset.slug = p.slug; a.dataset.prix = p.price; a.dataset.co = '{}'; a.classList.remove('contain'); $('.dots', a).textContent = ''; $('.ph', a).removeAttribute('style');
      $('a', a).href = '/produit/' + p.slug + '/'; im.src = p.images[0]; delete im.dataset.o; $('.t b', a).textContent = p.name; $('.prix', a).textContent = prix;
      b.dataset.slug = p.slug; b.dataset.name = p.name; b.dataset.price = prix; b.dataset.img = p.images[0]; b.setAttribute('aria-label', 'Garder ' + p.name + ' dans mes envies');
      g.insertBefore(a, g.firstChild);
    });
    filtre(); window.emDraw();
  }).catch(function(){});
})();
})();
