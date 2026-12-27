// The floating bar at the bottom centre of a design: previous, its name, next, and the page that shows all.
// With several designs it moves between them, on the same screen. With one, it moves between its screens.
// serve.py adds it to every design's page; it reads designs.json at the root of the served folder.
// It stays out of screenshots: hidden in a frame, with ?bare=1, and on a file:// page.
(async () => {
  if (window.top !== window || new URLSearchParams(location.search).has('bare') || location.protocol === 'file:') return
  const root = document.currentScript.src, at = (path) => new URL(path, root).href
  const { designs = [] } = await (await fetch(at('designs.json'), { cache: 'no-store' })).json()
  const here = location.origin + location.pathname + location.search
  const all = designs.flatMap((d, design) => d.screens.map((s, screen) => ({ design, screen, url: at(s.url) })))
  // This address exactly, or the page whatever its query: a click can add one.
  const found = all.find((p) => p.url === here) ?? all.find((p) => new URL(p.url).pathname === location.pathname)
  if (!found) return
  const { design, screen } = found, alone = designs.length === 1, stops = alone ? designs[0].screens : designs
  const go = (step) => {
    const next = stops[((alone ? screen : design) + step + stops.length) % stops.length]
    location.href = at(alone ? next.url : (next.screens[screen] ?? next.screens[0]).url)
  }

  const host = document.createElement('div')
  host.attachShadow({ mode: 'open' }).innerHTML = `<style>
    div { position: fixed; bottom: 12px; left: 50%; transform: translateX(-50%); z-index: 2147483647; display: flex; align-items: center; max-width: calc(100vw - 16px);
      background: #111; color: #fff; border: 2px solid #ff0; border-radius: 99px; font: 14px/1.4 system-ui, sans-serif; white-space: nowrap; box-shadow: 0 2px 12px #0006; }
    button, a { padding: 8px 14px; background: none; border: 0; border-radius: 99px; color: inherit; font: inherit; cursor: pointer; }
    button:focus-visible, a:focus-visible { outline: 2px solid #ff0; outline-offset: -3px; }
    span { overflow: hidden; text-overflow: ellipsis; } </style>
    <div role="group" aria-label="Designs"><button aria-label="Previous design">←</button><span></span><button aria-label="Next design">→</button><a>Side by side</a></div>`
  const bar = host.shadowRoot, [previous, next] = bar.querySelectorAll('button')
  bar.querySelector('span').textContent = stops[alone ? screen : design].name
  bar.querySelector('a').href = at('compare.html')
  if (alone) bar.querySelector('a').textContent = 'All screens'
  previous.onclick = () => go(-1); next.onclick = () => go(1)
  addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.('input, textarea, select, [contenteditable], [role=menu], [role=radiogroup], [role=tablist], dialog')) return
    if (e.key === 'ArrowLeft') go(-1)
    if (e.key === 'ArrowRight') go(1)
  })
  document.body.append(host)
})().catch(() => {})
