(function(){
'use strict';
var $ = function(s, r){ return (r || document).querySelector(s); }, $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
var html = document.documentElement, body = document.body, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* Photo allégée indisponible : on charge l'originale */
document.addEventListener('error', function(e){ var i = e.target; if(i.tagName === 'IMG' && /_\d+x\d+\.(jpg|png)$/.test(i.src)) i.src = i.src.replace(/_\d+x\d+\.(jpg|png)$/, ''); }, true);

var nav = $('.nav');

/* Menu mobile */
(function(){
  var b = $('.burger'), m = $('#menu');
  function set(o){ html.classList.toggle('menu-open', o); m.hidden = !o; b.setAttribute('aria-expanded', String(o)); b.setAttribute('aria-label', o ? 'Fermer le menu' : 'Ouvrir le menu'); }
  b.addEventListener('click', function(){ set(m.hidden); });
  m.addEventListener('click', function(e){ if(e.target.closest('a')) set(false); });
  addEventListener('keydown', function(e){ if(e.key === 'Escape' && !m.hidden){ set(false); b.focus(); } });
  matchMedia('(min-width:901px)').addEventListener('change', function(q){ if(q.matches) set(false); });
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

/* Au téléphone : une grande photo, puis quatre petites, sans jamais laisser de trou */
function mise(r){ var v = $$('.grille .pc', r).filter(function(c){ return !c.hidden; }), n = v.length, q = n % 5; v.forEach(function(c, i){ c.classList.toggle('grande', i % 5 === 0 && !(i >= n - q && (q === 2 || q === 4))); }); }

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
        var want = cur && co[cur] ? co[cur] : im.dataset.o; c.classList.toggle('teinte', want !== im.dataset.o); if(ok && im.getAttribute('src') !== want) im.src = want;
      });
      r.hidden = !n; tot += n; mise(r);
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
  if(sel){ var g = $('.grille'), base = $$('.pc', g); sel.addEventListener('change', function(){ var l = base.slice(); if(sel.value) l.sort(function(a, b){ return (a.dataset.prix - b.dataset.prix) * (sel.value === 'up' ? 1 : -1); }); l.forEach(function(c){ g.appendChild(c); }); mise(g.parentNode); }); }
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
  var main = $('.pdp-main img'); if(!main) return; var th = $$('.thumb'), ini = main.getAttribute('src'), iz = main.parentNode.style.getPropertyValue('--z') || 1;
  function net(i){ i.classList.toggle('net', main.parentNode.offsetWidth > 0 && i.naturalWidth / i.naturalHeight > 1.15); }
  function show(src){
    if(main.getAttribute('src') === src) return; var c = new Image(), box = main.parentNode; c.referrerPolicy = 'no-referrer'; c.alt = ''; c.className = 'pass'; $$('.pass', box).forEach(function(x){ x.remove(); });
    c.onload = c.onerror = function(){ net(c); box.append(c); setTimeout(function(){ main.src = src; box.style.setProperty('--z', src === ini ? iz : 1); main.classList.toggle('net', c.classList.contains('net')); main.decode ? main.decode().catch(function(){}).then(function(){ c.remove(); }) : c.remove(); }, reduce ? 0 : 760); }; c.src = src;
    th.forEach(function(t){ if(t.dataset.src === src){ t.setAttribute('aria-current', 'true'); } else t.removeAttribute('aria-current'); });
  }
  var x0 = null; main.parentNode.addEventListener('touchstart', function(e){ x0 = e.touches[0].clientX; }, {passive:true});
  main.parentNode.addEventListener('touchend', function(e){ if(x0 === null || !th.length) return; var d = e.changedTouches[0].clientX - x0, k = Math.max(0, th.findIndex(function(t){ return t.hasAttribute('aria-current'); })); x0 = null; if(Math.abs(d) > 40) show(th[(k + (d < 0 ? 1 : -1) + th.length) % th.length].dataset.src); });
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

/* Rideau de velours : dessiné par la carte graphique, avec un repli en dégradé */
function rideau(cv){
  var F = 'precision highp float;uniform vec2 r;uniform float o,t;void main(){vec2 p=gl_FragCoord.xy/r;float d=step(.5,p.x),s=mix(p.x,1.-p.x,d),y=p.y,m=sin(min(o,1.)*3.1416);'
    + 'float w=.505*(1.-o)+m*.13*pow(1.-y,1.6)-m*.05*y+m*.012*sin(y*7.+t*2.4+d);if(o<=0.)w=.51;'
    + 'if(s>w){float k=o>0.?.5*exp(-(s-w)*34.):0.;gl_FragColor=vec4(0.,0.,0.,k*step(.001,w));return;}'
    + 'float u=s/max(w,.02),n=clamp(r.x/r.y*5.5,3.5,10.),h=u*n*6.2832+.5*sin(y*2.6+t*.55+d*2.)+.35*sin(u*9.+t*.4)+d*1.7;'
    + 'float a=.5+.5*sin(h),b=.5+.5*sin(h*2.37+1.3+y*.8),q=pow(a,1.7)*.82+b*.18;'
    + 'vec3 c=mix(vec3(.055,.006,.018),vec3(.4,.035,.1),q);c+=vec3(.36,.1,.14)*pow(a,11.)*.42;'
    + 'float l=1.-smoothstep(0.,.95,distance(vec2(p.x,p.y*.8),vec2(.5,.62)));c*=.42+.95*l;'
    + 'c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)*.028;'
    + 'float e=(w-s)*r.x/r.y;if(e<.011*smoothstep(0.,.05,o)){float g=.55+.45*sin(y*r.y*.16+e*260.);c=mix(vec3(.34,.17,.06),vec3(.93,.72,.42),g)*(.55+.6*l);}'
    + 'gl_FragColor=vec4(c,1.);}';
  var gl = cv.getContext('webgl', {alpha:true, premultipliedAlpha:true, antialias:false}), U = {}, o = 0, t0 = performance.now(), run = false, x2;
  function sh(ty, src){ var x = gl.createShader(ty); gl.shaderSource(x, src); gl.compileShader(x); return x; }
  if(gl){
    var P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}')); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, F)); gl.linkProgram(P);
    if(gl.getProgramParameter(P, gl.LINK_STATUS)){ gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(P, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(P, 'a'), 2, gl.FLOAT, false, 0, 0); ['r','o','t'].forEach(function(k){ U[k] = gl.getUniformLocation(P, k); }); }
    else gl = null;
  }
  if(!gl) x2 = cv.getContext('2d');
  function size(){ var d = Math.min(devicePixelRatio || 1, 1.5), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } }
  function draw(){
    size(); var W = cv.width, H = cv.height; if(!W) return;
    if(gl){ gl.viewport(0, 0, W, H); gl.uniform2f(U.r, W, H); gl.uniform1f(U.o, o); gl.uniform1f(U.t, reduce ? 0 : (performance.now() - t0) / 1000); gl.drawArrays(gl.TRIANGLES, 0, 3); return; }
    if(!x2) return; x2.clearRect(0, 0, W, H); var w = W * .505 * (1 - o), n = 7; for(var k = 0; k < n * 2; k++){ var c = k < n, a = c ? k * w / n : W - (k - n + 1) * w / n, g = x2.createLinearGradient(a, 0, a + w / n, 0); g.addColorStop(0, '#1a0308'); g.addColorStop(.5, '#7d1228'); g.addColorStop(1, '#1a0308'); x2.fillStyle = g; x2.fillRect(a, 0, w / n + 1, H); }
  }
  function loop(){ if(!run) return; draw(); requestAnimationFrame(loop); }
  return {
    set:function(v){ o = v; if(!run) draw(); },
    play:function(v){ if(v && !run){ run = true; loop(); } else if(!v) run = false; },
    vers:function(b, ms, fin){ var a = o, t = performance.now(), me = this; if(reduce) ms = 1; me.play(true); (function f(){ var p = Math.min(1, (performance.now() - t) / ms), q = p < .5 ? 4*p*p*p : 1 - Math.pow(-2*p + 2, 3) / 2; o = a + (b - a) * q; if(p < 1) requestAnimationFrame(f); else { draw(); me.play(false); if(fin) fin(); } })(); }
  };
}

/* Boudoir : 18 ans demandés une fois par visite, puis le rideau s'ouvre */
(function(){
  var g = $('#agegate'); if(!g) return;
  var R = rideau($('canvas', g)), y = $('#ag-yes'), rest = [$('.nav'), $('main'), $('.pied')], ok = g.classList.contains('vite');
  R.set(0); R.play(!reduce);
  function ouvrir(ms){ g.classList.add('out'); rest.forEach(function(x){ x.inert = false; }); html.classList.remove('verrou'); html.classList.add('ouvre'); g.style.pointerEvents = 'none'; R.vers(1.12, ms, function(){ g.hidden = true; }); }
  if(ok){ setTimeout(function(){ ouvrir(1500); }, reduce ? 0 : 150); return; }
  html.classList.add('verrou'); rest.forEach(function(x){ x.inert = true; }); y.focus({preventScroll:true});
  y.addEventListener('click', function(){ try{ sessionStorage.setItem('em-adulte', '1'); }catch(e){} setTimeout(function(){ ouvrir(2400); }, reduce ? 0 : 250); });
})();

/* En partant vers le Boudoir, le rideau se ferme sur la page */
(function(){
  if($('#agegate') || reduce) return; var f;
  document.addEventListener('click', function(e){
    var a = e.target.closest('a[href^="/boudoir/"]'); if(!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || f) return;
    e.preventDefault(); f = document.createElement('div'); f.className = 'fermeture'; f.innerHTML = '<canvas></canvas>'; body.appendChild(f);
    var R = rideau($('canvas', f)); R.set(1); R.vers(0, 900, function(){ location.href = a.href; });
  });
  addEventListener('pageshow', function(){ if(f){ f.remove(); f = null; } });
})();

/* La soie : une étoffe dessinée par la carte graphique. q < 0 : plein cadre ; de 0 à 1 : elle traverse l'écran */
function soie(cv){
  var F = 'precision highp float;uniform vec2 r;uniform float q,t;uniform vec3 a,b,c,d;'
    + 'float f(vec2 p){float s=p.x*.8+p.y*.62+.34*sin(p.y*1.9+t*.42)+.2*sin(p.x*2.6-t*.31+p.y);return sin(s*3.)*.5+sin(s*6.3+1.3+.7*sin(p.y*1.6+t*.2))*.2+sin((p.x*.45-p.y)*3.1+t*.24)*.2+d.z*exp(-dot(p-d.xy,p-d.xy)*9.)*cos(distance(p,d.xy)*13.-t*5.);}'
    + 'void main(){vec2 v=gl_FragCoord.xy/r,p=gl_FragCoord.xy/max(r.x,r.y)*2.1;p.x+=q>0.?q*.5:0.;float e=.012,h=f(p);vec3 n=normalize(vec3((h-f(p+vec2(e,0.)))/e,(h-f(p+vec2(0.,e)))/e,2.1)),l=normalize(vec3(.35,.62,.72));'
    + 'float D=max(dot(n,l),0.),s=pow(max(reflect(-l,n).z,0.),11.),z=pow(max(dot(reflect(-normalize(vec3(-.7,.1,.6)),n),vec3(0.,0.,1.)),0.),7.);vec3 k=mix(a,b,smoothstep(.12,.95,D))+c*(s*.62+z*.16);'
    + 'k+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)*.022;if(q<0.){gl_FragColor=vec4(k,1.);return;}'
    + 'float m=v.x*.32+v.y*.68,w=.045*sin(v.x*5.+t*2.2)+.02*sin(v.x*13.-t*3.),L=q*2.7-.15+w,T=q*2.7-1.55-w*.8,i=min(L-m,m-T);'
    + 'if(i<0.){gl_FragColor=vec4(0.,0.,0.,.42*exp(i*26.)*step(.001,q)*step(q,.999));return;}k*=.55+.45*smoothstep(0.,.05,i);k+=c*.5*exp(-abs(i-.012)*260.);gl_FragColor=vec4(k,1.);}';
  var gl = cv.getContext('webgl', {alpha:true, premultipliedAlpha:true, antialias:false}), U = {}, P, C = [[0,0,0],[0,0,0],[0,0,0]], q = -1, t0 = performance.now(), dg = [0, 0, 0];
  if(!gl) return null;
  function sh(ty, src){ var x = gl.createShader(ty); gl.shaderSource(x, src); gl.compileShader(x); return x; }
  P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}')); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, F)); gl.bindAttribLocation(P, 0, 'a'); gl.linkProgram(P); if(!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  ['r','q','t','a','b','c','d'].forEach(function(k){ U[k] = gl.getUniformLocation(P, k); });
  return {
    teinte:function(x){ C = x; }, couleurs:function(){ return C; }, q:function(v){ q = v; }, doigt:function(e){ var r = cv.getBoundingClientRect(), M = Math.max(r.width, r.height); dg[0] = (e.clientX - r.left) / M * 2.1; dg[1] = (r.bottom - e.clientY) / M * 2.1; dg[2] = Math.min(.5, dg[2] + .06); },
    draw:function(){ var d = Math.min(devicePixelRatio || 1, 1.25), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if(!w) return; if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); gl.uniform2f(U.r, w, h); gl.uniform1f(U.q, q); dg[2] *= .965; gl.uniform3fv(U.d, dg); gl.uniform1f(U.t, reduce ? 4 : (performance.now() - t0) / 1000 + 4); gl.uniform3fv(U.a, C[0]); gl.uniform3fv(U.b, C[1]); gl.uniform3fv(U.c, C[2]); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  };
}
/* Ombre, corps et reflet d'un satin à partir d'une couleur */
function satin(h){ var c = [1,3,5].map(function(i){ return parseInt(h.substr(i, 2), 16) / 255; }), l = c[0]*.3 + c[1]*.59 + c[2]*.11; return [c.map(function(x){ return x * x * (l > .5 ? .86 : .5); }), c.map(function(x){ return Math.min(1, x * 1.04 + .015); }), c.map(function(x){ return .3 + x * (l > .8 ? .1 : .42); })]; }
var CHAMP = [[.62,.44,.37],[.96,.86,.8],[.4,.34,.3]], VELOURS = [[.11,.01,.03],[.52,.05,.15],[.62,.28,.32]];
/* Boucle qui ne tourne que lorsque la scène est à l'écran */
function scene(el, f){ var on = false; function g(){ if(!on) return; if(!document.hidden) f(); requestAnimationFrame(g); } if(reduce){ f(); addEventListener('resize', f); return; } new IntersectionObserver(function(e){ var v = e[e.length - 1].isIntersecting; if(v && !on){ on = true; g(); } else if(!v) on = false; }).observe(el); }

/* Atelier WebGL commun : un programme, un rectangle, des réglages nommés */
function verre(cv, F){
  var gl = cv.getContext('webgl', {alpha:true, premultipliedAlpha:true, antialias:false}), P, U = {}, n = 0, fin = 1, der = 0, moy = 16; if(!gl) return null;
  function sh(ty, src){ var x = gl.createShader(ty); gl.shaderSource(x, src); gl.compileShader(x); return x; }
  P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}')); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, 'precision highp float;' + F)); gl.bindAttribLocation(P, 0, 'a'); gl.linkProgram(P);
  if(!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  function u(k){ return k in U ? U[k] : (U[k] = gl.getUniformLocation(P, k)); }
  return {
    f:function(k, v){ gl.uniform1f(u(k), v); }, v2:function(k, a, b){ gl.uniform2f(u(k), a, b); }, v3:function(k, v){ gl.uniform3fv(u(k), v); }, v4:function(k, v){ gl.uniform4fv(u(k), v); },
    image:function(k, im){ var i = n++; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function(w){ gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); }); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.uniform1i(u(k), i); },
    cadre:function(max){ var N = performance.now(), dt = N - der; der = N; if(dt < 160){ moy += (dt - moy) * .06; if(moy > 27 && fin > .5){ fin = Math.max(.5, fin * .82); moy = 16; } } var d = Math.min(devicePixelRatio || 1, max) * fin, w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if(!w) return 0; if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); gl.uniform2f(u('r'), w, h); return w; },
    peint:function(){ gl.drawArrays(gl.TRIANGLES, 0, 3); }
  };
}
var SATIN = 'float f(vec2 p){float s=p.x*.8+p.y*.62+.34*sin(p.y*1.9+t*.42)+.2*sin(p.x*2.6-t*.31+p.y);return sin(s*3.)*.5+sin(s*6.3+1.3+.7*sin(p.y*1.6+t*.2))*.2+sin((p.x*.45-p.y)*3.1+t*.24)*.2;}';

/* Ouverture : les deux photos sont imprimées sur une soie. On la touche, elle ondule ; on la tire, le jour devient nuit. */
(function(){
  var s = $('.ouv'); if(!s) return;
  var cv = $('canvas', s), b = $('.o-p', s), ij = $('.o-j img', s), ik = $('.o-n img', s), m = matchMedia('(max-width:760px)');
  var F = 'uniform vec2 r;uniform float q,t,n,s,h0,z,od;uniform sampler2D J,K;uniform vec4 jc,kc,T[7];uniform vec3 a,b,c;' + SATIN
    + 'float o(vec2 p){if(od<.5)return 0.;float k=0.;for(int i=0;i<7;i++){vec4 w=T[i];float d=distance(p,w.xy);k+=w.z*exp(-d*d*11.)*cos(d*15.-w.w*6.);}return k;}'
    + 'float h(vec2 p){return .3*sin(p.x*1.9+p.y*1.2+t*.34)+.17*sin(p.y*3.3-t*.27+p.x*1.4)+.1*sin(p.x*5.4+p.y*2.1+t*.45)+o(p);}'
    + 'vec3 ph(float w,vec2 v,vec2 g){vec3 k;float B=smoothstep(.56,.12,v.y);if(w<.5){vec2 y=vec2(v.x,v.y/(1.-h0))+g;k=texture2D(J,y*jc.xy+jc.zw).rgb;if(h0>0.)k=mix(vec3(.937,.914,.89),k,smoothstep(0.,.085,1.-v.y/(1.-h0)));k=mix(k,vec3(.985,.93,.905),.62*B);}else{k=texture2D(K,(v+g)*kc.xy+kc.zw).rgb;k=mix(k,vec3(.085,.01,.03),.84*B);}return k;}'
    + 'float w0(){return n;}void main(){vec2 v=gl_FragCoord.xy/r,p=gl_FragCoord.xy/max(r.x,r.y)*2.1;float x=s>0.?v.x:1.-v.x,m=x*.34+v.y*.66,w=.04*sin(x*5.+t*2.)+.018*sin(x*12.-t*2.7),L=z>0.?9.:q*1.78-.12+w,A=q*1.78-.7-w*.7,e=.014;vec3 l=normalize(vec3(.35,.62,.72)),k;'
    + 'if(m>A&&m<L){vec2 y=p+vec2(q*.5*s,0.);float g=f(y)+o(p)*1.6;vec3 N=normalize(vec3((g-f(y+vec2(e,0.))-o(p+vec2(e,0.))*1.6)/e,(g-f(y+vec2(0.,e))-o(p+vec2(0.,e))*1.6)/e,2.1));float d=max(dot(N,l),0.),S=pow(max(reflect(-l,N).z,0.),11.),R=pow(max(dot(reflect(-normalize(vec3(-.7,.1,.6)),N),vec3(0.,0.,1.)),0.),7.),i=min(L-m,m-A);k=mix(a,b,smoothstep(.12,.95,d))+c*(S*.62+R*.16);k*=.5+.5*smoothstep(0.,.05,i);k+=c*.55*exp(-abs(i-.011)*280.);}'
    + 'else{float g=h(p);vec2 G=vec2(h(p+vec2(e,0.))-g,h(p+vec2(0.,e))-g)/e;k=ph(m>=L?n:1.-n,v,G*.0085);vec3 N=normalize(vec3(-G*.62,1.));{float D=dot(N,l)-l.z;k*=1.+D*(D<0.?vec3(.3,.4,.42):vec3(.3));k+=vec3(1.,.93,.86)*pow(max(reflect(-l,N).z,0.),18.)*(w0()<.5?.1:.16);}if(q>0.)k*=1.-.5*exp(-(m>=L?m-L:A-m)*20.);}'
    + 'k+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)*.02;gl_FragColor=vec4(k,1.);}';
  var V = reduce ? null : verre(cv, F), nuit = false, q = 0, sens = 1, an = null, intro = true, tire = null, der = performance.now(), arr = reduce, T = [], t0 = performance.now(), tint;
  function met(x, y, z){ s.classList.toggle('n', x); s.classList.toggle('fonce', y === undefined ? x : y); body.classList.toggle('o-nuit', z === undefined ? x : z); }
  function dit(){ b.setAttribute('aria-pressed', String(arr)); b.setAttribute('aria-label', arr ? 'Reprendre l’animation' : 'Arrêter l’animation'); }
  b.addEventListener('click', function(){ arr = !arr; der = performance.now() - 4200; dit(); }); if(reduce) b.hidden = true;
  requestAnimationFrame(function(){ s.classList.add('pret'); });
  if(!V){ s.classList.add('sans'); s.addEventListener('click', function(e){ if(!e.target.closest('a,button')){ nuit = !nuit; met(nuit); } }); if(!reduce) setInterval(function(){ if(!arr && scrollY < innerHeight * .5 && !document.hidden){ nuit = !nuit; met(nuit); } }, 6500); return; }
  s.classList.add('gl');
  function lit(im){ return im.complete && im.naturalWidth ? Promise.resolve(im) : new Promise(function(ok, ko){ im.addEventListener('load', function(){ ok(im); }); im.addEventListener('error', ko); }); }
  function vers(cible, ms){ an = {de:q, a:cible, t:performance.now(), ms:ms}; }
  function tourne(){ if(an || tire || intro) return; tint = nuit ? CHAMP : VELOURS; sens = 1; q = .001; vers(1, 2500); }
  function pousse(x, y, f){ var R = s.getBoundingClientRect(), M = Math.max(R.width, R.height), X = (x - R.left) / M * 2.1, Y = (R.bottom - y) / M * 2.1, d = T[0]; if(d && Math.hypot(d.x - X, d.y - Y) < .07) return; T.unshift({x:X, y:Y, f:f, t:performance.now()}); T.length = Math.min(T.length, 7); }
  s.addEventListener('pointermove', function(e){
    pousse(e.clientX, e.clientY, tire && tire.on ? .1 : .055);
    if(!tire || e.pointerId !== tire.id) return; var dx = e.clientX - tire.x, dy = e.clientY - tire.y;
    if(!tire.on){ if(Math.abs(dx) < 12 || Math.abs(dx) < Math.abs(dy)) return; tire.on = true; try{ s.setPointerCapture(e.pointerId); }catch(x){} sens = dx > 0 ? 1 : -1; tint = nuit ? CHAMP : VELOURS; s.classList.add('tire'); }
    q = Math.min(.96, Math.max(.002, dx * sens / (s.clientWidth * .8)));
  });
  s.addEventListener('touchmove', function(e){ var x = e.touches[0]; pousse(x.clientX, x.clientY, .055); }, {passive:true});
  s.addEventListener('pointerdown', function(e){ if(e.target.closest('a,button') || an || intro || e.button) return; pousse(e.clientX, e.clientY, .13); tire = {id:e.pointerId, x:e.clientX, y:e.clientY, on:false}; });
  function lache(e){ if(!tire) return; var x = tire; tire = null; s.classList.remove('tire'); der = performance.now(); if(x.on) vers(q > .26 ? 1 : 0, 1500); else if(e.type === 'pointerup') tourne(); }
  s.addEventListener('pointerup', lache); s.addEventListener('pointercancel', lache); s.addEventListener('dragstart', function(e){ e.preventDefault(); });
  function pos(im, px, py, H){ var c = s.clientWidth / H, i = im.naturalWidth / im.naturalHeight, x = c > i ? 1 : c / i, y = c > i ? i / c : 1; return [x, y, px * (1 - x), (1 - py) * (1 - y)]; }
  var pret = false, ouvert = 0; tint = CHAMP;
  Promise.all([lit(ij), lit(ik)]).then(function(){ V.image('J', ij); V.image('K', ik); pret = true; ouvert = performance.now(); q = .02; vers(1, 2300); }, function(){ s.classList.remove('gl'); s.classList.add('sans'); V = null; });
  scene(s, function(){
    if(!V) return; var N = performance.now(), H = s.clientHeight, o = []; if(!V.cadre(1.4)) return;
    if(an){ var k = Math.min(1, (N - an.t) / an.ms), g = k < .5 ? 2*k*k : 1 - Math.pow(-2*k + 2, 2) / 2; q = an.de + (an.a - an.de) * g; if(k >= 1){ var fini = an.a === 1; an = null; q = 0; der = N; if(intro) intro = false; else if(fini) nuit = !nuit; } }
    else if(!arr && !tire && pret && !intro && N - der > 5200 && scrollY < innerHeight * .4) tourne();
    if(!intro) met(q > .43 ? !nuit : nuit, q > .13 ? !nuit : nuit, q > .55 ? !nuit : nuit);
    for(var i = 0; i < 7; i++){ var w = T[i], a = w ? (N - w.t) / 1000 : 9; o.push(w ? w.x : 0, w ? w.y : 0, w ? w.f * Math.exp(-a * 1.5) : 0, a); }
    V.f('od', T.length && N - T[0].t < 3800 ? 1 : 0); V.f('t', (N - t0) / 1000 + 4); V.f('q', q); V.f('n', intro || nuit ? 1 : 0); V.f('s', sens); V.f('z', intro ? 1 : 0); V.v4('T[0]', new Float32Array(o)); V.v3('a', tint[0]); V.v3('b', tint[1]); V.v3('c', tint[2]);
    if(pret){ var h0 = m.matches ? 44 / H : 0; V.f('h0', h0); V.v4('jc', pos(ij, .5, 0, H * (1 - h0))); V.v4('kc', m.matches ? pos(ik, .81, .5, H) : pos(ik, .7, .3, H)); }
    V.peint();
  });
})();

/* Le fil d'or : un tracé passe par des points, se dessine au défilement, une aiguille au bout */
var NS = 'http://www.w3.org/2000/svg';
function sv(n, at, p){ var x = document.createElementNS(NS, n); for(var k in at) x.setAttribute(k, at[k]); if(p) p.appendChild(x); return x; }
function lisse(P){ var d = 'M' + P[0][0] + ' ' + P[0][1]; for(var i = 0; i < P.length - 1; i++){ var a = P[i - 1] || P[i], b = P[i], c = P[i + 1], e = P[i + 2] || c; d += 'C' + [b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, c[0], c[1]].map(function(v){ return v.toFixed(1); }).join(' '); } return d; }
var filN = 0;
function fil(svg, d, opt){
  opt = opt || {}; var id = 'fil' + (++filN), k = opt.k || 1, u = 5.2 * k, df = sv('defs', {}, svg), pa = sv('pattern', {id:id, width:u, height:u, patternUnits:'userSpaceOnUse', patternTransform:'rotate(38)'}, df), g = sv('g', {fill:'none', 'stroke-linecap':'round', 'stroke-linejoin':'round'}, svg), T = [];
  sv('rect', {width:u, height:u, fill:'#c6953f'}, pa); sv('rect', {width:u * .46, height:u, fill:'#fae7b0'}, pa); sv('rect', {x:u * .86, width:u * .14, height:u, fill:'#9c6c2c'}, pa);
  if(!opt.nu) T.push(sv('path', {d:d, stroke:'rgba(43,5,16,.2)', 'stroke-width':3 * k, transform:'translate(1 ' + 3.5 * k + ')'}, g));
  var R = sv('path', {d:d, stroke:'url(#' + id + ')', 'stroke-width':2.7 * k}, g); T.push(R);
  var A = sv('g', {'class':'aig'}, svg), L = R.getTotalLength(); if(opt.aiguille !== false){ var a = sv('g', {transform:'scale(' + k + ')'}, A); sv('path', {d:'M-4 0C-4-2.300 4-2.600 12-2.200L58-.3Q60 0 58 .3L12 2.200C4 2.600-4 2.300-4 0Z', fill:'#e9e2d8', stroke:'#8d7f70', 'stroke-width':.5}, a); sv('path', {d:'M1 0H9', stroke:'#7a5a2a', 'stroke-width':1.3, 'stroke-linecap':'round'}, a); }
  T.forEach(function(x){ x.setAttribute('stroke-dasharray', L + ' ' + (L + 40)); });
  function va(p){ p = Math.min(1, Math.max(0, p)); T.forEach(function(x){ x.setAttribute('stroke-dashoffset', (L + 4) * (1 - p)); }); g.style.visibility = p > .001 ? '' : 'hidden'; var bout = p > .004 && p < .996; A.style.opacity = bout ? 1 : 0; if(bout && opt.aiguille !== false){ var x = R.getPointAtLength(L * p), y = R.getPointAtLength(Math.max(0, L * p - 5)); A.setAttribute('transform', 'translate(' + x.x.toFixed(1) + ' ' + x.y.toFixed(1) + ') rotate(' + (Math.atan2(x.y - y.y, x.x - y.x) * 57.296).toFixed(1) + ')'); } }
  va(reduce ? 1 : 0); return va;
}
/* Suit le défilement avec un léger retard, seulement quand la zone est visible */
function suit(el, cible, f){ var on = false, v = -1; if(reduce){ f(1); return; } function g(){ if(!on) return; var c = cible(el.getBoundingClientRect(), innerHeight); if(v < 0){ v = c; f(v); } else if(Math.abs(c - v) > .0004){ v += (c - v) * .14; f(v); } else if(v !== c){ v = c; f(v); } requestAnimationFrame(g); } new IntersectionObserver(function(e){ var i = e[e.length - 1].isIntersecting; if(i && !on){ on = true; g(); } else if(!i) on = false; }, {rootMargin:'30% 0px'}).observe(el); }
function borne(x){ return x < 0 ? 0 : x > 1 ? 1 : x; }
/* Un tracé qui dépend de la taille de l'écran : refait quand la largeur change */
function trace(host, cl, pts, cible, opt){ var va = null, p = reduce ? 1 : 0, w0 = 0, h0 = 0, svg = sv('svg', {'class':'filor ' + cl, 'aria-hidden':'true'}, host); function fait(){ var r = host.getBoundingClientRect(); if(Math.abs(r.width - w0) < 2 && Math.abs(r.height - h0) < 2) return; w0 = r.width; h0 = r.height; svg.replaceChildren(); va = fil(svg, lisse(pts(r.width, r.height, r)), opt); va(p); } fait(); if('ResizeObserver' in window) new ResizeObserver(fait).observe(host); else addEventListener('resize', fait); if(document.fonts && document.fonts.ready) document.fonts.ready.then(function(){ setTimeout(function(){ w0 = 0; fait(); }, 60); }); suit(host, cible, function(x){ p = x; va(x); }); }

/* Le fil quitte l'ouverture, fait une boucle et souligne la question */
(function(){
  var p = $('.pan'), h = p && $('h2', p); if(!h) return;
  trace(p, 'f-pan', function(W, H, R){ var b = h.getBoundingClientRect(), g = parseFloat(getComputedStyle(h).paddingLeft), x0 = g, mo = $$('.mot', h), x1 = mo.length ? Math.max.apply(0, mo.map(function(z){ return z.offsetLeft + z.offsetWidth; })) : b.width * .6, m = W < 700, y = b.bottom - R.top + (m ? -8 : 4);
    return (m ? [[W + 30, -60], [W * .9, 4], [W * .74, 34], [W * .8, y - 78], [W * .93, y - 66], [W * .88, y - 24], [W * .78, y - 44], [W * .86, y - 74], [W * .955, y - 34], [x1 * .8, y + 13], [W * .4, y + 7], [x0 + 6, y + 14], [-40, y + 30]]
             : [[W * .84, -90], [W * .9, 10], [W * .83, 84], [W * .7, y - 70], [W * .64, y - 10], [W * .69, y + 22], [W * .725, y - 26], [W * .67, y - 62], [W * .6, y - 6], [x1 - 10, y + 14], [(x0 + x1) / 2, y + 5], [x0 + 20, y + 15], [-60, y + 34]]).map(function(q){ return [q[0] + g, q[1] + 24]; }); },
    function(r, H){ return borne((H * .86 - r.top) / (H * .8)); });
})();

/* Les pièces choisies pendent au fil : elles se balancent quand on les fait glisser */
(function(){
  var s = $('.coups'), r = s && $('.rail-p', s); if(!s) return; var c = $$('.pc', r), sag = 0, W = 0, on = false, x0 = r.scrollLeft, ang = 0, vit = 0, m = matchMedia('(max-width:760px)');
  c.forEach(function(x){ var i = document.createElement('i'); i.className = 'att'; i.setAttribute('aria-hidden', 'true'); x.prepend(i); });
  if(!reduce) s.classList.add('pend');
  trace(s, 'f-corde', function(w, h, R){ var y = r.getBoundingClientRect().top - R.top + 21; W = w; sag = m.matches ? 16 : 34; var P = [[-60, y - 40]]; for(var i = 0; i <= 8; i++){ var u = i / 8; P.push([w * u, y + sag * 4 * u * (1 - u)]); } P.push([w + 60, y - 40]); return P; }, function(b, H){ return borne((H * .95 - b.top) / (H * .55)); });
  if(reduce) return;
  function g(){ if(!on) return; if(r.scrollTop) r.scrollTop = 0; var x = r.scrollLeft, v = x - x0; x0 = x; vit += (-ang * .055 - vit * .075) + Math.max(-.7, Math.min(.7, -v * .02)); ang += vit; ang = Math.max(-8, Math.min(8, ang)); var L = r.clientWidth;
    c.forEach(function(k, i){ var a = k.offsetLeft - x, w = k.offsetWidth; if(a > L + 80 || a + w < -80) return; var u = borne((a + w / 2) / L), d = (a + w / 2) / L - .5; k.style.transform = 'translateY(' + (sag * 4 * u * (1 - u)).toFixed(1) + 'px) perspective(1100px) rotateY(' + (d * (m.matches ? -16 : -30)).toFixed(2) + 'deg) rotateZ(' + (ang * (.8 + (i % 3) * .16) + Math.sin(performance.now() / 1500 + i * 1.7) * .45).toFixed(2) + 'deg)'; }); requestAnimationFrame(g); }
  new IntersectionObserver(function(e){ var i = e[e.length - 1].isIntersecting; if(i && !on){ on = true; x0 = r.scrollLeft; g(); } else if(!i) on = false; }).observe(s);
  var y0 = scrollY; addEventListener('scroll', function(){ if(on) vit += Math.max(-.5, Math.min(.5, (scrollY - y0) * .006)); y0 = scrollY; }, {passive:true});
})();

/* La nuisette : le fil la dessine, le satin la remplit, puis elle change de couleur */
(function(){
  var s = $('.robe'); if(!s) return;
  var cv = $('canvas', s), pt = $('.patron', s), bs = $$('.s-c button', s), nom = $('.s-n', s), a = $('.bt', s), k = 0, main = false, der = performance.now(), cib, col, dl, dc, V, A = 0, rev = 0, am = 0, vent = 0, vv = 0, doigt = [0, 0, 0], t0 = performance.now(), mis = false;
  var LIGNE = 'M470-150C452-70 404-40 330-44 286-46 262-28 252 6L264 112C276 135 287 152 285 184 283 216 263 240 262 272 261 310 293 345 301 400 311 470 321 528 328 584 316 590 306 593 296 594 291 545 285 500 276 458 276 505 274 550 270 597 246 599 224 599 200 602 150 607 110 598 72 584 79 528 89 470 99 400 107 345 139 310 138 272 137 240 117 216 115 184 113 152 124 135 136 112L148 6 154 6 143 114C152 150 178 178 200 188 222 178 248 150 257 114L246 8',
    CORPS = 'M264 112C276 135 287 152 285 184 283 216 263 240 262 272 261 310 293 345 301 400 311 470 321 528 328 570 316 576 306 579 296 580 291 540 285 500 276 458 276 505 274 542 270 583 246 585 224 585 200 588 150 593 110 584 72 570 79 528 89 470 99 400 107 345 139 310 138 272 137 240 117 216 115 184 113 152 124 135 136 112 150 150 178 178 200 188 222 178 250 150 264 112Z',
    PINCES = 'M118 190C136 226 178 226 200 190 222 226 264 226 282 190', OURLET = 'M72 566C110 580 150 589 200 584 224 581 246 581 270 579', OURLET2 = 'M296 576C306 575 316 572 328 566', COL = 'M136 112C150 150 178 178 200 188 222 178 250 150 264 112';
  var trait = fil(pt, LIGNE, {k:1.05, nu:true}), pince = fil(pt, PINCES, {k:.7, nu:true, aiguille:false}); var cintre = fil(sv('svg', {'class':'cintre', viewBox:'-60 -70 520 720', 'aria-hidden':'true'}, pt.parentNode), 'M200-400C200-250 200-150 200-84 200-66 218-68 217-54 216-40 200-42 200-28 196-18 160-10 146 9M200-28C204-18 240-10 254 9', {k:.95, aiguille:false}); pt.classList.add('pret');
  /* Le patron devient une carte lue par la carte graphique : rouge = tissu, vert = volume, bleu = dentelle */
  function carte(den){
    var Z = 1.6, w = 520, h = 720, C = [0, 1, 2].map(function(){ var x = document.createElement('canvas'); x.width = w * Z; x.height = h * Z; return x; }), X = C.map(function(x){ return x.getContext('2d', {willReadFrequently:true}); });
    X.forEach(function(x){ x.setTransform(Z, 0, 0, Z, 60 * Z, 70 * Z); });
    var c = new Path2D(CORPS); X[0].fillStyle = '#fff'; X[0].fill(c); X[0].strokeStyle = '#fff'; X[0].lineWidth = 5; X[0].lineCap = 'round'; X[0].beginPath(); X[0].moveTo(150, 4); X[0].lineTo(140, 118); X[0].moveTo(250, 4); X[0].lineTo(260, 118); X[0].stroke();
    var bw = 208, bh = 288, p = document.createElement('canvas'), y = p.getContext('2d', {willReadFrequently:true}), Fl = new Float32Array(bw * bh), src; p.width = bw; p.height = bh; y.imageSmoothingQuality = 'high'; y.drawImage(C[0], 0, 0, bw, bh); src = y.getImageData(0, 0, bw, bh).data;
    function flou(n, k){ var a = new Float32Array(bw * bh), b = new Float32Array(bw * bh), i, x, z; for(i = 0; i < a.length; i++) a[i] = src[i * 4 + 3] / 255; for(var q = 0; q < 3; q++){ for(z = 0; z < bh; z++){ var m = 0; for(x = -n; x < bw; x++){ m += (x + n < bw ? a[z * bw + x + n] : 0) - (x - n - 1 >= 0 ? a[z * bw + x - n - 1] : 0); if(x >= 0) b[z * bw + x] = m / (2 * n + 1); } } for(x = 0; x < bw; x++){ m = 0; for(z = -n; z < bh; z++){ m += (z + n < bh ? b[(z + n) * bw + x] : 0) - (z - n - 1 >= 0 ? b[(z - n - 1) * bw + x] : 0); if(z >= 0) a[z * bw + x] = m / (2 * n + 1); } } } for(i = 0; i < a.length; i++) Fl[i] += a[i] * k; }
    flou(2, .2); flou(8, .55); for(var z = 0; z < bh; z++) for(var x = 0; x < bw; x++){ var ux = x / bw * w - 60, uy = z / bh * h - 70; [[161, 166, 34, .3], [239, 166, 34, .3], [200, 395, 78, .1]].forEach(function(o){ var e = ((ux - o[0]) * (ux - o[0]) + (uy - o[1]) * (uy - o[1])) / (2 * o[2] * o[2]); if(e < 9) Fl[z * bw + x] += o[3] * Math.exp(-e); }); }
    var J = y.createImageData(bw, bh); for(var i = 0; i < Fl.length; i++){ J.data[i * 4 + 3] = Math.max(0, Math.min(255, Fl[i] * 215 + Math.random() - .5)); } y.putImageData(J, 0, 0); X[1].save(); X[1].setTransform(1, 0, 0, 1, 0, 0); X[1].imageSmoothingQuality = 'high'; X[1].drawImage(p, 0, 0, w * Z, h * Z); X[1].restore();
    if(den) [[OURLET, 44, 1, .42], [OURLET2, 44, 1, .42], [COL, 30, -1, .5]].forEach(function(o){ var P = sv('path', {d:o[0]}), L = P.getTotalLength(), e = den.naturalHeight / o[1]; for(var d = 0; d < L; d += 1.1){ var u = P.getPointAtLength(d), v = P.getPointAtLength(Math.min(L, d + 1)), z = P.getPointAtLength(Math.max(0, d - 1)); X[2].save(); X[2].translate(u.x, u.y); X[2].rotate(Math.atan2(v.y - z.y, v.x - z.x)); X[2].scale(1, o[2]); X[2].drawImage(den, d * e % (den.naturalWidth - 8), 0, Math.max(1, 1.9 * e), den.naturalHeight, 0, -o[1] * o[3], 1.9, o[1]); X[2].restore(); } });
    var D = X.map(function(x){ return x.getImageData(0, 0, w * Z, h * Z).data; }), I = X[0].createImageData(w * Z, h * Z); for(i = 0; i < I.data.length; i += 4){ I.data[i] = D[0][i + 3]; I.data[i + 1] = Math.min(255, D[1][i + 3]); I.data[i + 2] = D[2][i + 3]; I.data[i + 3] = 255; } return I;
  }
  var F = 'uniform vec2 r;uniform float t,rev,am,vent;uniform vec3 a,b,c,dl,d;uniform sampler2D M;' + SATIN
    + 'float H(vec2 p){float y=1.-p.y,u=(p.x-.5)/(.13+y*.2),k=distance(p*vec2(.72,1.),d.xy*vec2(.72,1.));return (sin(u*8.+1.3*sin(y*4.2+t*.5)+t*.25)*.028+sin(u*15.-t*.35+y*3.)*.010)*smoothstep(.34,.82,y)+f(p*vec2(1.7,1.9)+vec2(0.,t*.03))*.012+d.z*.05*exp(-k*k*60.)*cos(k*38.-t*7.);}'
    + 'void main(){vec2 v=gl_FragCoord.xy/r;float y=1.-v.y,B=smoothstep(.16,1.,y);vec2 p=v;p.x+=am*B*(sin(t*.85+y*2.7)*.011+sin(t*1.9+y*6.)*.004)+vent*B*B*.09;p.x=.5+(p.x-.5)*(1.+am*B*.035*sin(t*.7+y*3.4));'
    + 'vec4 m=texture2D(M,p);float T=max(smoothstep(.3,.7,m.r),smoothstep(.22,.62,m.b)),e=.0035,E=.013,h=H(p);vec2 W=vec2(texture2D(M,p-vec2(E,0.)).g-texture2D(M,p+vec2(E,0.)).g,texture2D(M,p-vec2(0.,E*.72)).g-texture2D(M,p+vec2(0.,E*.72)).g)*.135/E;vec3 N=normalize(vec3((h-H(p+vec2(e,0.)))/e+W.x,(h-H(p+vec2(0.,e*.72)))/e+W.y,1.05)),l=normalize(vec3(-.42,.58,.7));'
    + 'float D=max(dot(N,l),0.),S=pow(max(reflect(-l,N).z,0.),13.),Q=pow(max(dot(reflect(-normalize(vec3(.8,.05,.5)),N),vec3(0.,0.,1.)),0.),8.);vec3 k=mix(a,b,smoothstep(.08,.94,D))+c*(S*.66+Q*.22);k*=.66+.34*smoothstep(.2,.75,m.g);'
    + 'vec3 z=dl*(.55+.6*D)+c*S*.12;k=mix(k,z,smoothstep(.22,.62,m.b));float g=rev*1.3-.1-y+.022*sin(v.x*15.+t*2.6)+.012*sin(v.x*31.-t*3.4),R=smoothstep(0.,.008,g);k+=vec3(1.,.8,.42)*exp(-abs(g)*150.)*step(.001,rev)*step(rev,.985)*.9;'
    + 'float A=T*R,O=texture2D(M,p+vec2(-.024,.03)).g*.36*R*(1.-A);gl_FragColor=vec4(k*A+vec3(.17,.02,.06)*O*.6,A+O*.8);}';
  function lum(h){ return parseInt(h.substr(1, 2), 16) * .3 + parseInt(h.substr(3, 2), 16) * .59 + parseInt(h.substr(5, 2), 16) * .11; }
  function va(i){ k = i; var x = bs[i], h = x.style.getPropertyValue('--c').trim(), l = document.createElement('i'), n = x.dataset.n; cib = satin(h); dc = lum(h) < 44 ? [.93, .76, .6] : [.09, .015, .035];
    bs.forEach(function(y){ y.setAttribute('aria-pressed', String(y === x)); }); s.style.setProperty('--teinte', h); s.classList.toggle('pale', lum(h) > 195); a.href = '/boutique/?couleur=' + x.dataset.k; a.textContent = 'Voir les pièces en ' + n.toLowerCase();
    l.textContent = n; nom.style.setProperty('--n', n.length); nom.replaceChildren(l); if(!reduce && l.animate) l.animate([{transform:'translateY(110%) rotate(4deg)'}, {transform:'none'}], {duration:1100, easing:'cubic-bezier(.16,1,.3,1)'}); vv += .3; der = performance.now(); if(reduce && V){ col = cib; dl = dc; image(); } }
  bs.forEach(function(x, i){ x.addEventListener('click', function(){ main = true; nom.setAttribute('aria-live', 'polite'); va(i); }); });
  nom.setAttribute('aria-live', 'off'); va(0); col = cib.map(function(x){ return x.slice(); }); dl = dc.slice();
  function image(){ if(!V || !V.cadre(1.6)) return; V.f('t', reduce ? 5 : (performance.now() - t0) / 1000 + 5); V.f('rev', rev); V.f('am', am); V.f('vent', vent); V.v3('a', col[0]); V.v3('b', col[1]); V.v3('c', col[2]); V.v3('dl', dl); V.v3('d', doigt); V.peint(); }
  function pose(P){ trait(P / .5); pince((P - .4) / .16); cintre((P - .56) / .16); rev = borne((P - .5) / .24); var o = 1 - borne((P - .6) / .16); pt.style.opacity = o; var x = P > .66; if(x !== mis){ mis = x; s.classList.toggle('mis', x); der = performance.now(); } }
  V = verre(cv, F); if(!V){ s.classList.add('plate', 'mis'); trait(1); pince(1); cintre(1); return; }
  function charge(den){ V.image('M', carte(den)); if(reduce){ am = 0; pose(1); image(); addEventListener('resize', image); } else s.classList.add('gl'); }
  var den = new Image(); den.onload = function(){ charge(den); }; den.onerror = function(){ charge(null); }; new IntersectionObserver(function(e, o){ if(e[0].isIntersecting){ o.disconnect(); den.src = '/img/maison/dentelle.webp'; } }, {rootMargin:'120% 0px'}).observe(s);
  if(reduce) return;
  suit(s, function(r, H){ return borne((H * .5 - r.top) / (r.height - H * .72)); }, pose);
  $('.r-s', s).addEventListener('pointermove', function(e){ var r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = 1 - (e.clientY - r.top) / r.height; vv += Math.max(-.12, Math.min(.12, (e.movementX || 0) * .0035)); if(x > 0 && x < 1 && y > 0 && y < 1){ doigt[0] = x; doigt[1] = y; doigt[2] = Math.min(1, doigt[2] + .16); } });
  var y0 = scrollY;
  scene(s, function(){ for(var i = 0; i < 3; i++){ for(var j = 0; j < 3; j++) col[i][j] += (cib[i][j] - col[i][j]) * .07; dl[i] += (dc[i] - dl[i]) * .07; } am += ((rev >= 1 ? 1 : 0) - am) * .03; var dy = scrollY - y0; y0 = scrollY; vv += Math.max(-.06, Math.min(.06, dy * .0012)); vv += -vent * .05 - vv * .07; vent += vv * .16; vent = Math.max(-1, Math.min(1, vent)); doigt[2] *= .955; if(rev > 0) image(); if(mis && !main && performance.now() - der > 3000) va((k + 1) % bs.length); });
})();

/* Tête des rayons */
(function(){ var h = $('.p-shop .tete'), S = h && soie($('canvas', h)); if(S){ S.teinte([[.7,.47,.43],[.97,.86,.81],[.34,.28,.26]]); h.addEventListener('pointermove', S.doigt); h.addEventListener('touchmove', function(e){ S.doigt(e.touches[0]); }, {passive:true}); scene(h, S.draw); } })();

/* La page passe du jour à la nuit, l'en-tête s'efface en descendant */
(function(){
  var z = $$('[data-h]'), y0 = scrollY, li = $$('.pan li'), m = matchMedia('(max-width:900px)'), go = false, tete = $('.tete,.alcove,.ouv');
  function f(){
    go = false; var y = scrollY, H = innerHeight;
    if(Math.abs(y - y0) > 6){ html.classList.toggle('cache', y > y0 && y > 160); y0 = y; }
    body.classList.toggle('haut', !!tete && y < tete.offsetHeight - nav.offsetHeight * 1.2 && body.matches('.home,.p-shop,.p-boudoir'));
    if(z.length){ var h = 'jour'; z.forEach(function(x){ if(x.getBoundingClientRect().top < H * .55) h = x.dataset.h; }); if(body.dataset.heure !== h) body.dataset.heure = h; }
    if(m.matches && !reduce) li.forEach(function(x, i){ var n = li[i + 1]; if(!n) return; var r = 1 - Math.min(1, Math.max(0, (n.getBoundingClientRect().top - x.getBoundingClientRect().top - 12) / x.offsetHeight)); x.style.setProperty('--r', r.toFixed(3)); });
  }
  addEventListener('scroll', function(){ if(!go){ go = true; requestAnimationFrame(f); } }, {passive:true}); f();
})();

/* Deuxième photo : au survol, ou quand la pièce arrive au milieu de l'écran du téléphone */
(function(){
  function charge(c){ var i = $('img.b', c); if(i && !i.src && i.dataset.src) i.src = i.dataset.src; return i; }
  if(matchMedia('(hover:hover)').matches){
    document.addEventListener('pointerover', function(e){ var c = e.target.closest && e.target.closest('.pc'); if(!c || c.classList.contains('vit')) return; charge(c); c.classList.add('vit'); });
    document.addEventListener('pointerout', function(e){ var c = e.target.closest && e.target.closest('.pc'); if(c && !c.contains(e.relatedTarget)) c.classList.remove('vit'); }); return;
  }
  if(reduce || !('IntersectionObserver' in window)) return; var T = new Map();
  var io = new IntersectionObserver(function(es){ es.forEach(function(en){ var c = en.target; clearTimeout(T.get(c)); if(en.isIntersecting){ var i = charge(c); if(i) T.set(c, setTimeout(function(){ if(i.complete && i.naturalWidth) c.classList.add('vit'); }, 1100)); } else c.classList.remove('vit'); }); }, {rootMargin:'-32% -20% -32% -20%', threshold:.2});
  $$('.pc').forEach(function(c){ io.observe(c); });
})();

/* Boutons : la couleur part du pointeur */
document.addEventListener('pointerover', function(e){ var a = e.target.closest && e.target.closest('.bt,.jn-l'); if(!a) return; var b = $('.cle', a) || a, r = b.getBoundingClientRect(); b.style.setProperty('--x', e.clientX - r.left + 'px'); b.style.setProperty('--y', e.clientY - r.top + 'px'); });

/* Rayons de l'accueil : le panneau s'ouvre sous le pointeur, ou tout seul */
(function(){
  var l = $$('.pan li'), ul = $('.pan ul'); if(!l.length) return; var k = 0, main = false, ici = false, m = matchMedia('(max-width:900px)');
  function va(i){ k = i; l.forEach(function(x, j){ x.classList.toggle('on', j === i); }); }
  l.forEach(function(x, i){ x.addEventListener('pointerenter', function(){ main = true; va(i); }); x.addEventListener('focusin', function(){ main = true; va(i); }); }); ul.addEventListener('pointerleave', function(){ main = false; });
  if(!reduce){ new IntersectionObserver(function(e){ ici = e[e.length - 1].isIntersecting; }, {threshold:.4}).observe(ul); setInterval(function(){ if(ici && !main && !m.matches && !document.hidden) va((k + 1) % l.length); }, 3000); }
})();

/* Pièces choisies : flèches et glisser à la souris */
(function(){
  var r = $('.rail-p'); if(!r) return; var x0, s0, d = false, mv = false;
  $$('.fl button').forEach(function(b){ b.addEventListener('click', function(){ r.scrollBy({left:b.dataset.d * r.clientWidth * .7, behavior:reduce ? 'auto' : 'smooth'}); }); });
  r.addEventListener('pointerdown', function(e){ if(e.pointerType !== 'mouse' || e.button) return; d = true; mv = false; x0 = e.clientX; s0 = r.scrollLeft; });
  addEventListener('pointermove', function(e){ if(!d) return; if(Math.abs(e.clientX - x0) > 6){ mv = true; r.classList.add('tire'); } if(mv) r.scrollLeft = s0 - (e.clientX - x0); });
  addEventListener('pointerup', function(){ d = false; setTimeout(function(){ r.classList.remove('tire'); mv = false; }, 0); });
  r.addEventListener('dragstart', function(e){ e.preventDefault(); }); r.addEventListener('click', function(e){ if(mv){ e.preventDefault(); e.stopPropagation(); } }, true);
})();

/* Le fil se noue au pied de chaque page */
(function(){
  var p = $('.p-nom'); if(!p) return; var svg = sv('svg', {'class':'noeud', viewBox:'0 0 1000 190', 'aria-hidden':'true'}); p.prepend(svg);
  var f = fil(svg, 'M-900 60C-500 150-100 20 180 96 300 128 400 92 490 84 430 12 336 2 330 58 326 108 430 104 500 84 560 62 670 4 676 58 680 112 574 108 510 86 600 96 700 130 820 96 1100 20 1500 150 1900 60', {k:1, aiguille:true}), g = fil(svg, 'M494 86C470 120 452 146 418 176', {k:1, aiguille:false}), h = fil(svg, 'M506 86C530 118 552 142 588 168', {k:1, aiguille:false});
  suit(p, function(r, H){ return borne((H * 1.02 - r.top) / (H * .62)); }, function(x){ f(x); g((x - .6) / .3); h((x - .66) / .3); });
})();

/* Lettres vivantes : elles gonflent sous le doigt, et une vague les traverse à l'arrivée */
(function(){
  if(reduce) return;
  function vie(ls, zone, base){
    if(!ls.length || ls.length > 14) return; var W = ls.map(function(){ return 400; }), C = W.slice(), on = false, P = null;
    function g(){ var bouge = false; ls.forEach(function(l, i){ if(P){ var r = l.getBoundingClientRect(), d = Math.hypot(P[0] - r.left - r.width / 2, (P[1] - r.top - r.height / 2) * .7) / Math.max(90, r.height * .85); C[i] = 400 + 480 * Math.exp(-d * d * 1.6); } else C[i] = 400; var v = W[i] + (C[i] - W[i]) * .13; if(Math.abs(v - W[i]) > .4){ W[i] = v; l.style.fontVariationSettings = '"opsz" ' + base + ',"wght" ' + v.toFixed(0); bouge = true; } }); if(bouge || P) requestAnimationFrame(g); else on = false; }
    function va(x, y){ P = [x, y]; if(!on){ on = true; requestAnimationFrame(g); } }
    zone.addEventListener('pointermove', function(e){ va(e.clientX, e.clientY); }); zone.addEventListener('touchmove', function(e){ va(e.touches[0].clientX, e.touches[0].clientY); }, {passive:true}); ['pointerleave', 'touchend', 'pointercancel'].forEach(function(n){ zone.addEventListener(n, function(){ P = null; }); });
    return function(){ var a = ls[0].getBoundingClientRect(), b = ls[ls.length - 1].getBoundingClientRect(), t = performance.now(); (function v(){ var q = (performance.now() - t) / 1500; if(q > 1){ P = null; return; } va(a.left - 120 + (b.right - a.left + 240) * q, a.top + a.height / 2); requestAnimationFrame(v); })(); };
  }
  var h = $('.p-shop .tete h1,.alcove h1');
  if(h && h.textContent.replace(/\s/g, '').length < 13){ var tx = h.textContent, ls = []; h.setAttribute('aria-label', tx); h.textContent = ''; tx.split(' ').forEach(function(m, k){ if(k) h.append(' '); var w = document.createElement('span'); w.className = 'mt'; w.setAttribute('aria-hidden', 'true'); m.split('').forEach(function(c){ var i = document.createElement('i'); i.textContent = c; w.append(i); ls.push(i); }); h.append(w); }); h.classList.add('lt'); var o = vie(ls, h.parentNode, 34); if(o) setTimeout(o, $('#agegate') ? 2600 : 700); }
  var s = $('.ouv'); if(s){ vie($$('.o-t .a i', s), s, 34); vie($$('.o-t .b i', s), s, 34); }
})();

/* À la souris : les cartes s'inclinent et le satin y passe, le tissu suit la vitesse du défilement */
(function(){
  if(reduce || !matchMedia('(hover:hover) and (pointer:fine)').matches) return; var c = null;
  document.addEventListener('pointermove', function(e){ var x = e.target.closest && e.target.closest('.pc .ph,.pn,.post img'); if(c && c !== x){ c.style.removeProperty('--rx'); c.style.removeProperty('--ry'); c.classList.remove('incline'); } c = x; if(!x) return; var r = x.getBoundingClientRect(), a = (e.clientX - r.left) / r.width, b = (e.clientY - r.top) / r.height; x.classList.add('incline'); x.style.setProperty('--ry', ((a - .5) * 11).toFixed(2) + 'deg'); x.style.setProperty('--rx', ((.5 - b) * 9).toFixed(2) + 'deg'); x.style.setProperty('--mx', (a * 100).toFixed(1) + '%'); x.style.setProperty('--my', (b * 100).toFixed(1) + '%'); }, {passive:true});
  var g = $$('main .grille'), y0 = scrollY, v = 0, on = false; g = g.filter(function(x){ return x.offsetHeight < innerHeight * 3.2; }); if(!g.length) return;
  function t(){ var d = scrollY - y0; y0 = scrollY; v += (Math.max(-1, Math.min(1, d / 90)) - v) * .14; var a = Math.abs(v) > .004; g.forEach(function(x){ x.style.transform = a ? 'skewY(' + (v * 1.5).toFixed(3) + 'deg)' : ''; }); if(a || d) requestAnimationFrame(t); else { on = false; v = 0; } }
  addEventListener('scroll', function(){ if(!on){ on = true; y0 = scrollY; requestAnimationFrame(t); } }, {passive:true});
})();

/* Garder une pièce : un fil d'or part du cœur et file jusqu'aux envies */
document.addEventListener('click', function(e){
  var b = e.target.closest('.coeur'), c = $('.envies-b'); if(!b || reduce || b.getAttribute('aria-pressed') !== 'true') return; html.classList.remove('cache');
  var a = b.getBoundingClientRect(), z = c.getBoundingClientRect(), x0 = a.left + a.width / 2, y0 = a.top + a.height / 2, x1 = z.left + z.width / 2, y1 = 38, d = Math.max(90, Math.abs(y0 - y1) * .5), svg = sv('svg', {'class':'envol', 'aria-hidden':'true'}, body), va = fil(svg, 'M' + x0 + ' ' + y0 + 'C' + (x0 - d * .7) + ' ' + (y0 - d * .3) + ' ' + (x1 - d * 1.3) + ' ' + (y1 + d * .9) + ' ' + x1 + ' ' + y1, {k:.9}), t = performance.now();
  (function g(){ var p = Math.min(1, (performance.now() - t) / 850); va(1 - Math.pow(1 - p, 2.4)); if(p < 1) requestAnimationFrame(g); else { c.classList.add('recu'); svg.style.opacity = 0; setTimeout(function(){ svg.remove(); c.classList.remove('recu'); }, 600); } })();
});

/* Fiche : à la souris, la photo s'approche comme une loupe sur la matière */
(function(){
  var m = $('.pdp-main'); if(!m || !matchMedia('(hover:hover) and (pointer:fine)').matches) return;
  m.addEventListener('pointermove', function(e){ var r = m.getBoundingClientRect(); m.style.setProperty('--lx', ((e.clientX - r.left) / r.width * 100).toFixed(1) + '%'); m.style.setProperty('--ly', ((e.clientY - r.top) / r.height * 100).toFixed(1) + '%'); }); m.addEventListener('click', function(){ m.classList.toggle('loupe'); }); m.addEventListener('pointerleave', function(){ m.classList.remove('loupe'); });
})();

/* Journal : la lecture avance point par point, comme une couture */
(function(){
  var a = $('.article'); if(!a) return; var l = document.createElement('i'); l.className = 'couture'; l.setAttribute('aria-hidden', 'true'); body.appendChild(l); var go = false;
  function f(){ go = false; var r = a.getBoundingClientRect(); l.style.setProperty('--p', borne(-r.top / Math.max(1, r.height - innerHeight * .7)).toFixed(4)); } addEventListener('scroll', function(){ if(!go){ go = true; requestAnimationFrame(f); } }, {passive:true}); f();
})();

/* Boudoir : la bougie suit le regard */
(function(){
  var a = $('.alcove'); if(!a || reduce) return; var x = .74, y = .42, X = x, Y = y, t = 0, on = false, libre = true;
  function m(cx, cy){ var r = a.getBoundingClientRect(); X = (cx - r.left) / r.width; Y = (cy - r.top) / r.height; libre = false; t = performance.now(); }
  a.addEventListener('pointermove', function(e){ m(e.clientX, e.clientY); }); a.addEventListener('touchmove', function(e){ m(e.touches[0].clientX, e.touches[0].clientY); }, {passive:true});
  scene(a, function(){ var n = performance.now(), mob = innerWidth < 761; if(!libre && n - t > 2600) libre = true; if(libre){ X = (mob ? .5 : .73) + Math.sin(n / 2600) * (mob ? .16 : .09); Y = (mob ? .36 : .42) + Math.sin(n / 1900) * .14; } x += (X - x) * .07; y += (Y - y) * .07; a.style.setProperty('--bx', (x * 100).toFixed(2) + '%'); a.style.setProperty('--by', (y * 100).toFixed(2) + '%'); a.style.setProperty('--bf', (.94 + Math.sin(n / 90) * .02 + Math.sin(n / 233) * .04).toFixed(3)); });
})();

/* Porte du Boudoir : le rideau s'écarte à mesure qu'on descend */
(function(){
  var p = $('.porte'); if(!p) return; var R = rideau($('canvas', p)), on = false, o = 0;
  if(reduce){ R.set(.72); return; }
  function f(){ if(!on) return; var b = p.getBoundingClientRect(), q = Math.min(1, Math.max(0, (-b.top + innerHeight * .25) / (p.offsetHeight - innerHeight))); o += (q * .84 - o) * .1; R.set(o); p.style.setProperty('--p', (o / .84).toFixed(3)); requestAnimationFrame(f); }
  R.set(0); new IntersectionObserver(function(e){ var v = e[0].isIntersecting; if(v && !on){ on = true; R.play(true); f(); } else if(!v){ on = false; R.play(false); } }).observe(p);
})();

/* Apparitions : titres lettre à lettre de mots, pièces dévoilées en cascade */
(function(){
  if(reduce || !('IntersectionObserver' in window)) return; html.classList.add('va');
  $$('main h1:not(.sr):not(.lt),main h2').forEach(function(h){
    if(h.closest('.prose,.gate') || h.querySelector('a,b,em')) return; var i = 0, src = h.querySelector('span') ? null : h.textContent; if(src === null) return; h.textContent = '';
    src.split(/ /).forEach(function(w, k){ if(k) h.append(' '); var a = document.createElement('span'), b = document.createElement('i'); a.className = 'mot'; b.textContent = w; b.style.setProperty('--i', i++); a.append(b); h.append(a); }); h.classList.add('ti');
  });
  var io = new IntersectionObserver(function(es){ var n = 0; es.forEach(function(en){ if(!en.isIntersecting) return; var x = en.target; if(x.classList.contains('rv')) x.style.setProperty('--i', n++ % 6); x.classList.add('vu'); io.unobserve(x); }); }, {rootMargin:'0px 0px 12% 0px'});
  $$('main .pc,.post,.promesses li,.calc,.liste>div,section>header>p,.tete p').forEach(function(x){ x.classList.add('rv'); io.observe(x); });
  $$('.ti').forEach(function(h){ io.observe(h.parentNode); });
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
      sec = sec || $(nuit ? '[data-salon]' : '[data-rayon]'); var g = sec && $('.grille', sec), mod = g && $('.pc', g); if(!mod) return;
      var a = mod.cloneNode(true), prix = Number(p.price).toFixed(2).replace('.', ',') + ' €', b = $('.coeur', a), im = $('img', a);
      a.dataset.slug = p.slug; a.dataset.prix = p.price; a.dataset.co = '{}'; a.classList.remove('contain'); $$('img.b', a).forEach(function(x){ x.remove(); }); $('.dots', a).textContent = ''; $('.ph', a).removeAttribute('style');
      $('a', a).href = '/produit/' + p.slug + '/'; im.src = p.images[0]; delete im.dataset.o; $('.t b', a).textContent = p.name; $('.prix', a).textContent = prix;
      b.dataset.slug = p.slug; b.dataset.name = p.name; b.dataset.price = prix; b.dataset.img = p.images[0]; b.setAttribute('aria-label', 'Garder ' + p.name + ' dans mes envies');
      g.insertBefore(a, g.firstChild);
    });
    filtre(); window.emDraw();
  }).catch(function(){});
})();
})();
