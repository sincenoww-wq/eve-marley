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
  var F = 'precision highp float;uniform vec2 r;uniform float q,t;uniform vec3 a,b,c;'
    + 'float f(vec2 p){float s=p.x*.8+p.y*.62+.34*sin(p.y*1.9+t*.42)+.2*sin(p.x*2.6-t*.31+p.y);return sin(s*3.)*.5+sin(s*6.3+1.3+.7*sin(p.y*1.6+t*.2))*.2+sin((p.x*.45-p.y)*3.1+t*.24)*.2;}'
    + 'void main(){vec2 v=gl_FragCoord.xy/r,p=gl_FragCoord.xy/max(r.x,r.y)*2.1;p.x+=q>0.?q*.5:0.;float e=.012,h=f(p);vec3 n=normalize(vec3((h-f(p+vec2(e,0.)))/e,(h-f(p+vec2(0.,e)))/e,2.1)),l=normalize(vec3(.35,.62,.72));'
    + 'float d=max(dot(n,l),0.),s=pow(max(reflect(-l,n).z,0.),11.),z=pow(max(dot(reflect(-normalize(vec3(-.7,.1,.6)),n),vec3(0.,0.,1.)),0.),7.);vec3 k=mix(a,b,smoothstep(.12,.95,d))+c*(s*.62+z*.16);'
    + 'k+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)*.022;if(q<0.){gl_FragColor=vec4(k,1.);return;}'
    + 'float m=v.x*.32+v.y*.68,w=.045*sin(v.x*5.+t*2.2)+.02*sin(v.x*13.-t*3.),L=q*2.7-.15+w,T=q*2.7-1.55-w*.8,i=min(L-m,m-T);'
    + 'if(i<0.){gl_FragColor=vec4(0.,0.,0.,.42*exp(i*26.)*step(.001,q)*step(q,.999));return;}k*=.55+.45*smoothstep(0.,.05,i);k+=c*.5*exp(-abs(i-.012)*260.);gl_FragColor=vec4(k,1.);}';
  var gl = cv.getContext('webgl', {alpha:true, premultipliedAlpha:true, antialias:false}), U = {}, P, C = [[0,0,0],[0,0,0],[0,0,0]], q = -1, t0 = performance.now();
  if(!gl) return null;
  function sh(ty, src){ var x = gl.createShader(ty); gl.shaderSource(x, src); gl.compileShader(x); return x; }
  P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}')); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, F)); gl.bindAttribLocation(P, 0, 'a'); gl.linkProgram(P); if(!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  ['r','q','t','a','b','c'].forEach(function(k){ U[k] = gl.getUniformLocation(P, k); });
  return {
    teinte:function(x){ C = x; }, couleurs:function(){ return C; }, q:function(v){ q = v; },
    draw:function(){ var d = Math.min(devicePixelRatio || 1, 1.25), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if(!w) return; if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); gl.uniform2f(U.r, w, h); gl.uniform1f(U.q, q); gl.uniform1f(U.t, reduce ? 4 : (performance.now() - t0) / 1000 + 4); gl.uniform3fv(U.a, C[0]); gl.uniform3fv(U.b, C[1]); gl.uniform3fv(U.c, C[2]); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  };
}
/* Ombre, corps et reflet d'un satin à partir d'une couleur */
function satin(h){ var c = [1,3,5].map(function(i){ return parseInt(h.substr(i, 2), 16) / 255; }), l = c[0]*.3 + c[1]*.59 + c[2]*.11; return [c.map(function(x){ return x * x * (l > .5 ? .86 : .5); }), c.map(function(x){ return Math.min(1, x * 1.04 + .015); }), c.map(function(x){ return .3 + x * (l > .8 ? .1 : .42); })]; }
var CHAMP = [[.62,.44,.37],[.96,.86,.8],[.4,.34,.3]], VELOURS = [[.11,.01,.03],[.52,.05,.15],[.62,.28,.32]];
/* Boucle qui ne tourne que lorsque la scène est à l'écran */
function scene(el, f){ var on = false; function g(){ if(!on) return; if(!document.hidden) f(); requestAnimationFrame(g); } if(reduce){ f(); addEventListener('resize', f); return; } new IntersectionObserver(function(e){ var v = e[e.length - 1].isIntersecting; if(v && !on){ on = true; g(); } else if(!v) on = false; }).observe(el); }

/* Ouverture : la soie passe, le jour devient nuit */
(function(){
  var s = $('.ouv'); if(!s) return; var S = soie($('canvas', s)), nuit = false, deb = 0, D = 2300, but, der = performance.now(), arr = reduce, b = $('.o-p', s);
  function met(n){ nuit = n; s.classList.toggle('n', n); s.classList.toggle('fonce', n); body.classList.toggle('o-nuit', n); }
  function passe(){ if(deb) return; but = !nuit; if(!S || reduce){ met(but); der = performance.now(); return; } S.teinte(but ? VELOURS : CHAMP); deb = performance.now(); }
  function dit(){ b.setAttribute('aria-pressed', String(arr)); b.setAttribute('aria-label', arr ? 'Reprendre l’animation' : 'Arrêter l’animation'); }
  b.addEventListener('click', function(){ arr = !arr; der = performance.now() - 4200; dit(); }); if(reduce) b.hidden = true;
  s.addEventListener('click', function(e){ if(!e.target.closest('a,button')) passe(); });
  if(S && !reduce){ S.teinte(CHAMP); S.q(.5); S.draw(); but = false; deb = performance.now() - D * .5 + 250; } else if(S) $('canvas', s).hidden = true;
  if(!S) s.classList.add('sans');
  requestAnimationFrame(function(){ s.classList.add('pret'); });
  scene(s, function(){
    var n = performance.now();
    if(deb){ var q = Math.min(1, Math.max(0, (n - deb) / D)); if(q < .5 && !nuit && !but) q = .5; if(q >= .5 && nuit !== but) met(but); var fo = q < .5 && q > .22 ? but : nuit; s.classList.toggle('fonce', fo); body.classList.toggle('o-nuit', fo); S.q(q); S.draw(); if(q >= 1){ deb = 0; der = n; } }
    else if(!arr && n - der > 4600 && scrollY < innerHeight * .5) passe();
  });
})();

/* Couleurs : la même étoffe change de teinte */
(function(){
  var s = $('.soie'); if(!s) return; var S = soie($('canvas', s)), bs = $$('.s-c button', s), nom = $('.s-n', s), a = $('.bt', s), k = 0, main = false, der = performance.now(), cib;
  function va(i){ k = i; var b = bs[i], h = b.style.getPropertyValue('--c').trim(); cib = satin(h); bs.forEach(function(x){ x.setAttribute('aria-pressed', String(x === b)); }); s.classList.toggle('clair', ['blanc','nude','rose','gris'].indexOf(b.dataset.k) > -1); s.style.background = h; a.href = '/boutique/?couleur=' + b.dataset.k;
    var x = document.createElement('i'); x.textContent = b.dataset.n; nom.replaceChildren(x); if(!reduce && x.animate) x.animate([{transform:'translateY(110%) rotate(5deg)'}, {transform:'none'}], {duration:1000, easing:'cubic-bezier(.16,1,.3,1)'}); der = performance.now(); if(reduce && S){ S.teinte(cib); S.draw(); } }
  bs.forEach(function(b, i){ b.addEventListener('click', function(){ main = true; nom.setAttribute('aria-live', 'polite'); va(i); }); });
  nom.setAttribute('aria-live', 'off'); va(0); if(!S) return; S.teinte(cib.map(function(x){ return x.slice(); }));
  scene(s, function(){ var c = S.couleurs(); for(var i = 0; i < 3; i++) for(var j = 0; j < 3; j++) c[i][j] += (cib[i][j] - c[i][j]) * .05; S.draw(); if(!main && performance.now() - der > 3400) va((k + 1) % bs.length); });
})();

/* Tête des rayons */
(function(){ var h = $('.p-shop .tete'), S = h && soie($('canvas', h)); if(S){ S.teinte([[.7,.47,.43],[.97,.86,.81],[.34,.28,.26]]); scene(h, S.draw); } })();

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
  $$('main h1:not(.sr),main h2').forEach(function(h){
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
