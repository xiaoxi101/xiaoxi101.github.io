(function () {
  // 1. Bilingual Toggle (中 / EN)
  const STORAGE_KEY = 'site_lang';
  let currentLang = localStorage.getItem(STORAGE_KEY) || 'zh';

  function applyLang(lang) {
    currentLang = lang;
    localStorage.setItem(STORAGE_KEY, lang);
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';

    document.querySelectorAll('[data-zh][data-en]').forEach((el) => {
      const val = lang === 'zh' ? el.getAttribute('data-zh') : el.getAttribute('data-en');
      if (val !== null) el.textContent = val;
    });

    const label = document.getElementById('langKeyLabel');
    if (label) {
      label.textContent = lang === 'zh' ? '中 / EN' : 'EN / 中';
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    applyLang(currentLang);

    const langBtn = document.getElementById('langToggleBtn');
    if (langBtn) {
      langBtn.addEventListener('click', () => {
        applyLang(currentLang === 'zh' ? 'en' : 'zh');
      });
    }

    initModals();
    initCopyButtons();
    initFilters();
    initBlogSearch();
    initReadingExperience();
    initHeroCanvas();
    initFooterCanvas();
  });

  // 2. Toast helper
  window.showToast = function (msg) {
    let toast = document.getElementById('siteToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'siteToast';
      toast.className = 'toast';
      document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.add('show');
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(() => toast.classList.remove('show'), 2200);
  };

  // 3. Modals (WeChat Official Account & All Works)
  function initModals() {
    document.querySelectorAll('[data-open-modal]').forEach((trigger) => {
      trigger.addEventListener('click', (e) => {
        e.preventDefault();
        const id = trigger.getAttribute('data-open-modal');
        const modal = document.getElementById(id);
        if (modal) modal.classList.add('open');
      });
    });

    document.querySelectorAll('[data-close-modal]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const modal = btn.closest('.modal-backdrop');
        if (modal) modal.classList.remove('open');
      });
    });

    document.querySelectorAll('.modal-backdrop').forEach((backdrop) => {
      backdrop.addEventListener('click', (e) => {
        if (e.target === backdrop) backdrop.classList.remove('open');
      });
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        document.querySelectorAll('.modal-backdrop.open').forEach((m) => m.classList.remove('open'));
      }
    });
  }

  // 4. Copy to Clipboard (WeChat ID + Code Blocks)
  function initCopyButtons() {
    document.querySelectorAll('[data-copy-text]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const text = btn.getAttribute('data-copy-text') || '';
        try {
          await navigator.clipboard.writeText(text);
          window.showToast(currentLang === 'zh' ? `已复制：${text}` : `Copied: ${text}`);
        } catch (_) {
          window.showToast(text);
        }
      });
    });

    document.querySelectorAll('.prose pre').forEach((pre) => {
      const btn = document.createElement('button');
      btn.className = 'code-copy-btn';
      btn.type = 'button';
      btn.textContent = 'Copy';
      btn.addEventListener('click', async () => {
        const code = pre.querySelector('code');
        const raw = code ? code.innerText : pre.innerText;
        try {
          await navigator.clipboard.writeText(raw);
          btn.textContent = 'Copied!';
          setTimeout(() => (btn.textContent = 'Copy'), 1500);
        } catch (_) {}
      });
      pre.appendChild(btn);
    });
  }

  // 5. Category Filters (Works & Blog Tags)
  function initFilters() {
    document.querySelectorAll('[data-filter-group]').forEach((bar) => {
      const targetSelector = bar.getAttribute('data-filter-group');
      const items = document.querySelectorAll(targetSelector);
      const tabs = bar.querySelectorAll('.filter-tab');

      tabs.forEach((tab) => {
        tab.addEventListener('click', () => {
          tabs.forEach((t) => t.classList.remove('active'));
          tab.classList.add('active');
          const cat = tab.getAttribute('data-filter');
          items.forEach((item) => {
            if (cat === 'all' || (item.getAttribute('data-category') || '').includes(cat)) {
              item.style.display = '';
            } else {
              item.style.display = 'none';
            }
          });
        });
      });
    });
  }

  // 6. Live Search on Blog Page
  function initBlogSearch() {
    const input = document.getElementById('blogSearchInput');
    if (!input) return;
    const cards = document.querySelectorAll('[data-post-card]');
    input.addEventListener('input', () => {
      const q = input.value.trim().toLowerCase();
      cards.forEach((card) => {
        const hay = (card.innerText || '').toLowerCase();
        card.style.display = !q || hay.includes(q) ? '' : 'none';
      });
    });
  }

  // 7. Reading Progress & Active TOC Scrollspy
  function initReadingExperience() {
    const bar = document.getElementById('readingProgress');
    const tocLinks = Array.from(document.querySelectorAll('.toc-list a'));
    const headings = tocLinks
      .map((a) => document.getElementById((a.getAttribute('href') || '').slice(1)))
      .filter(Boolean);

    if (!bar && !headings.length) return;

    function onScroll() {
      if (bar) {
        const docH = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
        bar.style.width = pct + '%';
      }
      if (headings.length) {
        let activeIdx = 0;
        headings.forEach((h, i) => {
          if (h.getBoundingClientRect().top <= 130) activeIdx = i;
        });
        tocLinks.forEach((a, i) => a.classList.toggle('active', i === activeIdx));
      }
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // 8. Hero Interactive Breeze Dot-Matrix Canvas (Fresh Sky-Teal Palette)
  function initHeroCanvas() {
    const canvas = document.getElementById('heroCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let width = 0, height = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    let mouse = { x: -9999, y: -9999 };
    let t = 0;

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      width = rect.width;
      height = rect.height;
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    window.addEventListener('resize', resize);
    canvas.parentElement.addEventListener('mousemove', (e) => {
      const rect = canvas.getBoundingClientRect();
      mouse.x = e.clientX - rect.left;
      mouse.y = e.clientY - rect.top;
    });
    canvas.parentElement.addEventListener('mouseleave', () => {
      mouse.x = -9999;
      mouse.y = -9999;
    });

    resize();

    function draw() {
      ctx.clearRect(0, 0, width, height);
      const spacing = 30;
      const cols = Math.ceil(width / spacing);
      const rows = Math.ceil(height / spacing);
      t += 0.018;

      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const bx = c * spacing + spacing * 0.5;
          const by = r * spacing + spacing * 0.5;

          const dx = bx - mouse.x;
          const dy = by - mouse.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          const influence = Math.max(0, 1 - dist / 170);

          const wave = Math.sin(c * 0.28 + t) * Math.cos(r * 0.24 + t * 0.8);
          const offsetY = wave * 2.4 - influence * 7;
          const radius = 1.25 + (wave + 1) * 0.35 + influence * 1.6;
          const alpha = 0.14 + (wave + 1) * 0.06 + influence * 0.38;

          ctx.beginPath();
          ctx.arc(bx, by + offsetY, radius, 0, Math.PI * 2);
          ctx.fillStyle = influence > 0.08
            ? `rgba(201, 100, 66, ${(alpha * 0.95).toFixed(3)})`
            : `rgba(140, 134, 120, ${(alpha * 0.72).toFixed(3)})`;
          ctx.fill();
        }
      }
      requestAnimationFrame(draw);
    }
    requestAnimationFrame(draw);
  }

  // 9. Footer Architectural Perspective Mesh Canvas
  function initFooterCanvas() {
    const canvas = document.getElementById('footerCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let dpr = Math.min(window.devicePixelRatio || 1, 2);

    function render() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const w = rect.width;
      const h = rect.height;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      ctx.strokeStyle = 'rgba(20, 20, 19, 0.055)';
      ctx.lineWidth = 1;

      const vanishX = w * 0.18;
      const vanishY = -h * 0.35;
      for (let i = -6; i <= 18; i++) {
        ctx.beginPath();
        ctx.moveTo(vanishX, vanishY);
        ctx.lineTo((w / 12) * i, h * 1.1);
        ctx.stroke();
      }
      for (let j = 1; j <= 6; j++) {
        const y = Math.pow(j / 6, 1.45) * h;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }
    }
    window.addEventListener('resize', render);
    render();
  }
})();
