// Enhance an already readable, self-contained report. All links work without this script.
(() => {
  const icons = {
    walks:"M6 8v8a3 3 0 1 0 3 3h6a3 3 0 1 0 3-3V8m-3-3a3 3 0 1 0 6 0 3 3 0 1 0-6 0ZM3 5a3 3 0 1 0 6 0 3 3 0 1 0-6 0Z",
    overview:"M3 4h7v7H3zM14 4h7v7h-7zM3 15h7v5H3zM14 15h7v5h-7z",
    product:"m12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5",
    "page-study":"M3 5h18v14H3zM3 9h18M9 9v10",
    entries:"M3 5h18v14H3zM4 17l5-6 5 5 3-3 4 4M15 9a1 1 0 1 1-2 0 1 1 0 1 1 2 0Z",
    stories:"M20 11a8.5 8.5 0 1 0-14 6.5L4 21l6-1.7A8.5 8.5 0 0 0 20 11ZM8 11l2.5 2.5L15 9",
    controls:"M3 7h4m4 0h10M3 17h10m4 0h4M7 7a2 2 0 1 0 4 0 2 2 0 1 0-4 0ZM13 17a2 2 0 1 0 4 0 2 2 0 1 0-4 0Z",
    continuity:"M3 5h7v14H3zM14 5h7v14h-7z",
    "coverage-sources":"M10 13a4 4 0 0 0 6 0l4-4a4 4 0 0 0-6-6l-2 2M14 11a4 4 0 0 0-6 0l-4 4a4 4 0 0 0 6 6l2-2",
    inventory:"m3 6 2 2 3-4M11 6h10M3 12l2 2 3-4m3 2h10M3 18l2 2 3-4m3 2h10"
  };
  // Keep the full URL accessible without wrapping long reference lists above the task.
  document.querySelectorAll('.hero .hero-details a').forEach(link => {
    if (!['www.affectui.com','affectui.com'].includes(link.hostname)) return;
    const slug = link.pathname.split('/').filter(Boolean).pop();
    if (!slug) return;
    link.title = link.href;
    link.textContent = slug.split('-').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ') + ' ↗';
  });
  const links = [...document.querySelectorAll('.rail nav a')];
  const sections = links.map(link => {
    const path = icons[link.hash.slice(1)];
    if (path) link.insertAdjacentHTML('afterbegin', '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="' + path + '"/></svg>');
    return document.getElementById(link.hash.slice(1));
  });
  const home = document.createElement('a');
  home.className = 'back-to-top';
  home.href = '#top';
  home.textContent = '↑ 目录';
  home.hidden = true;
  document.body.append(home);
  let selected, queued = false;
  function markSection() {
    queued = false;
    home.hidden = scrollY < innerHeight * .8;
    let index = 0;
    sections.forEach((section, n) => {
      if (section && section.getBoundingClientRect().top <= 85) index = n;
    });
    if (index === selected) return;
    links[selected]?.removeAttribute('aria-current');
    links[index]?.setAttribute('aria-current','location');
    selected = index;
  }
  addEventListener('scroll', () => {
    if (!queued) requestAnimationFrame(markSection);
    queued = true;
  }, {passive:true});
  markSection();
  const stats = document.querySelector('.metrics');
  if (stats) {
    const pair = stats.querySelector('dd').textContent.split('/').map(Number);
    const bar = document.createElement('progress');
    bar.max = pair[1] || 1;
    bar.value = pair[0];
    bar.setAttribute('aria-label', '已复核占比');
    stats.firstElementChild.append(bar);
    stats.querySelectorAll('dd').forEach(dd => { if (dd.textContent === '0') dd.dataset.zero = ''; });
  }

  document.querySelectorAll('.walk').forEach(walk => {
    const steps = [...walk.querySelectorAll('.walk-lane > li')];
    if (!steps.length) return;
    const panel = document.createElement('div');
    panel.className = 'reader';
    panel.innerHTML = '<div class="route-list"></div><div class="stage"><div class="stage-view" aria-live="polite"></div><div class="stage-tools"><span></span><button type="button" aria-label="上一步">‹</button><button type="button" aria-label="下一步">›</button></div></div>';
    const list = panel.querySelector('.route-list');
    const view = panel.querySelector('.stage-view');
    const [prev,next] = panel.querySelectorAll('.stage-tools button');
    const counter = panel.querySelector('.stage-tools span');
    const all = document.createElement('button');
    all.className = 'view-mode';
    all.type = 'button';
    all.textContent = '全部步骤';
    all.setAttribute('aria-pressed','false');
    walk.querySelector('header').append(all);
    walk.querySelector('footer').before(panel);
    list.append(...walk.querySelectorAll(':scope > .walk-lane, :scope > .walk-branch'));
    let current;
    function select(step) {
      if (!step) return;
      current?.classList.remove('current');
      current?.querySelector('.walk-num')?.removeAttribute('aria-current');
      current = step;
      step.classList.add('current');
      const number = step.querySelector('.walk-num');
      number.setAttribute('aria-current','step');
      const capture = step.querySelector('[data-capture="'+ walk.dataset.activeVersion +'"]');
      view.replaceChildren();
      if (capture) {
        for (const node of capture.children) view.append(node.cloneNode(true));
      }
      const question = step.querySelector('.walk-question');
      if (question) view.append(question.cloneNode(true));
      const lane = step.parentElement;
      const siblings = Array.from(lane.children);
      const index = siblings.indexOf(step);
      const branch = !!step.closest('details');
      counter.textContent = (branch ? '分支 ' : '主线 ') + (index + 1) + ' / ' + siblings.length;
      prev.disabled = index === 0;
      next.disabled = index === siblings.length - 1;
      walk.classList.toggle('on-branch', branch);
      const shot = view.querySelector('img');
      if (shot) shot.loading = 'eager';
      walk.dispatchEvent(new CustomEvent('walkstep', {detail:{step}}));
      for (const item of steps) {
        const action = item.querySelector('[data-capture="'+ walk.dataset.activeVersion +'"] .walk-action');
        item.querySelector('.walk-num').setAttribute('aria-label', '查看步骤 · ' + (action?.textContent || '未验证'));
      }
    }
    function show(step) {
      if (!step) return;
      const detail = step.closest('details');
      if (detail) detail.open = true;
      select(step);
    }
    function activate(step) {
      show(step);
      if (walk.classList.contains('all-steps')) return;
      if (getComputedStyle(panel).flexDirection === 'column') {
        // Leave the version switch within reach, even when opening a long branch.
        walk.scrollIntoView({block:'start'});
      } else if (step.getBoundingClientRect().bottom > innerHeight || step.getBoundingClientRect().top < 0) {
        step.scrollIntoView({block:'nearest'});
      }
    }
    function navigate(step) {
      activate(step);
      history.replaceState(null,'','#' + step.id);
    }
    prev.onclick = () => navigate(current.previousElementSibling);
    next.onclick = () => navigate(current.nextElementSibling);
    all.onclick = () => {
      const expanded = walk.classList.toggle('all-steps');
      all.textContent = expanded ? '单步查看' : '全部步骤';
      all.setAttribute('aria-pressed', String(expanded));
    };
    list.addEventListener('click', e => {
      const link = e.target.closest('.walk-num');
      if (!link || walk.classList.contains('all-steps') || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      navigate(link.closest('li'));
    });
    list.querySelectorAll('details').forEach(branch => {
      branch.addEventListener('toggle', () => {
        if (branch.open && !branch.contains(current)) activate(branch.querySelector('li'));
        if (!branch.open && branch.contains(current)) {
          const origin = Number(branch.dataset.origin);
          select(steps[origin - 1] || steps[0]);
          if (branch.querySelector('li:target')) history.replaceState(null,'','#' + current.id);
        }
      });
    });
    function followHash() {
      const step = document.getElementById(location.hash.slice(1));
      if (!steps.includes(step)) return;
      show(step);
      if (getComputedStyle(panel).flexDirection === 'column' && !walk.classList.contains('all-steps')) {
        requestAnimationFrame(() => walk.scrollIntoView({block:'start'}));
      }
    }
    walk.addEventListener('walkversion', event => {
      const step = event.detail?.step;
      if (steps.includes(step)) show(step);
      else select(current);
    });
    addEventListener('hashchange', followHash);
    select(steps[0]);
    followHash();
  });
})();
