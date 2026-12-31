// The Mods page's search, filters and sort. Without it every card is listed and the bar stays hidden.
(() => {
  const bar = document.querySelector('.filters')
  const grid = document.querySelector('.grid.tiles')
  if (!bar || !grid) return
  const $ = id => document.getElementById(id)
  const q = $('q'), clear = $('q-clear'), lib = $('f-lib'), exp = $('f-exp'), sort = $('f-sort')
  const game = $('f-game'), note = $('gp-note')
  const cards = [...grid.querySelectorAll('article')]
  const pills = [...bar.querySelectorAll('[data-edition]')]
  let edition = ''

  const apply = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean)
    let shown = 0, hiddenLibs = 0
    // the Xbox app only has the newest version, so there is nothing to choose
    const gp = edition === 'gamepass'
    if (gp) game.value = game.options[1].value
    game.disabled = gp
    game.title = gp ? 'PC Game Pass always has the newest game version.' : ''
    note.hidden = !gp
    const version = gp ? '' : game.value
    for (const card of cards) {
      const d = card.dataset
      const matches = words.every(w => d.words.includes(w)) && (!edition || edition in d) &&
        (!version || d.game.split(' ').includes(version))
      card.hidden = !(matches && (lib.checked || !('library' in d)) && (exp.checked || !('experimental' in d)))
      if (!card.hidden) shown++
      if (matches && !lib.checked && 'library' in d) hiddenLibs++
    }
    const byName = (a, b) => a.dataset.name.localeCompare(b.dataset.name)
    const by = sort.value === 'name' ? byName : (a, b) => b.dataset.date.localeCompare(a.dataset.date) || byName(a, b)
    const yours = grid.querySelector('.yours')
    for (const card of [...cards].sort(by)) grid.insertBefore(card, yours)
    for (const p of pills) p.setAttribute('aria-pressed', String(p.dataset.edition === edition))
    clear.hidden = !q.value
    const pool = cards.filter(c => lib.checked || !('library' in c.dataset)).length
    $('count').textContent = shown === pool ? pool + ' mods' : shown + ' of ' + pool + ' mods'
    $('empty-text').textContent = 'No mods match.' +
      (hiddenLibs > 0 ? ' Helper libraries and tools are hidden: tick "Show helper libraries and tools" under More filters.' : '') +
      (version ? ' Try "Any" under Game version.' : '')
    $('empty').hidden = shown > 0
    // the "No mods match" box has the same line, so above the results only while there are some
    const has = list => list.some(w => q.value.toLowerCase().includes(w))
    $('help-console').hidden = !shown || !has(['console', 'command', 'cheat', 'key'])
    $('help-friends').hidden = !shown || !has(['server', 'multiplayer', 'friends', 'online', 'host', 'dedicated'])
  }

  const read = () => {
    const a = new URLSearchParams(location.search)
    q.value = a.get('q') || ''
    edition = ['steam', 'gamepass'].includes(a.get('edition')) ? a.get('edition') : ''
    lib.checked = a.get('lib') === '1'
    exp.checked = a.get('exp') !== '0'
    sort.value = a.get('sort') === 'name' ? 'name' : ''
    game.disabled = false
    game.value = [...game.options].some(o => o.value === a.get('game')) ? a.get('game') : ''
    // what the address says is what you see
    if (edition === 'gamepass' && a.has('game')) {
      a.delete('game')
      history.replaceState(null, '', location.pathname + '?' + a)
    }
    apply()
  }

  // push: a new history entry, so Back undoes it
  const write = push => {
    const a = new URLSearchParams()
    if (q.value) a.set('q', q.value)
    if (edition) a.set('edition', edition)
    if (lib.checked) a.set('lib', '1')
    if (!exp.checked) a.set('exp', '0')
    if (sort.value) a.set('sort', sort.value)
    if (game.value && !game.disabled && edition !== 'gamepass') a.set('game', game.value)
    const s = a.toString()
    const url = location.pathname + (s ? '?' + s : '')
    if (url !== location.pathname + location.search) history[push ? 'pushState' : 'replaceState'](null, '', url)
    apply()
  }

  // one history entry per search, not one per key
  q.addEventListener('input', () => write(!new URLSearchParams(location.search).has('q')))
  clear.addEventListener('click', () => { q.value = ''; write(true); q.focus() })
  for (const p of pills) p.addEventListener('click', () => {
    if (game.disabled) { game.disabled = false; game.value = '' }
    edition = p.dataset.edition
    write(true)
  })
  for (const f of [lib, exp, sort, game]) f.addEventListener('change', () => write(true))
  $('reset').addEventListener('click', () => {
    q.value = ''; edition = ''; lib.checked = false; exp.checked = true; sort.value = ''; game.disabled = false; game.value = ''
    write(true); q.focus()
  })
  const more = bar.querySelector('details')
  document.addEventListener('keydown', ev => {
    if (ev.key === '/' && !ev.ctrlKey && !ev.metaKey && !ev.altKey && !ev.target.closest('input, textarea, select')) {
      ev.preventDefault(); q.focus()
    } else if (ev.key === 'Escape' && more.open) {
      more.open = false; more.querySelector('summary').focus()
    }
  })
  document.addEventListener('click', ev => { if (!more.contains(ev.target)) more.open = false })
  window.addEventListener('popstate', read)
  bar.hidden = false
  read()
})()
