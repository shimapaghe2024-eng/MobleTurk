/* مبل ترک — رفتار سمت کاربر (بدون وابستگی) */
(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const faD = s => String(s).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
  const faNum = n => Number(n).toLocaleString('fa-IR');
  const csrf = () => { const i = $('[name=csrfmiddlewaretoken]'); return i ? i.value : ''; };
  const T = window.TS || { urls: {}, auth: false };

  /* ───── Toast ───── */
  function toast(msg, type) {
    const box = $('#toasts'); if (!box) return;
    const t = document.createElement('div');
    t.className = 'toast ' + (type || 'ok'); t.textContent = msg; box.appendChild(t);
    requestAnimationFrame(() => t.classList.add('show'));
    setTimeout(() => { t.classList.remove('show'); setTimeout(() => t.remove(), 300); }, 3200);
  }
  window.toast = toast;
  $$('.django-msg').forEach(el => toast(el.textContent.trim(), el.dataset.type));

  /* ───── POST helper ───── */
  async function post(url, data) {
    const body = data instanceof FormData ? data : new URLSearchParams(data || {});
    const r = await fetch(url, { method: 'POST', body, credentials: 'same-origin',
      headers: { 'X-CSRFToken': csrf(), 'X-Requested-With': 'XMLHttpRequest' } });
    let j = {}; try { j = await r.json(); } catch (e) { j = { ok: false, message: 'خطای ارتباط با سرور' }; }
    j._status = r.status; return j;
  }

  /* ───── Badges ───── */
  function setBadges(j) {
    if (j.cart_count === undefined) return;
    [['hdCart', j.cart_count], ['bnCart', j.cart_count], ['hdWish', j.wish_count], ['bnWish', j.wish_count]].forEach(([id, n]) => {
      const el = document.getElementById(id); if (!el) return;
      el.textContent = faD(n); el.style.display = n ? 'grid' : 'none';
    });
  }

  /* ───── Modal ───── */
  const openModal = id => { const m = document.getElementById(id); if (m) m.classList.add('open'); };
  const closeModals = () => $$('.modal-overlay.open').forEach(m => m.classList.remove('open'));
  document.addEventListener('click', e => {
    if (e.target.matches('.modal-overlay')) closeModals();
    if (e.target.closest('[data-close-modal]')) closeModals();
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeModals(); closeDrawer(); } });

  /* ───── Drawer ───── */
  function openDrawer() { $('#drawer').classList.add('open'); $('#drawerOverlay').classList.add('open'); }
  function closeDrawer() { const d = $('#drawer'); if (d) { d.classList.remove('open'); $('#drawerOverlay').classList.remove('open'); } }
  $$('[data-open-drawer]').forEach(b => b.addEventListener('click', openDrawer));
  $$('[data-close-drawer]').forEach(b => b.addEventListener('click', closeDrawer));
  const ov = $('#drawerOverlay'); if (ov) ov.addEventListener('click', closeDrawer);
  $$('[data-acc]').forEach(b => b.addEventListener('click', () => b.parentElement.classList.toggle('open')));

  /* ───── Mega menu ───── */
  const mega = $('#megaMenu'), megaBtn = $('#megaBtn'), navbar = $('#navbar');
  if (mega && megaBtn) {
    megaBtn.addEventListener('click', () => mega.classList.toggle('open'));
    megaBtn.addEventListener('mouseenter', () => mega.classList.add('open'));
    navbar.addEventListener('mouseleave', () => mega.classList.remove('open'));
    $$('.mega-cat').forEach(c => c.addEventListener('mouseenter', () => {
      $$('.mega-cat').forEach(x => x.classList.toggle('active', x === c));
      $$('.mega-pane').forEach(p => p.classList.toggle('on', p.dataset.cat === c.dataset.cat));
    }));
  }

  /* ───── Header scroll / goTop ───── */
  const hdr = $('#siteHeader'), goTop = $('#goTop');
  window.addEventListener('scroll', () => {
    hdr.classList.toggle('scrolled', scrollY > 10);
    goTop.classList.toggle('show', scrollY > 420);
  }, { passive: true });
  goTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  /* ───── Auth ───── */
  function switchAuth(mode) {
    $$('#authTabs button').forEach(b => b.classList.toggle('active', b.dataset.mode === mode));
    const l = $('#formLogin'), r = $('#formRegister');
    if (l) l.hidden = mode !== 'login'; if (r) r.hidden = mode !== 'register';
  }
  function openAuth(mode) { if (!$('#authModal')) return; switchAuth(mode || 'login'); closeDrawer(); openModal('authModal'); }
  $$('[data-open-auth]').forEach(b => b.addEventListener('click', e => { e.preventDefault(); openAuth(b.dataset.openAuth); }));
  $$('[data-switch-auth]').forEach(a => a.addEventListener('click', () => switchAuth(a.dataset.switchAuth)));
  $$('#authTabs button').forEach(b => b.addEventListener('click', () => switchAuth(b.dataset.mode)));
  $$('[data-ajax-auth]').forEach(form => form.addEventListener('submit', async e => {
    e.preventDefault();
    $$('.err', form).forEach(x => x.textContent = '');
    const j = await post(form.dataset.ajaxAuth === 'login' ? T.urls.login : T.urls.register, new FormData(form));
    if (!j.ok) {
      Object.entries(j.errors || {}).forEach(([k, v]) => { const el = $('[data-err="' + k + '"]', form); if (el) el.textContent = v; });
      return;
    }
    const next = new URLSearchParams(location.search).get('next');
    sessionStorage.setItem('ts_toast', j.message);
    location.href = next && next.startsWith('/') ? next : (location.search.includes('login=1') ? '/' : location.href.split('#')[0]);
  }));
  const pending = sessionStorage.getItem('ts_toast');
  if (pending) { sessionStorage.removeItem('ts_toast'); toast(pending); }
  if (new URLSearchParams(location.search).get('login') === '1') openAuth('login');

  /* ───── Search suggestions ───── */
  $$('.searchInput').forEach(inp => {
    const box = inp.closest('.search-wrap').querySelector('.sugg'); let timer;
    inp.addEventListener('input', () => {
      clearTimeout(timer); const q = inp.value.trim();
      if (q.length < 2) { box.classList.remove('open'); return; }
      timer = setTimeout(async () => {
        const r = await fetch(T.urls.suggest + '?q=' + encodeURIComponent(q)); const j = await r.json();
        box.innerHTML = '';
        if (!j.results.length) { box.innerHTML = '<div class="sugg-empty">نتیجه‌ای پیدا نشد 🤷</div>'; }
        j.results.forEach(p => {
          const a = document.createElement('a'); a.href = p.url;
          const img = document.createElement('img'); img.src = p.image; img.alt = '';
          const d = document.createElement('div'); const b = document.createElement('b'); b.textContent = p.name;
          const s = document.createElement('span'); s.textContent = p.price + ' تومان';
          d.append(b, s); a.append(img, d); box.appendChild(a);
        });
        box.classList.add('open');
      }, 220);
    });
  });
  document.addEventListener('click', e => { if (!e.target.closest('.search-wrap')) $$('.sugg').forEach(s => s.classList.remove('open')); });

  /* ───── Slider ───── */
  const slider = $('#slider');
  if (slider) {
    const slides = $$('.slide', slider), dots = $$('.sl-dots button', slider); let cur = 0, timer;
    const show = i => { cur = (i + slides.length) % slides.length;
      slides.forEach((s, j) => s.classList.toggle('active', j === cur)); dots.forEach((d, j) => d.classList.toggle('on', j === cur)); };
    const auto = () => { clearInterval(timer); if (slides.length > 1) timer = setInterval(() => show(cur + 1), 5000); };
    $$('[data-sl]', slider).forEach(b => b.addEventListener('click', () => { show(cur + +b.dataset.sl); auto(); }));
    dots.forEach(d => d.addEventListener('click', () => { show(+d.dataset.slGo); auto(); }));
    slider.addEventListener('mouseenter', () => clearInterval(timer)); slider.addEventListener('mouseleave', auto);
    let tx = 0;
    slider.addEventListener('touchstart', e => tx = e.touches[0].clientX, { passive: true });
    slider.addEventListener('touchend', e => { const d = e.changedTouches[0].clientX - tx; if (d < -50) { show(cur + 1); auto(); } else if (d > 50) { show(cur - 1); auto(); } }, { passive: true });
    auto();
  }

  /* ───── Cart / wishlist ───── */
  document.addEventListener('click', async e => {
    const add = e.target.closest('[data-add-cart]');
    if (add) { const j = await post(T.urls.cartAdd + add.dataset.addCart + '/', { qty: 1 }); setBadges(j); toast(j.message, j.ok ? 'ok' : 'warn'); return; }
    const wish = e.target.closest('[data-wish]');
    if (wish) {
      const j = await post(T.urls.wish + wish.dataset.wish + '/'); setBadges(j); toast(j.message);
      $$('[data-wish="' + wish.dataset.wish + '"]').forEach(el => { el.classList.toggle('on', j.on); el.innerHTML = '<i class="fa-' + (j.on ? 'solid' : 'regular') + ' fa-heart"></i>'; });
      if (!j.on && location.pathname.includes('/wishlist/')) location.reload();
      return;
    }
    const act = e.target.closest('[data-cart-act]');
    if (act) { const j = await post(T.urls.cartUpdate + act.dataset.id + '/', { action: act.dataset.cartAct }); if (j.ok) location.reload(); }
  });

  /* ───── Sort select ───── */
  const sort = $('[data-sort]'); if (sort) sort.addEventListener('change', () => location.href = sort.value);

  /* ───── Product page ───── */
  const pdp = $('#pdp');
  if (pdp) {
    let qty = 1, color = ($('.clr.active') || {}).dataset ? $('.clr.active').dataset.color : '';
    $$('[data-thumb]').forEach(t => t.addEventListener('click', () => {
      $('#pdpMainImg').src = t.dataset.thumb; $$('.pdp-thumb').forEach(x => x.classList.toggle('active', x === t)); }));
    $$('.clr').forEach(c => c.addEventListener('click', () => {
      color = c.dataset.color; $('#clrName').textContent = color; $$('.clr').forEach(x => x.classList.toggle('active', x === c)); }));
    $$('[data-qty]').forEach(b => b.addEventListener('click', () => {
      qty = Math.max(1, Math.min(20, qty + +b.dataset.qty)); $('#pdpQtyVal').textContent = faD(qty); }));
    const addBtn = $('#pdpAdd');
    if (addBtn) addBtn.addEventListener('click', async () => {
      const j = await post(T.urls.cartAdd + pdp.dataset.id + '/', { qty: qty, color: color }); setBadges(j); toast(j.message, j.ok ? 'ok' : 'warn'); });
    $$('[data-tab]').forEach(b => b.addEventListener('click', () => {
      $$('.tab').forEach(x => x.classList.toggle('active', x === b));
      ['desc', 'spec', 'cmt'].forEach(k => { const el = $('#tb-' + k); if (el) el.hidden = k !== b.dataset.tab; }); }));
    if (location.hash === '#reviews') { const b = $('[data-tab="cmt"]'); if (b) b.click(); }
  }

  /* ───── Newsletter ───── */
  const news = $('#newsForm');
  if (news) news.addEventListener('submit', async e => {
    e.preventDefault(); const j = await post(T.urls.newsletter, new FormData(news));
    toast(j.message, j.ok ? 'ok' : 'warn'); if (j.ok) news.reset(); });

  /* ───── About counters ───── */
  $$('[data-count]').forEach(el => {
    const t = +el.dataset.count, suf = el.dataset.suffix || '', st = performance.now();
    (function f(n) { const k = Math.min(1, (n - st) / 1100); el.textContent = faNum(Math.round(t * k)) + suf; if (k < 1) requestAnimationFrame(f); })(st);
  });

  /* ───── Countdown (پیشنهاد شگفت‌انگیز، در صورت فعال بودن) ───── */
  const cd = $('#cdown');
  if (cd) {
    const tick = () => { const now = new Date(), end = new Date(); end.setHours(23, 59, 59, 999);
      const d = Math.max(0, end - now), p = n => String(n).padStart(2, '0');
      cd.innerHTML = '<span>' + faD(p(Math.floor(d / 3.6e6))) + '</span>:<span>' + faD(p(Math.floor(d % 3.6e6 / 6e4))) + '</span>:<span>' + faD(p(Math.floor(d % 6e4 / 1e3))) + '</span>'; };
    tick(); setInterval(tick, 1000);
  }

  /* ───── Gallery: upload / like / lightbox ───── */
  $$('[data-open-upload]').forEach(b => b.addEventListener('click', () => {
    if (!T.auth) { toast('برای ارسال عکس اول وارد حسابت شو 💚', 'warn'); openAuth('login'); return; }
    openModal('galModal'); }));
  const file = $('#guFile');
  if (file) file.addEventListener('change', () => {
    const f = file.files[0], err = $('#galForm [data-err="image"]'), pv = $('#guPreview'); err.textContent = '';
    if (!f) return;
    if (f.size > 3 * 1024 * 1024) { err.textContent = 'حجم عکس باید کمتر از ۳ مگابایت باشد'; file.value = ''; pv.style.display = 'none'; return; }
    const r = new FileReader(); r.onload = ev => { pv.src = ev.target.result; pv.style.display = 'block'; }; r.readAsDataURL(f);
  });
  const gform = $('#galForm');
  if (gform) gform.addEventListener('submit', async e => {
    e.preventDefault(); $$('.err', gform).forEach(x => x.textContent = '');
    const j = await post(T.urls.upload, new FormData(gform));
    if (j.login) { closeModals(); openAuth('login'); return; }
    if (!j.ok) { Object.entries(j.errors || {}).forEach(([k, v]) => { const el = $('[data-err="' + k + '"]', gform); if (el) el.textContent = v; }); return; }
    closeModals(); gform.reset(); $('#guPreview').style.display = 'none'; toast(j.message);
    if (j.published && location.pathname.includes('/gallery/')) setTimeout(() => location.reload(), 1200);
  });

  const cards = $$('.gcard[data-gid]');
  let lbIdx = 0;
  function updateLikeUI(card, j) {
    card.dataset.likes = j.likes; card.dataset.liked = j.on ? '1' : '0';
    const b = $('.glike', card); b.classList.toggle('on', j.on);
    b.innerHTML = '<i class="fa-' + (j.on ? 'solid' : 'regular') + ' fa-heart"></i> <em>' + faNum(j.likes) + '</em>';
  }
  async function like(card) { const j = await post(T.urls.likeBase + card.dataset.gid + '/like/'); if (j.ok) { updateLikeUI(card, j); if ($('#lightbox.open')) lbRender(); } }
  function lbRender() {
    const c = cards[lbIdx]; if (!c) return;
    $('#lbImg').src = c.dataset.img; $('#lbTitle').textContent = c.dataset.name; $('#lbMeta').textContent = c.dataset.meta;
    const on = c.dataset.liked === '1';
    $('#lbLikeBtn').innerHTML = '<i class="fa-' + (on ? 'solid' : 'regular') + ' fa-thumbs-up"></i> <span>' + faNum(c.dataset.likes) + '</span>';
  }
  cards.forEach((c, i) => {
    c.addEventListener('click', e => { if (e.target.closest('.glike')) return; lbIdx = i; lbRender(); openModal('lightbox'); });
    $('.glike', c).addEventListener('click', e => { e.stopPropagation(); like(c); });
  });
  $$('[data-lb]').forEach(b => b.addEventListener('click', () => { lbIdx = (lbIdx + +b.dataset.lb + cards.length) % cards.length; lbRender(); }));
  const lbl = $('#lbLikeBtn'); if (lbl) lbl.addEventListener('click', () => like(cards[lbIdx]));
})();
