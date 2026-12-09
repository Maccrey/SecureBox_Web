'use strict';

(function () {
  // 페이지 언어(html lang)에 맞춘 동적 문구. 언어별 페이지는 scripts/build_i18n.py가 만든다.
  const I18N = {
    ko: { menuOpen: '메뉴 열기', menuClose: '메뉴 닫기', perMonth: '1인 / 월', perMonthYear: (y) => `1인 / 월 환산 · 연 $${y}`, seats: (n) => `${n}명`, prepaid: '/ 년 선불', month: '/ 월', note: (a, n) => `${a ? '연간 선불' : '월간'} · ${n}명 기준, Team 최소 2석`, stories: (n) => `${n}개의 이야기를 보여드립니다.` },
    en: { menuOpen: 'Open menu', menuClose: 'Close menu', perMonth: 'per user / month', perMonthYear: (y) => `per user / month, billed $${y}/year`, seats: (n) => `${n} ${n === 1 ? 'person' : 'people'}`, prepaid: '/ year, prepaid', month: '/ month', note: (a, n) => `${a ? 'Yearly, prepaid' : 'Monthly'} · based on ${n} people, Team minimum 2 seats`, stories: (n) => `Showing ${n} stories.` },
    ja: { menuOpen: 'メニューを開く', menuClose: 'メニューを閉じる', perMonth: '1 人 / 月', perMonthYear: (y) => `1 人 / 月換算 · 年 $${y}`, seats: (n) => `${n} 人`, prepaid: '/ 年（前払い）', month: '/ 月', note: (a, n) => `${a ? '年払い（前払い）' : '月払い'} · ${n} 人の場合、Team は最低 2 席`, stories: (n) => `${n} 件のストーリーを表示しています。` },
    'zh-CN': { menuOpen: '打开菜单', menuClose: '关闭菜单', perMonth: '每人 / 月', perMonthYear: (y) => `每人 / 月（折算）· 年付 $${y}`, seats: (n) => `${n} 人`, prepaid: '/ 年（预付）', month: '/ 月', note: (a, n) => `${a ? '按年预付' : '按月'} · 以 ${n} 人计，Team 至少 2 席`, stories: (n) => `正在显示 ${n} 个故事。` },
    'zh-TW': { menuOpen: '開啟選單', menuClose: '關閉選單', perMonth: '每人 / 月', perMonthYear: (y) => `每人 / 月（換算）· 年繳 $${y}`, seats: (n) => `${n} 人`, prepaid: '/ 年（預付）', month: '/ 月', note: (a, n) => `${a ? '按年預付' : '按月'} · 以 ${n} 人計，Team 至少 2 席`, stories: (n) => `正在顯示 ${n} 個故事。` },
    fil: { menuOpen: 'Buksan ang menu', menuClose: 'Isara ang menu', perMonth: 'bawat user / buwan', perMonthYear: (y) => `bawat user / buwan, $${y}/taon`, seats: (n) => `${n} tao`, prepaid: '/ taon, bayad nang maaga', month: '/ buwan', note: (a, n) => `${a ? 'Taunan, bayad nang maaga' : 'Buwanan'} · batay sa ${n} tao, minimum 2 seat sa Team`, stories: (n) => `Ipinapakita ang ${n} kuwento.` },
    th: { menuOpen: 'เปิดเมนู', menuClose: 'ปิดเมนู', perMonth: 'ต่อคน / เดือน', perMonthYear: (y) => `ต่อคน / เดือน (คิดเฉลี่ย) · ปีละ $${y}`, seats: (n) => `${n} คน`, prepaid: '/ ปี (ชำระล่วงหน้า)', month: '/ เดือน', note: (a, n) => `${a ? 'รายปี ชำระล่วงหน้า' : 'รายเดือน'} · คิดจาก ${n} คน, Team ขั้นต่ำ 2 ที่นั่ง`, stories: (n) => `กำลังแสดง ${n} เรื่อง` },
    ru: { menuOpen: 'Открыть меню', menuClose: 'Закрыть меню', perMonth: 'на пользователя / мес.', perMonthYear: (y) => `на пользователя / мес., $${y} в год`, seats: (n) => `${n} чел.`, prepaid: '/ год, предоплата', month: '/ мес.', note: (a, n) => `${a ? 'Ежегодно, предоплата' : 'Помесячно'} · из расчёта на ${n} чел., в Team минимум 2 места`, stories: (n) => `Показано историй: ${n}.` },
  };
  const L = I18N[document.documentElement.lang] || I18N.ko;
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.nav-links');
  if (menuButton && nav) {
    menuButton.addEventListener('click', () => {
      const open = menuButton.getAttribute('aria-expanded') !== 'true';
      menuButton.setAttribute('aria-expanded', String(open));
      menuButton.setAttribute('aria-label', open ? L.menuClose : L.menuOpen);
      nav.classList.toggle('is-open', open);
    });
    nav.querySelectorAll('a').forEach(anchor => {
      anchor.addEventListener('click', () => {
        nav.classList.remove('is-open');
        menuButton.setAttribute('aria-expanded', 'false');
        menuButton.setAttribute('aria-label', L.menuOpen);
      });
    });
  }

  // 메뉴 항목이 한 줄에 들어가지 않는 언어·화면 폭에서는 햄버거로 접지 않고 헤더 둘째 줄로 내린다.
  const header = document.querySelector('.site-header');
  const navWrap = header && header.querySelector('.nav-wrap');
  if (header && navWrap && nav && menuButton) {
    const fitNav = () => {
      header.classList.remove('nav-two-row');
      if (window.innerWidth > 850 && navWrap.scrollWidth > navWrap.clientWidth + 1) header.classList.add('nav-two-row');
    };
    fitNav();
    window.addEventListener('resize', fitNav);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitNav);
  }

  let billing = 'monthly';
  const monthButton = document.getElementById('monthly');
  const yearButton = document.getElementById('yearly');
  const seatInput = document.getElementById('seat-count');
  const seatOutput = document.getElementById('seat-output');
  const total = document.getElementById('total-price');
  const note = document.getElementById('calc-note');

  function renderPrice() {
    const annual = billing === 'yearly';
    const seats = seatInput ? Number(seatInput.value) : 5;
    if (monthButton) {
      monthButton.classList.toggle('active', !annual);
      monthButton.setAttribute('aria-pressed', String(!annual));
    }
    if (yearButton) {
      yearButton.classList.toggle('active', annual);
      yearButton.setAttribute('aria-pressed', String(annual));
    }
    const t = document.getElementById('team-price');
    const b = document.getElementById('business-price');
    const tp = document.getElementById('team-period');
    const bp = document.getElementById('business-period');
    if (t) t.textContent = annual ? '$10' : '$12';
    if (b) b.textContent = annual ? '$20' : '$24';
    if (tp) tp.textContent = annual ? L.perMonthYear(120) : L.perMonth;
    if (bp) bp.textContent = annual ? L.perMonthYear(240) : L.perMonth;
    if (seatOutput) seatOutput.textContent = L.seats(seats);
    if (total) {
      const sum = annual ? seats * 120 : seats * 12;
      total.textContent = '$' + sum.toLocaleString('en-US');
      const small = document.createElement('small');
      small.textContent = annual ? L.prepaid : L.month;
      total.appendChild(document.createTextNode(' '));
      total.appendChild(small);
    }
    if (note) note.textContent = L.note(annual, seats);
  }
  if (monthButton) monthButton.addEventListener('click', () => { billing = 'monthly'; renderPrice(); });
  if (yearButton) yearButton.addEventListener('click', () => { billing = 'yearly'; renderPrice(); });
  if (seatInput) seatInput.addEventListener('input', renderPrice);
  renderPrice();

  // 공개 페이지 전용 사례 필터: 개인 정보 수집·외부 통신 없음.
  const filterButtons = document.querySelectorAll('[data-story-filter]');
  const storyCards = document.querySelectorAll('.comic-episode');
  const countLabel = document.getElementById('comic-result');
  filterButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const category = button.dataset.storyFilter;
      filterButtons.forEach((b) => {
        const selected = b === button;
        b.classList.toggle('is-active', selected);
        b.setAttribute('aria-pressed', String(selected));
      });
      let count = 0;
      storyCards.forEach((card) => {
        const show = category === 'all' || card.dataset.audience.split(' ').includes(category);
        card.hidden = !show;
        if (show) count += 1;
      });
      if (countLabel) countLabel.textContent = L.stories(count);
    });
  });

  // 브랜드 애니메이션은 마지막에 '닫힌 자물쇠 하나'로 명시적으로 고정한다.
  // CSS animation-fill-mode만 의존하지 않아 브라우저별 마지막 프레임 차이를 피한다.
  const brandHeaders = document.querySelectorAll('.brand-header');
  const reduceBrandMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  brandHeaders.forEach((brand) => {
    const finalGlyph = brand.querySelector('.brand-final-lock-glyph');
    if (!finalGlyph) return;
    const finishBrand = () => brand.classList.add('is-brand-final');
    if (reduceBrandMotion) {
      finishBrand();
      return;
    }
    finalGlyph.addEventListener('animationend', (event) => {
      if (event.animationName === 'brandFinalLockClean') finishBrand();
    }, { once: true });
    // animationend가 누락되는 환경에 대한 안전장치.
    const durationValue = getComputedStyle(brand).getPropertyValue('--brand-duration').trim();
    const brandDurationMs = durationValue.endsWith('ms')
      ? Number.parseFloat(durationValue)
      : Number.parseFloat(durationValue || '6.8') * 1000;
    window.setTimeout(finishBrand, brandDurationMs + 120);
  });

  // howto-guide:start (animated usage guide; all visible copy lives in the HTML so the i18n build translates it)
  // Guide picker: show only the selected guide (password guide by default).
  const guideTabs = Array.from(document.querySelectorAll('[data-guide-tab]'));
  if (guideTabs.length) {
    const panels = guideTabs.map((tab) => document.getElementById(tab.dataset.guideTab)).filter(Boolean);
    const selectGuide = (id) => {
      const target = panels.some((panel) => panel.id === id) ? id : 'guide-password';
      guideTabs.forEach((tab) => {
        const on = tab.dataset.guideTab === target;
        tab.setAttribute('aria-selected', String(on));
        tab.tabIndex = on ? 0 : -1;
      });
      panels.forEach((panel) => { panel.hidden = panel.id !== target; });
      return target;
    };
    guideTabs.forEach((tab, i) => {
      tab.addEventListener('click', (event) => {
        event.preventDefault();
        const id = selectGuide(tab.dataset.guideTab);
        if (window.history && history.replaceState) history.replaceState(null, '', '#' + id);
      });
      tab.addEventListener('keydown', (event) => {
        const step = event.key === 'ArrowRight' || event.key === 'ArrowDown' ? 1 : event.key === 'ArrowLeft' || event.key === 'ArrowUp' ? -1 : 0;
        if (!step) return;
        event.preventDefault();
        const nextTab = guideTabs[(i + step + guideTabs.length) % guideTabs.length];
        nextTab.focus();
        nextTab.click();
      });
    });
    const initial = window.location.hash.slice(1);
    selectGuide(initial);
    if (panels.some((panel) => panel.id === initial)) {
      const bar = document.querySelector('.guide-picker-bar');
      if (bar) bar.scrollIntoView();
    }
    window.addEventListener('hashchange', () => selectGuide(window.location.hash.slice(1)));
  }
  // Steps change only with prev/next or the step list; motion runs only after the play button is pressed.
  document.querySelectorAll('[data-howto]').forEach((root) => {
    const frames = Array.from(root.querySelectorAll('.howto-frame'));
    const steps = Array.from(root.querySelectorAll('[data-howto-go]'));
    const bar = root.querySelector('.howto-timer span');
    const toggle = root.querySelector('[data-howto-toggle]');
    const prev = root.querySelector('[data-howto-prev]');
    const next = root.querySelector('[data-howto-next]');
    if (!frames.length) return;
    const STEP_MS = 4600;
    const last = frames.length - 1;
    let index = 0;
    let playing = false;
    let visible = !('IntersectionObserver' in window);
    let timer = 0;

    const setPlaying = (value) => {
      playing = value;
      root.dataset.playing = String(playing);
      root.classList.toggle('is-still', !playing);
    };
    const schedule = () => {
      window.clearTimeout(timer);
      if (bar) {
        bar.classList.remove('is-running');
        void bar.offsetWidth;
        bar.style.animationDuration = STEP_MS + 'ms';
      }
      if (!playing || !visible) return;
      if (bar) bar.classList.add('is-running');
      timer = window.setTimeout(() => {
        if (index < last) show(index + 1);
        else setPlaying(false);
      }, STEP_MS);
    };
    const show = (target) => {
      index = Math.max(0, Math.min(last, target));
      frames.forEach((frame, i) => {
        frame.classList.remove('is-active');
        if (i === index) {
          void frame.offsetWidth;
          frame.classList.add('is-active');
        }
      });
      steps.forEach((step, i) => {
        if (i === index) step.setAttribute('aria-current', 'step');
        else step.removeAttribute('aria-current');
      });
      if (prev) prev.disabled = index === 0;
      if (next) next.disabled = index === last;
      schedule();
    };

    root.classList.add('is-ready');
    setPlaying(false);
    steps.forEach((step, i) => step.addEventListener('click', () => show(i)));
    if (prev) prev.addEventListener('click', () => show(index - 1));
    if (next) next.addEventListener('click', () => show(index + 1));
    if (toggle) toggle.addEventListener('click', () => {
      if (playing) { setPlaying(false); schedule(); return; }
      setPlaying(true);
      show(index);
    });
    if (!visible) {
      new IntersectionObserver((entries) => {
        const now = entries.some((entry) => entry.isIntersecting);
        if (now !== visible) { visible = now; if (!visible && playing) setPlaying(false); schedule(); }
      }, { threshold: 0.35 }).observe(root);
    }
    show(0);
  });
  // howto-guide:end

})();
