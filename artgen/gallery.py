"""
Gallery builder — generates a curated HTML exhibition page.

Design direction: "Digital Atelier" — a warm-charcoal gallery space with
museum-plate presentation, gold accent lighting, and refined typography.
Distinctive choices: Fraunces display serif, warm undertones throughout
(not cold blue-black), metadata as catalog annotations.
"""

from __future__ import annotations

import os
from html import escape


def _ext_available(fname_stem, ext, directory):
    """Check if a file with the given extension exists."""
    path = os.path.join(directory, f"{fname_stem}.{ext}")
    return path if os.path.exists(path) else None


def build_gallery(pieces: list[dict], output_dir: str, seed: int,
                  width: int, height: int) -> str:
    """Build the gallery HTML and write index.html.

    Args:
        pieces: list of dicts with keys: slug, name, preset, stem (filename without ext)
        output_dir: directory where SVG/PNG files live
        seed: the random seed used
        width, height: canvas dimensions

    Returns the path to the generated index.html.
    """
    # Group pieces by technique
    from .registry import REGISTRY
    groups = {}
    for piece in pieces:
        groups.setdefault(piece["slug"], []).append(piece)

    # Determine display image for each piece (prefer PNG if available)
    for piece in pieces:
        png = _ext_available(piece["stem"], "png", output_dir)
        svg = _ext_available(piece["stem"], "svg", output_dir)
        piece["display"] = os.path.basename(png) if png else (os.path.basename(svg) if svg else None)
        piece["has_png"] = png is not None
        piece["has_svg"] = svg is not None

    # Build filter pills data
    filter_pills = [("all", "All Techniques", sum(len(v) for v in groups.values()))]
    for slug in sorted(groups.keys()):
        tech = REGISTRY.get(slug)
        display = tech.name if tech else slug
        filter_pills.append((slug, display, len(groups[slug])))

    # Build cards HTML
    cards_html = []
    for piece in pieces:
        tech = REGISTRY.get(piece["slug"])
        tech_name = tech.name if tech else piece["slug"]
        display = piece.get("display", "")
        safe_preset = escape(piece["preset"])
        safe_tech = escape(tech_name)

        cards_html.append(f"""
        <article class="plate" data-tech="{piece['slug']}" tabindex="0"
                 data-img="{display}" data-seed="{seed}"
                 data-tech-name="{safe_tech}" data-preset="{safe_preset}">
          <div class="plate__frame">
            <img src="{display}" alt="{safe_tech} — {safe_preset}" loading="lazy"/>
          </div>
          <div class="plate__meta">
            <span class="plate__title">{safe_preset}</span>
            <span class="plate__tech">{safe_tech}</span>
          </div>
          <div class="plate__catalog">
            <span>seed {seed}</span>
            <span>{width}×{height}</span>
            {'<a href="' + piece["stem"] + '.png" download>png</a>' if piece["has_png"] else ''}
            {'<a href="' + piece["stem"] + '.svg" download>svg</a>' if piece["has_svg"] else ''}
          </div>
        </article>""")

    # Build filter pills HTML
    pills_html = []
    for slug, name, count in filter_pills:
        active = " active" if slug == "all" else ""
        pills_html.append(
            f'<button class="pill{active}" data-filter="{slug}">'
            f'{escape(name)} <span class="pill__count">{count}</span></button>'
        )

    n_total = sum(len(v) for v in groups.values())
    n_techniques = len(groups)

    html = _HTML_TEMPLATE.format(
        seed=seed,
        width=width,
        height=height,
        n_total=n_total,
        n_techniques=n_techniques,
        pills="".join(pills_html),
        cards="".join(cards_html),
        year=__import__("datetime").datetime.now().year,
    )

    path = os.path.join(output_dir, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


# ── HTML template ────────────────────────────────────────────

_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Generative Art Gallery — Seed {seed}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,600;9..144,900&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════════
   Digital Atelier — gallery exhibition design
   Warm-charcoal space · gold accent · museum-plate presentation
   ═══════════════════════════════════════════════════════════ */

:root {{
  --bg:          #14110e;
  --surface:     #1c1815;
  --surface-hi:  #252019;
  --ink:         #e6ded0;
  --ink-dim:     #9a9082;
  --ink-faint:   #5c544a;
  --accent:      #c4954a;
  --accent-dim:  #8a6a36;
  --border:      #2c2722;
  --border-hi:   #3d362e;
  --radius:      6px;
  --ease:        cubic-bezier(.22,.61,.36,1);
}}

* {{ margin:0; padding:0; box-sizing:border-box; }}

html {{ scroll-behavior:smooth; }}

body {{
  background:var(--bg);
  color:var(--ink);
  font-family:'Inter',-apple-system,sans-serif;
  font-size:15px;
  line-height:1.6;
  -webkit-font-smoothing:antialiased;
  min-height:100vh;
}}

/* ── Header ──────────────────────────────────────────────── */

header {{
  padding:80px 32px 48px;
  text-align:center;
  border-bottom:1px solid var(--border);
}}

.eyebrow {{
  font-family:'JetBrains Mono',monospace;
  font-size:11px;
  letter-spacing:0.18em;
  text-transform:uppercase;
  color:var(--accent);
  margin-bottom:20px;
}}

header h1 {{
  font-family:'Fraunces',serif;
  font-weight:300;
  font-size:clamp(2.4rem,6vw,4.2rem);
  line-height:1.05;
  letter-spacing:-0.02em;
  font-variation-settings:"opsz" 144;
  margin-bottom:16px;
  color:var(--ink);
}}

header h1 em {{
  font-style:italic;
  font-weight:400;
  color:var(--accent);
  font-variation-settings:"opsz" 144,"SOFT" 100;
}}

header .summary {{
  font-size:14px;
  color:var(--ink-dim);
  display:flex;
  gap:24px;
  justify-content:center;
  flex-wrap:wrap;
}}

header .summary span {{
  font-family:'JetBrains Mono',monospace;
  font-size:13px;
}}

header .summary span b {{
  color:var(--ink);
  font-weight:500;
}}

/* ── Filter bar ──────────────────────────────────────────── */

.filter-bar {{
  padding:32px 32px 8px;
  display:flex;
  gap:10px;
  flex-wrap:wrap;
  justify-content:center;
  max-width:1200px;
  margin:0 auto;
  border-bottom:1px solid var(--border);
  padding-bottom:32px;
}}

.pill {{
  background:var(--surface);
  border:1px solid var(--border);
  color:var(--ink-dim);
  font-family:'Inter',sans-serif;
  font-size:13px;
  font-weight:500;
  padding:8px 18px;
  border-radius:100px;
  cursor:pointer;
  transition:all .2s var(--ease);
  display:inline-flex;
  align-items:center;
  gap:8px;
}}

.pill:hover {{
  border-color:var(--border-hi);
  color:var(--ink);
}}

.pill.active {{
  background:var(--accent);
  border-color:var(--accent);
  color:var(--bg);
}}

.pill__count {{
  font-family:'JetBrains Mono',monospace;
  font-size:11px;
  opacity:0.6;
}}

.pill.active .pill__count {{ opacity:0.7; }}

/* ── Gallery grid ────────────────────────────────────────── */

.gallery {{
  max-width:1200px;
  margin:0 auto;
  padding:48px 32px 80px;
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(320px,1fr));
  gap:32px;
}}

.plate {{
  background:var(--surface);
  border-radius:var(--radius);
  overflow:hidden;
  border:1px solid var(--border);
  transition:transform .35s var(--ease),border-color .35s var(--ease),box-shadow .35s var(--ease);
  cursor:pointer;
  outline:none;
}}

.plate:hover,.plate:focus-visible {{
  transform:translateY(-6px);
  border-color:var(--accent-dim);
  box-shadow:0 16px 40px rgba(0,0,0,0.4),0 0 0 1px var(--accent-dim);
}}

.plate__frame {{
  aspect-ratio:16/10;
  overflow:hidden;
  background:var(--bg);
  border-bottom:1px solid var(--border);
  position:relative;
}}

.plate__frame img {{
  width:100%;
  height:100%;
  object-fit:cover;
  display:block;
  transition:transform .5s var(--ease);
}}

.plate:hover .plate__frame img {{
  transform:scale(1.03);
}}

.plate__meta {{
  padding:16px 20px 8px;
  display:flex;
  justify-content:space-between;
  align-items:baseline;
}}

.plate__title {{
  font-family:'Fraunces',serif;
  font-size:17px;
  font-weight:400;
  font-variation-settings:"opsz" 24;
  color:var(--ink);
}}

.plate__tech {{
  font-family:'JetBrains Mono',monospace;
  font-size:11px;
  color:var(--ink-faint);
  text-transform:uppercase;
  letter-spacing:0.08em;
}}

.plate__catalog {{
  padding:4px 20px 16px;
  display:flex;
  gap:16px;
  align-items:center;
  font-family:'JetBrains Mono',monospace;
  font-size:11px;
  color:var(--ink-faint);
}}

.plate__catalog a {{
  color:var(--accent-dim);
  text-decoration:none;
  transition:color .2s;
  text-transform:uppercase;
  font-size:10px;
  letter-spacing:0.1em;
}}

.plate__catalog a:hover {{ color:var(--accent); }}

/* ── Lightbox ────────────────────────────────────────────── */

.lightbox {{
  position:fixed;
  inset:0;
  background:rgba(10,8,6,0.95);
  backdrop-filter:blur(20px);
  -webkit-backdrop-filter:blur(20px);
  display:none;
  align-items:center;
  justify-content:center;
  z-index:100;
  padding:48px;
  animation:fadeIn .3s var(--ease);
}}

.lightbox.open {{ display:flex; }}

@keyframes fadeIn {{ from{{opacity:0;}} to{{opacity:1;}} }}

.lightbox__close {{
  position:absolute;
  top:24px;
  right:32px;
  background:none;
  border:none;
  color:var(--ink-dim);
  font-size:28px;
  cursor:pointer;
  width:44px;
  height:44px;
  display:flex;
  align-items:center;
  justify-content:center;
  border-radius:50%;
  transition:all .2s;
  z-index:102;
}}

.lightbox__close:hover {{
  background:var(--surface);
  color:var(--ink);
}}

.lightbox__content {{
  max-width:90vw;
  max-height:85vh;
  display:flex;
  flex-direction:column;
  align-items:center;
  gap:20px;
}}

.lightbox__img {{
  max-width:100%;
  max-height:70vh;
  border-radius:var(--radius);
  border:1px solid var(--border);
  box-shadow:0 24px 60px rgba(0,0,0,0.5);
}}

.lightbox__info {{
  text-align:center;
}}

.lightbox__info h3 {{
  font-family:'Fraunces',serif;
  font-weight:400;
  font-size:22px;
  color:var(--ink);
  margin-bottom:4px;
}}

.lightbox__info p {{
  font-family:'JetBrains Mono',monospace;
  font-size:12px;
  color:var(--ink-dim);
}}

/* ── Footer ──────────────────────────────────────────────── */

footer {{
  text-align:center;
  padding:40px 32px;
  border-top:1px solid var(--border);
  color:var(--ink-faint);
  font-size:13px;
}}

footer code {{
  font-family:'JetBrains Mono',monospace;
  color:var(--ink-dim);
  background:var(--surface);
  padding:2px 8px;
  border-radius:4px;
}}

/* ── Responsive ──────────────────────────────────────────── */

@media (max-width:640px) {{
  header {{ padding:56px 20px 36px; }}
  .filter-bar {{ padding:24px 20px; }}
  .gallery {{ padding:32px 20px 60px; gap:20px; }}
  .lightbox {{ padding:20px; }}
}}

@media (prefers-reduced-motion:reduce) {{
  * {{ animation:none !important; transition:none !important; }}
  html {{ scroll-behavior:auto; }}
}}
</style>
</head>
<body>

<header>
  <div class="eyebrow">Procedural Art Exhibition</div>
  <h1>Generative <em>Gallery</em></h1>
  <div class="summary">
    <span>seed <b>{seed}</b></span>
    <span><b>{n_total}</b> pieces</span>
    <span><b>{n_techniques}</b> techniques</span>
    <span><b>{width}×{height}</b></span>
  </div>
</header>

<nav class="filter-bar" id="filterBar">
  {pills}
</nav>

<main class="gallery" id="gallery">
  {cards}
</main>

<footer>
  Generated with <code>artgen.py --gallery</code> · {year}
</footer>

<div class="lightbox" id="lightbox">
  <button class="lightbox__close" id="lbClose">&times;</button>
  <div class="lightbox__content">
    <img class="lightbox__img" id="lbImg" src="" alt=""/>
    <div class="lightbox__info">
      <h3 id="lbTitle"></h3>
      <p id="lbMeta"></p>
    </div>
  </div>
</div>

<script>
// Filter
const pills = document.querySelectorAll('.pill');
const plates = document.querySelectorAll('.plate');
pills.forEach(pill => {{
  pill.addEventListener('click', () => {{
    pills.forEach(p => p.classList.remove('active'));
    pill.classList.add('active');
    const filter = pill.dataset.filter;
    plates.forEach(plate => {{
      if (filter === 'all' || plate.dataset.tech === filter) {{
        plate.style.display = '';
      }} else {{
        plate.style.display = 'none';
      }}
    }});
  }});
}});

// Lightbox
const lightbox = document.getElementById('lightbox');
const lbImg = document.getElementById('lbImg');
const lbTitle = document.getElementById('lbTitle');
const lbMeta = document.getElementById('lbMeta');

plates.forEach(plate => {{
  plate.addEventListener('click', () => {{
    lbImg.src = plate.dataset.img;
    lbTitle.textContent = plate.dataset.preset;
    lbMeta.textContent = plate.dataset.techName + ' · seed ' + plate.dataset.seed;
    lightbox.classList.add('open');
  }});
  plate.addEventListener('keydown', e => {{
    if (e.key === 'Enter' || e.key === ' ') {{
      e.preventDefault();
      plate.click();
    }}
  }});
}});

function closeLightbox() {{ lightbox.classList.remove('open'); lbImg.src=''; }}
document.getElementById('lbClose').addEventListener('click', closeLightbox);
lightbox.addEventListener('click', e => {{ if (e.target === lightbox) closeLightbox(); }});
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') closeLightbox(); }});
</script>
</body>
</html>"""
