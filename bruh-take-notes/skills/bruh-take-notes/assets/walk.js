(() => {
  const zh = document.documentElement.lang.startsWith('zh');
  const label = (cn, en) => zh ? cn : en;
  const text = (el, selector) => el?.querySelector(selector)?.textContent.trim() || '';
  const names = {before:label('改前','Before'), compare:label('对比','Compare'), after:label('改后','After')};
  const button = (caption, action, cls='') => {
    const el = document.createElement('button');
    el.type = 'button';
    el.textContent = caption;
    el.className = cls;
    el.onclick = action;
    return el;
  };
  const splitLabel = n => names.before + ' ' + n + '% · ' + names.after + ' ' + (100-n) + '%';

  // Clip a second, equally scaled image. The handle never resizes either capture.
  function comparison(pair, split, onMove) {
    const box = document.createElement('div');
    box.className = 'proof-split';
    for (const side of ['after','before']) {
      const image = new Image();
      image.alt = names[side] + ' · ' + pair[side].caption;
      image.draggable = false;
      image.src = pair[side].src;
      image.className = 'proof-' + side;
      box.append(image);
      const mark = document.createElement('span');
      mark.className = 'proof-label label-' + side;
      mark.textContent = names[side];
      box.append(mark);
    }
    const handle = document.createElement('div');
    handle.className = 'proof-divider';
    handle.tabIndex = 0;
    handle.setAttribute('role','slider');
    handle.setAttribute('aria-label',label('拖动对比改前和改后','Drag to compare before and after'));
    handle.setAttribute('aria-valuemin','0');
    handle.setAttribute('aria-valuemax','100');
    handle.innerHTML = '<span aria-hidden="true">‹ ›</span>';
    box.append(handle);
    function slide(value) {
      split = Math.max(0, Math.min(100, Math.round(value)));
      box.style.setProperty('--split', split + '%');
      handle.setAttribute('aria-valuenow', String(split));
      handle.setAttribute('aria-valuetext', splitLabel(split));
      onMove(split);
    }
    let offset = 0;
    handle.onpointerdown = event => {
      if (!event.isPrimary || event.button !== 0) return;
      const rect = box.getBoundingClientRect();
      offset = event.clientX - rect.left - rect.width * split / 100;
      handle.setPointerCapture(event.pointerId);
      handle.focus({preventScroll:true});
      event.preventDefault();
    };
    handle.onpointermove = event => {
      if (!handle.hasPointerCapture(event.pointerId)) return;
      const rect = box.getBoundingClientRect();
      if (rect.width) slide(100 * (event.clientX - rect.left - offset) / rect.width);
    };
    handle.onkeydown = event => {
      const delta = event.shiftKey ? 10 : 1;
      const destinations = {ArrowLeft:split-delta, ArrowRight:split+delta, ArrowDown:split-delta,
        ArrowUp:split+delta, Home:0, End:100};
      if (Object.hasOwn(destinations,event.key)) {
        event.preventDefault();
        slide(destinations[event.key]);
      }
    };
    slide(split);
    return box;
  }

  function fromStep(step) {
    const walk = step.closest('.walk');
    const item = {step,walk,title:text(walk,'h3')};
    for (const side of ['before','after']) {
      const part = step.querySelector('[data-capture="'+side+'"]');
      if (!part) continue;
      const link = part.querySelector('.walk-shot');
      item[side] = {src:link?.href, action:text(part,'.walk-action'), caption:text(part,'.walk-result')};
    }
    return item;
  }
  const paired = item => !!(item.before?.src && item.after?.src);
  const trail = step => [...step.parentElement.children].map(fromStep);
  function version(walk, side, step) {
    if (side !== 'compare') walk.dataset.activeVersion = side;
    walk.classList.toggle('comparing', side === 'compare');
    walk.querySelectorAll('header [data-moment]').forEach(b => {
      b.setAttribute('aria-pressed',String(walk.dataset.activeVersion === b.dataset.moment));
    });
    walk.dispatchEvent(new CustomEvent('walkversion', {detail:{step}}));
  }
  function refresh(walk, step) {
    const item = fromStep(step);
    const compare = walk.querySelector('[data-compare]');
    if (compare) compare.disabled = !paired(item);
    if (!paired(item)) walk.classList.remove('comparing');
    const show = walk.classList.contains('comparing');
    walk.querySelectorAll('header [data-moment]').forEach(b => {
      b.setAttribute('aria-pressed',String(!show && walk.dataset.activeVersion === b.dataset.moment));
    });
    compare?.setAttribute('aria-pressed', String(show));
    if (!show) return;
    const view = walk.querySelector('.stage-view');
    const link = view.querySelector('.walk-shot');
    if (!link) return;
    const box = comparison(item, Number(walk.dataset.split || 50), value => {walk.dataset.split = value;});
    link.replaceWith(box);
    link.className = 'proof-expand';
    link.textContent = label('放大对比 ↗','Enlarge ↗');
    link.ariaLabel = label('放大对比','Enlarge comparison');
    box.append(link);
    view.querySelector('.walk-result').replaceWith(captions(item));
  }
  function captions(item) {
    const el = document.createElement('div');
    el.className = 'proof-captions';
    for (const side of ['before','after']) {
      const line = document.createElement('p');
      const tag = document.createElement('strong');
      tag.textContent = names[side];
      const action = item[side].action;
      line.append(tag, (action ? action + ' · ' : '') + item[side].caption);
      el.append(line);
    }
    return el;
  }

  // The same reader handles a walk, a pair of captures, a story gallery or a lone recording.
  const zoom = document.createElement('dialog');
  zoom.className = 'walk-dialog';
  zoom.innerHTML = '<div class="proof-bar"><strong></strong><div class="proof-modes"></div><button type="button" class="proof-close">×</button></div><div class="proof-media"></div><div class="proof-footer"><div class="proof-summary" aria-live="polite"></div><div class="proof-actions"></div></div>';
  const modes = zoom.querySelector('.proof-modes');
  const media = zoom.querySelector('.proof-media');
  const summary = zoom.querySelector('.proof-summary');
  const actions = zoom.querySelector('.proof-actions');
  const close = zoom.querySelector('.proof-close');
  close.ariaLabel = label('关闭实拍','Close screenshot');
  close.onclick = () => zoom.close();
  zoom.onclick = event => {if (event.target === zoom) zoom.close();};
  document.body.append(zoom);
  let items, position, mode, trigger, originWalk, split;
  const tabs = Object.keys(names).map(side => {
    const btn = button(names[side], () => {mode = side; paint();});
    btn.dataset.moment = side;
    modes.append(btn);
    return btn;
  });
  const back = button('‹', () => move(-1));
  const forward = button('›', () => move(1));
  back.ariaLabel = label('上一步','Previous');
  forward.ariaLabel = label('下一步','Next');
  const counter = document.createElement('span');
  actions.append(back,counter,forward);
  function move(delta) {
    if (items[position+delta]) {position += delta; paint();}
  }
  zoom.onkeydown = event => {
    if (event.target.closest('[role="slider"], video')) return;
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      move(event.key === 'ArrowLeft' ? -1 : 1);
    }
  };
  function paint() {
    const item = items[position];
    const isPair = paired(item);
    if (!isPair) mode = item.before?.src ? 'before' : item.after?.src ? 'after' : 'before';
    const shot = item[mode];
    const branch = item.step?.closest('details');
    const prefix = branch ? label('分支','Branch') : label('主线','Main');
    const title = item.step ? prefix + ' · ' + (mode === 'compare' ? item.title : shot?.action || item.title) : item.title;
    zoom.querySelector('.proof-bar strong').textContent = title;
    zoom.setAttribute('aria-label',title);
    modes.hidden = !isPair;
    tabs.forEach(b => b.setAttribute('aria-pressed',String(b.dataset.moment === mode)));
    media.replaceChildren();
    summary.replaceChildren();
    if (mode === 'compare') {
      media.append(comparison(item,split,n => {split=n;}));
      summary.append(captions(item));
    } else if (shot?.src) {
      const node = document.createElement(shot.video ? 'video' : 'img');
      if (shot.video) {node.controls=true; node.playsInline=true;}
      else node.alt = shot.caption;
      node.src = shot.src;
      media.append(node);
      summary.textContent = shot.caption;
    } else {
      media.textContent = label('这一步没有实拍','No capture for this step');
      summary.textContent = shot?.caption || '';
    }
    // Offer a detour at the step it branches from, then return to the same main step.
    actions.querySelectorAll('.proof-route').forEach(b => b.remove());
    if (item.step) {
      const detour = (name, target) => {
        if (!target) return;
        const link = button(name, () => {
          const detail = target.closest('details');
          if (detail && originWalk) detail.open = true;
          items = trail(target);
          position = items.findIndex(row => row.step === target);
          paint();
          close.focus({preventScroll:true});
        }, 'proof-route');
        actions.insertBefore(link,back);
      };
      if (branch) {
        const origin = Number(branch.dataset.origin);
        detour(label('↰ 回到主线 ','↰ Main step ') + origin, item.walk.querySelector('.walk-lane')?.children[origin-1]);
      } else {
        item.walk.querySelectorAll('.walk-branch').forEach(fork => {
          if (Number(fork.dataset.origin) === position + 1) {
            detour('↳ ' + fork.querySelector('summary').firstChild.textContent, fork.querySelector('li'));
          }
        });
      }
    }
    actions.hidden = items.length < 2 && !actions.querySelector('.proof-route');
    back.hidden = forward.hidden = counter.hidden = items.length < 2;
    back.disabled = !position;
    forward.disabled = position + 1 === items.length;
    counter.textContent = (position+1)+' / '+items.length;
    if (item.walk && originWalk) {
      item.walk.dataset.split = String(split);
      version(item.walk,mode,item.step);
    }
  }
  function open(el, sequence, index=0, initial='before') {
    if (!sequence[index]) return;
    trigger = el;
    originWalk = el.closest('.walk');
    items = sequence;
    position = index;
    mode = initial;
    split = Number(el.closest('.walk')?.dataset.split || 50);
    paint();
    zoom.showModal();
  }
  zoom.addEventListener('close', () => {
    if (zoom.open) return;
    const item = items[position];
    media.replaceChildren();
    let restore = trigger;
    if (item.walk && originWalk) {
      if (item.walk.classList.contains('comparing')) {
        item.walk.dataset.split = String(split);
        version(item.walk,'compare',item.step);
      }
      const parent = item.walk.querySelector('.stage-view') && !item.walk.classList.contains('all-steps')
        ? item.walk.querySelector('.stage-view') : item.step.querySelector('[data-capture="'+item.walk.dataset.activeVersion+'"]');
      restore = parent?.querySelector('.proof-expand,.walk-shot') || item.step.querySelector('.walk-num');
    }
    restore?.focus({preventScroll:true});
    items = trigger = originWalk = null;
  });
  const walks = [...document.querySelectorAll('.walk')];
  for (const walk of walks) {
    const control = walk.querySelector('.walk-switch');
    const stage = walk.querySelector('.stage-view');
    if (stage && control) {
      const compare = button(names.compare, () => {
        if (walk.classList.contains('all-steps')) walk.querySelector('.view-mode').click();
        version(walk,'compare');
      });
      compare.dataset.compare = '';
      control.lastElementChild.before(compare);
      walk.addEventListener('walkstep', e => refresh(walk,e.detail.step));
      refresh(walk,walk.querySelector('li.current'));
      walk.querySelector('.view-mode').addEventListener('click', () => {
        if (walk.classList.contains('all-steps')) version(walk, walk.dataset.activeVersion);
      });
    }
    walk.addEventListener('click', event => {
      const selected = event.target.closest('[data-moment]');
      if (selected) {
        version(walk,selected.dataset.moment);
      }
      const link = event.target.closest('.walk-shot,.proof-expand');
      if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const step = link.closest('li') || walk.querySelector('li.current');
      const sequence = trail(step);
      open(link,sequence,sequence.findIndex(i=>i.step===step),link.classList.contains('proof-expand')?'compare':walk.dataset.activeVersion);
    });
  }

  // Pair only explicit before/after states. Never use references or adjacent story images as substitutes.
  const pairs = new WeakMap();
  const storyWalks = new Map();
  for (const walk of walks) {
    const storyLink = walk.querySelector('footer a[href^="#story-"]');
    const story = storyLink && document.getElementById(storyLink.hash.slice(1));
    if (!story) continue;
    if (!storyWalks.has(story)) storyWalks.set(story,[]);
    storyWalks.get(story).push(walk);
    const routes = document.createElement('div');
    routes.className = 'story-path';
    const main = walk.querySelector('.walk-lane > li');
    if (!main) continue;
    const start = button('复走主线 · '+trail(main).length+' 步', () => {
      const seq = trail(main);
      open(start,seq,0,paired(seq[0])?'compare':'before');
    });
    routes.append(start);
    for (const branch of walk.querySelectorAll('.walk-branch')) {
      const step = branch.querySelector('li');
      if (!step) continue;
      const fork = button('↳ '+branch.querySelector('summary').firstChild.textContent, () => {
        const seq=trail(step);
        open(fork,seq,0,paired(seq[0])?'compare':'before');
      });
      routes.append(fork);
    }
    const link = document.createElement('a');
    link.href = '#'+walk.id;
    link.textContent = '查看用户旅程 →';
    routes.append(link);
    story.querySelector('.entry-heading').after(routes);
  }
  for (const group of document.querySelectorAll('.comparison')) {
    const from = group.querySelector(':scope > [data-side=before] figure a img,:scope > figure a img[alt="整页改前"]');
    const to = group.querySelector(':scope > [data-side=after] figure a img,:scope > figure a img[alt="整页改后"]');
    if (!from || !to) continue;
    const evidence = img => ({src:img.src,caption:text(img.closest('.evidence'),'.observation')||img.alt});
    const item = {title:text(group.closest('article'),'h3'),before:evidence(from),after:evidence(to)};
    pairs.set(from.closest('figure'),{item,side:'before'});
    pairs.set(to.closest('figure'),{item,side:'after'});
    const compare = button('拖动对比',()=>open(compare,[item],0,'compare'),'pair-trigger');
    to.closest('figure').querySelector('figcaption').append(compare);
  }

  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-media]');
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const figure = link.closest('figure');
    const pair = pairs.get(figure);
    if (pair) return open(link,[pair.item],0,pair.side);
    const story = link.closest('[id^="story-"]');
    const matches = [];
    for (const walk of storyWalks.get(story) || []) {
      for (const step of walk.querySelectorAll('.walk-lane > li')) {
        const item = fromStep(step);
        for (const side of ['before','after']) {
          if (item[side]?.src === link.href) matches.push({step,side});
        }
      }
    }
    if (matches.length === 1) {
      const {step,side} = matches[0];
      const seq = trail(step);
      return open(link,seq,seq.findIndex(item => item.step===step),side);
    }
    const group = link.closest('.comparison');
    const gallery = group ? [...group.querySelectorAll('figure figcaption a[data-media]')] : [link];
    const sequence = gallery.map(a => {
      const video = a.dataset.media==='video';
      const caption = a.closest('figure')?.querySelector('img')?.alt || a.textContent;
      return {title:text(a.closest('article'),'h3') || caption,before:{video,src:a.href,caption}};
    });
    open(link, sequence, Math.max(0,gallery.findIndex(a => a.href===link.href)));
  });
  function reveal() {
    if (!location.hash.startsWith('#walk-')) return;
    const target = document.getElementById(location.hash.slice(1));
    const branch = target?.closest('details');
    if (branch) {
      branch.open = true;
      target.scrollIntoView({block:'center'});
    }
  }
  addEventListener('hashchange', reveal);
  reveal();
})();
