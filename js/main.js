// Hok Wai Chan · portfolio interactions
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scroll-spy: marks the link whose section is in view. items = [{ el, link }], link may be null.
  // A clicked link stays marked until the reader scrolls on their own, so a short last
  // section that can't reach the top of the screen still lights up when you pick it.
  function scrollSpy(items, mark) {
    let locked = null;
    const update = () => {
      if (locked) return mark(locked);
      const line = innerHeight * 0.35;
      const atBottom = innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
      let current = null;
      for (const it of items) {
        const top = it.el.getBoundingClientRect().top;
        if (top <= line || (atBottom && top < innerHeight)) current = it;
      }
      mark(current ? current.link : null);
    };
    const unlock = () => { if (locked) { locked = null; update(); } };
    ['wheel', 'touchstart', 'keydown'].forEach((t) => addEventListener(t, unlock, { passive: true }));
    items.forEach((it) => it.link && it.link.addEventListener('click', () => { locked = it.link; mark(it.link); }));
    addEventListener('scroll', update, { passive: true });
    addEventListener('resize', update);
    update();
  }

  // ---- nav: border on scroll, mobile menu, current page ----
  const nav = document.querySelector('.nav');
  if (nav) {
    const onScroll = () => nav.classList.toggle('scrolled', scrollY > 20);
    addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    const btn = nav.querySelector('.menu-btn');
    if (btn) {
      const setOpen = (open) => {
        nav.classList.toggle('open', open);
        btn.setAttribute('aria-expanded', String(open));
        btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
        btn.innerHTML = open ? '<i class="fas fa-xmark"></i>' : '<i class="fas fa-bars"></i>';
      };
      btn.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
      nav.querySelectorAll('.nav-links a').forEach((a) => a.addEventListener('click', () => setOpen(false)));
      addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
    }

    const page = document.body.dataset.page;
    if (page && page !== 'home') nav.querySelectorAll(`[data-nav="${page}"]`).forEach((a) => a.classList.add('active'));
    if (page === 'home') {
      const links = nav.querySelectorAll('.nav-links a');
      const linkFor = { experience: '[data-nav="experience"]', work: '[data-nav="projects"]', research: '[data-nav="papers"]', contact: 'a[href$="#contact"]' };
      const items = [...document.querySelectorAll('main > section[id], header.hero')].map((el) => ({
        el, link: linkFor[el.id] ? nav.querySelector(`.nav-links ${linkFor[el.id]}`) : null,
      }));
      scrollSpy(items.filter((it) => it.link || it.el.id).map((it) => ({ el: it.el, link: it.link })), (on) => {
        links.forEach((a) => { a.classList.toggle('active', a === on); if (a === on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current'); });
      });
    }
  }

  // ---- light / dark switch (initial theme is set early by js/theme.js) ----
  const root = document.documentElement;
  const themeMeta = document.querySelector('meta[name="theme-color"]');
  const syncTheme = () => {
    const light = root.dataset.theme === 'light';
    const label = light ? 'Switch to dark theme' : 'Switch to light theme';
    document.querySelectorAll('.theme-btn').forEach((b) => {
      b.setAttribute('aria-label', label);
      b.title = label;
    });
    if (themeMeta) themeMeta.content = light ? '#f5f7f9' : '#0a0e13';
  };
  syncTheme();
  document.querySelectorAll('.theme-btn').forEach((b) => b.addEventListener('click', () => {
    const next = root.dataset.theme === 'light' ? 'dark' : 'light';
    if (!reduce) {
      root.classList.add('theme-anim');
      setTimeout(() => root.classList.remove('theme-anim'), 400);
    }
    root.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch (e) { /* storage blocked: choice lasts this page only */ }
    syncTheme();
    dispatchEvent(new Event('themechange'));
  }));

  // ---- particle network behind the hero / page header ----
  document.querySelectorAll('canvas.net').forEach((c) => {
    const ctx = c.getContext('2d');
    const host = c.parentElement;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    let w, h, pts = [], mouse = { x: -999, y: -999 }, running = true;

    function size() {
      w = c.clientWidth; h = c.clientHeight;
      c.width = w * dpr; c.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const n = Math.min(110, Math.floor((w * h) / 12000));
      pts = Array.from({ length: n }, () => ({
        x: Math.random() * w, y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35,
      }));
    }
    function draw() {
      const light = root.dataset.theme === 'light';
      const lineRgb = light ? '11,154,114' : '62,230,176';
      const dot = light ? 'rgba(15,23,32,.35)' : 'rgba(230,237,243,.55)';
      const near2 = light ? '#0a78b8' : '#4cc3ff';
      ctx.clearRect(0, 0, w, h);
      for (const p of pts) {
        if (!reduce) {
          p.x += p.vx; p.y += p.vy;
          if (p.x < 0 || p.x > w) p.vx *= -1;
          if (p.y < 0 || p.y > h) p.vy *= -1;
          const dx = p.x - mouse.x, dy = p.y - mouse.y, d = Math.hypot(dx, dy);
          if (d < 140 && d > 0) { p.x += (dx / d) * 1.2; p.y += (dy / d) * 1.2; }
        }
      }
      for (let i = 0; i < pts.length; i++) {
        for (let j = i + 1; j < pts.length; j++) {
          const a = pts[i], b = pts[j], d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d < 130) {
            ctx.strokeStyle = `rgba(${lineRgb},${(1 - d / 130) * (light ? 0.3 : 0.35)})`;
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          }
        }
      }
      for (const p of pts) {
        const near = Math.hypot(p.x - mouse.x, p.y - mouse.y) < 180;
        ctx.fillStyle = near ? near2 : dot;
        ctx.beginPath(); ctx.arc(p.x, p.y, near ? 2.4 : 1.6, 0, Math.PI * 2); ctx.fill();
      }
    }
    function loop() { if (running) draw(); requestAnimationFrame(loop); }

    addEventListener('resize', () => { size(); if (reduce) draw(); });
    addEventListener('themechange', () => { if (reduce) draw(); });
    host.addEventListener('pointermove', (e) => {
      const r = c.getBoundingClientRect();
      mouse = { x: e.clientX - r.left, y: e.clientY - r.top };
    });
    host.addEventListener('pointerleave', () => { mouse = { x: -999, y: -999 }; });
    // pause drawing while the canvas is off screen
    new IntersectionObserver(([e]) => { running = e.isIntersecting; }).observe(c);
    size();
    if (reduce) draw(); else loop();
  });

  // ---- typed lines ----
  const typed = document.getElementById('typed');
  if (typed) {
    const lines = JSON.parse(typed.dataset.lines || '[]');
    if (reduce || !lines.length) {
      typed.textContent = lines[0] || '';
    } else {
      let li = 0, ci = 0, del = false;
      (function tick() {
        const s = lines[li];
        typed.textContent = s.slice(0, ci);
        if (!del && ci < s.length) ci++;
        else if (!del) { del = true; return setTimeout(tick, 1800); }
        else if (ci > 0) ci--;
        else { del = false; li = (li + 1) % lines.length; }
        setTimeout(tick, del ? 22 : 45);
      })();
    }
  }

  // ---- count up ----
  document.querySelectorAll('[data-count]').forEach((el) => {
    const end = +el.dataset.count;
    if (reduce) { el.textContent = end; return; }
    let n = 0;
    const step = () => { n++; el.textContent = n; if (n < end) setTimeout(step, 900 / end); };
    setTimeout(step, 700);
  });

  // ---- reveal on scroll ----
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach((el) => io.observe(el));

  // ---- timeline draws as you scroll ----
  const tl = document.querySelector('.timeline');
  if (tl) {
    const fill = tl.querySelector('.fill');
    const jobs = [...tl.querySelectorAll('.job')];
    const drawTimeline = () => {
      const r = tl.getBoundingClientRect(), mid = innerHeight * 0.6;
      const p = reduce ? 1 : Math.max(0, Math.min(1, (mid - r.top) / r.height));
      fill.style.height = p * (r.height - 12) + 'px';
      jobs.forEach((j) => j.classList.toggle('lit', reduce || j.getBoundingClientRect().top < mid));
    };
    addEventListener('scroll', drawTimeline, { passive: true });
    addEventListener('resize', drawTimeline);
    drawTimeline();
  }

  // ---- spotlight that follows the pointer on cards ----
  document.querySelectorAll('.card').forEach((card) => card.addEventListener('pointermove', (e) => {
    const r = card.getBoundingClientRect();
    card.style.setProperty('--mx', e.clientX - r.left + 'px');
    card.style.setProperty('--my', e.clientY - r.top + 'px');
  }));

  // ---- project filters: show one category section, or all of them ----
  const filters = document.querySelectorAll('.filter');
  if (filters.length) {
    const cats = [...document.querySelectorAll('.cat')];
    const countIn = (key) => (key === 'all' ? cats : cats.filter((c) => c.dataset.cat === key))
      .reduce((n, c) => n + c.querySelectorAll('.card').length, 0);
    const choose = (key, scroll) => {
      filters.forEach((x) => {
        const on = x.dataset.filter === key;
        x.classList.toggle('on', on);
        x.setAttribute('aria-pressed', String(on));
      });
      cats[0].parentElement.classList.toggle('one-cat', key !== 'all');
      const strip = document.querySelector('.filters');
      const onBtn = [...filters].find((x) => x.dataset.filter === key);
      if (onBtn && strip.scrollWidth > strip.clientWidth) {
        const dx = onBtn.getBoundingClientRect().left - strip.getBoundingClientRect().left - 24;
        strip.scrollBy({ left: dx, behavior: reduce ? 'auto' : 'smooth' });
      }
      cats.forEach((c) => {
        const show = key === 'all' || c.dataset.cat === key;
        c.classList.toggle('hide', !show);
        if (!show) return;
        c.querySelectorAll('.reveal').forEach((el) => el.classList.add('in'));
        if (!reduce) c.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 400, easing: 'cubic-bezier(.2,.7,.2,1)' });
      });
      if (scroll) {
        const top = document.querySelector('.filters').getBoundingClientRect().top + scrollY - 90;
        if (scrollY > top) scrollTo({ top, behavior: reduce ? 'auto' : 'smooth' });
      }
    };
    filters.forEach((f) => {
      f.insertAdjacentHTML('beforeend', `<span class="n">${countIn(f.dataset.filter)}</span>`);
      f.addEventListener('click', () => {
        choose(f.dataset.filter, true);
        history.replaceState(null, '', f.dataset.filter === 'all' ? location.pathname : `#${f.dataset.filter}`);
      });
    });
    // projects.html#games opens with that category selected
    const fromHash = () => {
      const key = location.hash.slice(1);
      if (cats.some((c) => c.dataset.cat === key)) choose(key, false);
      else if (!key) choose('all', false);
    };
    fromHash();
    addEventListener('hashchange', fromHash);
  }


  // ---- table of contents highlights the section in view ----
  const toc = [...document.querySelectorAll('.toc a, .life-jump a')];
  if (toc.length) {
    const items = toc.map((link) => ({ el: document.querySelector(link.getAttribute('href')), link })).filter((it) => it.el);
    scrollSpy(items, (on) => toc.forEach((a) => {
      a.classList.toggle('active', a === on);
      if (a === on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    }));
  }

  // ---- travel: the ticket stub's "See all" button opens the trip's full photo list ----
  document.querySelectorAll('.tk-more[aria-controls]').forEach((btn) => {
    const list = document.getElementById(btn.getAttribute('aria-controls'));
    if (!list) return;
    btn.addEventListener('click', () => {
      list.open = !list.open;
      btn.setAttribute('aria-expanded', String(list.open));
      // the full list already holds the favourites, so hide the grid while it is open
      list.closest('.tk-wrap')?.classList.toggle('show-all', list.open);
      if (list.open) {
        const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        list.querySelector('.trip-photos').scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
      }
    });
  });

  // ---- life: the activity chips dim every tile outside the chosen group ----
  document.querySelectorAll('.act-chips').forEach((bar) => {
    const sec = bar.closest('section');
    const chips = bar.querySelectorAll('button');
    chips.forEach((b) => b.addEventListener('click', () => {
      chips.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      const f = b.dataset.f;
      sec.querySelectorAll('[data-g]').forEach((t) => t.classList.toggle('dim', f !== 'all' && t.dataset.g !== f));
    }));
  });

  // ---- screenshots open full size; click, Esc or the backdrop closes ----
  const shotImgs = document.querySelectorAll('.prose .shot img, .trip-photos img, .tk-grid img');
  if (shotImgs.length && window.HTMLDialogElement) {
    const box = document.createElement('dialog');
    box.className = 'lightbox';
    box.setAttribute('aria-label', 'Photo, full size');
    box.innerHTML = '<img alt="" /><button type="button" class="lightbox-nav prev" aria-label="Previous photo">&#8592;</button><button type="button" class="lightbox-nav next" aria-label="Next photo">&#8594;</button>';
    document.body.append(box);
    const big = box.querySelector('img');
    const prev = box.querySelector('.prev');
    const next = box.querySelector('.next');
    let group = [];
    let at = 0;
    // photos in the same trip (or the same project page) step with the arrows
    const show = (i) => {
      at = (i + group.length) % group.length;
      const img = group[at];
      big.src = img.dataset.full || img.currentSrc || img.src;
      big.alt = img.alt;
    };
    // a trip steps through its full list in date order, whichever photo was clicked (grid or list)
    const open = (img) => {
      const trip = img.closest('.tk-wrap');
      const scope = trip || img.closest('.prose') || document;
      group = [...scope.querySelectorAll(trip ? '.trip-more img' : '.prose .shot img')];
      if (!group.length) group = [img];
      const key = img.dataset.full || img.src;
      const i = group.findIndex((g) => (g.dataset.full || g.src) === key);
      if (i < 0) group = [img];
      prev.hidden = next.hidden = group.length < 2;
      show(Math.max(i, 0));
      if (!box.open) box.showModal();
    };
    box.addEventListener('click', () => box.close());
    prev.addEventListener('click', (e) => { e.stopPropagation(); show(at - 1); });
    next.addEventListener('click', (e) => { e.stopPropagation(); show(at + 1); });
    box.addEventListener('keydown', (e) => {
      if (group.length < 2) return;
      if (e.key === 'ArrowLeft') { e.preventDefault(); show(at - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); show(at + 1); }
    });
    shotImgs.forEach((img) => {
      img.tabIndex = 0;
      img.addEventListener('click', () => open(img));
      img.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(img); } });
    });
  }

  // ---- footer year ----
  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
