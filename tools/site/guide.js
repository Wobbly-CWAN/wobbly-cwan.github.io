// Folding steps and rows (install guide, Contact): folds them, turns stacked panels into tabs, opens what an anchor points into.
// build.py inlines this after the steps. With scripts off every step and both panels stay open.
(() => {
  const acc = document.querySelector('.gacc')
  if (!acc) return
  const steps = [...acc.querySelectorAll('details.gstep')]
  const folds = [...acc.querySelectorAll('details')]
  const store = {
    get: k => { try { return localStorage.getItem(k) } catch { return null } },
    set: (k, v) => { try { localStorage.setItem(k, v) } catch {} },
  }
  // true once focus moves with the Tab key; a panel focused any other way (a link to its anchor) shows no ring
  let tabbing = false
  addEventListener('keydown', e => { if (e.key === 'Tab') tabbing = true }, true)
  addEventListener('mousedown', () => { tabbing = false }, true)
  const linux = () => {
    const p = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || navigator.userAgent || ''
    return /linux|x11|cros/i.test(p) && !/android/i.test(navigator.userAgent)
  }
  const first = { os: () => (linux() ? 'linux' : 'windows'), edition: () => 'steam' }
  const groups = {}
  for (const box of acc.querySelectorAll('.gtabs')) {
    const group = box.dataset.group
    const panels = [...box.querySelectorAll(':scope > .gpanel')]
    const list = document.createElement('div')
    list.className = 'gtablist'
    list.setAttribute('role', 'tablist')
    list.setAttribute('aria-label', box.dataset.label)
    const tabs = panels.map(panel => {
      const tab = document.createElement('button')
      tab.type = 'button'
      tab.className = 'gtab'
      tab.id = 'tab-' + panel.id
      tab.textContent = panel.dataset.tab
      tab.setAttribute('role', 'tab')
      tab.setAttribute('aria-controls', panel.id)
      panel.setAttribute('role', 'tabpanel')
      panel.setAttribute('aria-labelledby', tab.id)
      panel.tabIndex = 0
      panel.addEventListener('focus', () => panel.classList.toggle('landed', !tabbing))
      panel.addEventListener('blur', () => panel.classList.remove('landed'))
      list.appendChild(tab)
      return tab
    })
    const pick = (id, keep) => {
      panels.forEach((panel, i) => {
        const on = panel.id === id
        panel.hidden = !on
        tabs[i].setAttribute('aria-selected', on)
        tabs[i].tabIndex = on ? 0 : -1
      })
      if (keep) store.set('cwan-guide-' + group, id)
    }
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => pick(panels[i].id, true))
      tab.addEventListener('keydown', e => {
        const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key]
        if (to === undefined) return
        e.preventDefault()
        const next = (to + tabs.length) % tabs.length
        pick(panels[next].id, true)
        tabs[next].focus()
      })
    })
    box.insertBefore(list, panels[0])
    box.classList.add('tabbed')
    const saved = store.get('cwan-guide-' + group)
    pick(panels.some(p => p.id === saved) ? saved : first[group](), false)
    groups[group] = pick
  }

  // Opens whatever holds the element with this id: its tab, then every fold around it.
  const show = (id, scroll, focus) => {
    const target = id && document.getElementById(id)
    if (!target || !acc.contains(target)) return false
    // a part that is on another page now goes on to it; with scripts off its link does that
    if (target.dataset.moved) { location.replace(target.dataset.moved); return true }
    const panel = target.closest('.gpanel')
    if (panel) groups[panel.parentElement.dataset.group](panel.id, false)
    for (let d = target.closest('details'); d; d = d.parentElement.closest('details')) d.open = true
    if (scroll) target.scrollIntoView()
    const step = target.closest('details.gstep')
    if (focus && step) step.querySelector('summary').focus({ preventScroll: true })
    return true
  }
  const wanted = () => { try { return decodeURIComponent(location.hash.slice(1)) } catch { return '' } }

  folds.forEach(d => { d.open = false })
  if (!show(wanted(), false, false) && acc.dataset.start !== 'closed') steps[0].open = true   // the browser scrolls to the anchor itself once the page is parsed
  addEventListener('hashchange', () => show(wanted(), true, false))
  // "In this article": opens the part again when its address is already in the address bar
  document.addEventListener('click', e => {
    const link = e.target.closest('.gtoc a')
    if (link && link.hash === location.hash) show(wanted(), true, false)
  })

  acc.addEventListener('click', e => {
    const link = e.target.closest('a.gnext')
    if (!link) return
    e.preventDefault()
    link.closest('details.gstep').open = false
    const id = link.hash.slice(1)
    history.pushState(null, '', '#' + id)
    show(id, true, true)
  })

  const all = document.getElementById('gall')
  const everyOpen = () => folds.every(d => d.open)
  const label = () => { all.textContent = everyOpen() ? 'Close all' : 'Open all' }
  all.hidden = false
  all.addEventListener('click', () => { const open = !everyOpen(); folds.forEach(d => { d.open = open }) })
  folds.forEach(d => d.addEventListener('toggle', label))

  let before = null
  addEventListener('beforeprint', () => { before = folds.map(d => d.open); folds.forEach(d => { d.open = true }) })
  addEventListener('afterprint', () => { if (before) folds.forEach((d, i) => { d.open = before[i] }); before = null })
})()
