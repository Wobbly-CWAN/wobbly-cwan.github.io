// Top bar: theme button, menu, and DocFX's search box on narrow screens. Used on every page.
(() => {
  const root = document.documentElement
  const bar = document.querySelector('.cwan-bar')
  if (!bar) return
  const dark = matchMedia('(prefers-color-scheme: dark)')
  const names = { auto: 'follow system', light: 'light', dark: 'dark' }
  const button = bar.querySelector('.cwan-theme')
  const stored = () => localStorage.getItem('theme') || 'auto'
  const apply = choice => {
    root.setAttribute('data-bs-theme', choice === 'auto' ? (dark.matches ? 'dark' : 'light') : choice)
    button.title = 'Theme: ' + names[choice]
    button.setAttribute('aria-label', button.title + '. Change theme')
  }
  apply(stored())
  button.addEventListener('click', () => {
    const next = { auto: 'light', light: 'dark', dark: 'auto' }[stored()]
    localStorage.setItem('theme', next)
    apply(next)
  })
  dark.addEventListener('change', () => apply(stored()))

  const menu = bar.querySelector('.cwan-menu')
  const close = focus => {
    if (!menu.open) return
    menu.open = false
    if (focus) menu.querySelector('summary').focus()
  }
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(true) })
  document.addEventListener('click', e => { if (!menu.contains(e.target)) close(menu.contains(document.activeElement)) })

  const search = document.getElementById('search')
  if (search) {
    const slot = bar.querySelector('.cwan-search')
    const panel = bar.querySelector('.cwan-panel')
    const narrow = matchMedia('(max-width: 960px)')
    const place = () => (narrow.matches ? panel : slot).appendChild(search)
    narrow.addEventListener('change', place)
    place()
    search.addEventListener('submit', e => e.preventDefault())
    search.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); close(false) } })
  }

})()

// The download button: the browser fetches the file and the page stays still, so say what to do next.
// The click itself is left alone. A button with a line under it shows that line. Otherwise the page moves, but
// only within itself: loading another page would cancel a download that hasn't been answered yet.
;(() => {
  let timer
  document.addEventListener('click', e => {
    const link = e.target.closest('a[data-after]')
    if (!link || e.button !== 0 || e.ctrlKey || e.shiftKey || e.metaKey) return
    const note = link.nextElementSibling
    if (note && note.classList.contains('dlnote')) note.hidden = false
    const to = new URL(link.dataset.after, location.href)
    if (to.pathname !== location.pathname || to.search !== location.search) return
    clearTimeout(timer)
    timer = setTimeout(() => location.assign(link.dataset.after), 1500)
  })
  addEventListener('pagehide', () => clearTimeout(timer))
})()

// "Last updated" in words. d: whole days since; null leaves the date as it is.
function ago(d) {
  if (d <= 0) return 'today'
  if (d === 1) return 'yesterday'
  if (d <= 13) return d + ' days ago'
  return d <= 55 ? Math.floor(d / 7) + ' weeks ago' : null
}
;(() => {
  const day = t => new Date(t.getFullYear(), t.getMonth(), t.getDate())
  const today = day(new Date())
  for (const t of document.querySelectorAll('.upd time[datetime]')) {
    const words = ago(Math.round((today - day(new Date(t.dateTime))) / 864e5))
    if (words) t.textContent = words
  }
})()

// A manual's list of pages starts folded on a narrow screen.
;(() => {
  const pages = document.querySelector('.mside details')
  if (pages && matchMedia('(max-width: 860px)').matches) pages.open = false
})()

// The list of guides is a panel on a narrow screen (guides.py). A wider window shows it in the page, so close the panel.
;(() => {
  const side = document.getElementById('gside')
  if (!side || !side.hidePopover) return
  matchMedia('(min-width: 768px)').addEventListener('change', e => {
    if (e.matches && side.matches(':popover-open')) side.hidePopover()
  })
})()
