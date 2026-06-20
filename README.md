# 🎨 svg-wallpaper-generator

A dependency-free procedural art generator that produces **scalable vector wallpapers** in SVG format. Four generative techniques, multiple curated palettes, and resolution presets from preview all the way to 4K — all from a single Python script with **zero external dependencies**.

![Truchet Mosaic](examples/truchet.svg)
![Flow Field](examples/flowfield.svg)
![Procedural Landscape](examples/landscape.svg)

## Features

- **Zero dependencies** — runs on any Python 3.8+ with only the standard library
- **True 2K / 4K output** — vector SVG stays sharp at any resolution, no pixelation
- **Four generative techniques:**
  | Technique | Description |
  |-----------|-------------|
  | 🌀 **Truchet Mosaic** | Geometric tiles with randomized arc orientations forming flowing patterns |
  | 🌊 **Flow Field** | Particle streams drifting through a trigonometric noise field |
  | 🏔️ **Procedural Landscape** | Fractal midpoint-displacement mountains with gradient sunset skies |
  | 🔆 **Mandala** | Radial-symmetry decorative patterns with rotating wedges |
- **Curated presets** — hand-tuned color palettes and parameters for each technique
- **Reproducible** — fixed seeds produce identical output every time
- **Gallery mode** — generates a browsable HTML index alongside the SVGs

## Quick start

```bash
# Generate a curated wallpaper gallery at 2K (2560×1440)
python artgen.py --wallpaper --gallery

# Generate at 4K
python artgen.py --res 4k --gallery

# Open the gallery in your browser
open output/gallery_*/index.html      # macOS
xdg-open output/gallery_*/index.html  # Linux
```

## Usage

```
python artgen.py [options]

Options:
  --seed SEED       Random seed for reproducible output
  --gallery         Render the curated preset gallery (recommended)
  --all             Render one piece per technique (collection)
  --res RES         Output resolution: preview, square, 1080p, 2k, 4k
  --wallpaper       Shortcut for --res 2k (2560×1440)
  --out DIR         Output directory (default: output)
```

### Examples

```bash
# Reproducible 2K gallery with a known seed
python artgen.py --wallpaper --gallery --seed 42

# Quick preview (fast, small files)
python artgen.py --gallery

# Full HD collection of all four techniques
python artgen.py --res 1080p --all

# 4K wallpapers with a specific seed
python artgen.py --res 4k --gallery --seed 7
```

## Techniques

### 🌀 Truchet Mosaic
Each grid cell contains two quarter-arcs in one of two orientations. When tiles are placed randomly, neighboring arcs join into continuous flowing curves, loops, and tunnels. By varying tile size, stroke weight, and accent ratio, you get everything from subtle Islamic-geometric mosaics to bold minimalist compositions.

### 🌊 Flow Field
Thousands of particles are dropped onto a canvas and traced through a vector field built from layered sine/cosine functions. Where the field converges, trails bunch into dense streams; where it diverges, they fan out into mist. The result is organic, liquid-looking texture reminiscent of wind maps or ink in water.

### 🏔️ Procedural Landscape
Terrain is generated using the classic **midpoint displacement** algorithm: start with a line segment, repeatedly displace each midpoint by a random amount scaled down each iteration. Multiple layers are stacked from back to front with increasing darkness, producing atmospheric depth. A multi-stop gradient sky and a glowing sun complete the scene.

### 🔆 Mandala
A single radial "wedge" of shapes (circles, ellipses, lines, triangles) is designed and then rotated *N* times around the center, where *N* is the symmetry order (6, 8, 10, 12, or 16). Each ring uses a hue-shifted color, creating harmonious concentric patterns.

## How resolution scaling works

All techniques scale their internal parameters (stroke widths, particle counts, element sizes, tile sizes) proportionally to the output dimensions. This means a flow field looks just as dense and detailed at 4K as it does at preview size — the generator compensates automatically. The output is vector SVG, so even at 4K the file is resolution-independent (it renders crisply at any display size).

## Output

Each run creates a timestamped directory under `output/`:

```
output/
└── gallery_20260101_120000/
    ├── index.html                    # Browsable gallery
    ├── truchet_1_navy_ve_gold.svg
    ├── truchet_2_graphite_minimal.svg
    ├── flowfield_1_sunrise.svg
    ├── landscape_1_crimson_dusk.svg
    └── ...
```

SVG files can be:
- Set directly as desktop wallpapers (macOS/Windows/Linux support SVG)
- Converted to PNG/JPG with any image viewer or `rsvg-convert` / `inkscape`
- Scaled to any size without quality loss

## Using SVGs as wallpapers

- **macOS:** SVG wallpapers are supported natively in recent versions
- **Windows:** Use a tool like *Wallpaper Engine*, or convert to PNG first
- **Linux (GNOME):** `gsettings set org.gnome.desktop.background picture-uri "file:///path/to/image.svg"`
- **Convert to PNG:** `rsvg-convert -w 2560 input.svg -o output.png`

## Contributing

Contributions are welcome! Ideas for new techniques or presets:

- Voronoi cell mosaics
- L-system fractals
- Wave interference patterns
- New curated color palettes

Please open an issue to discuss new features before submitting a pull request.

## License

[MIT](LICENSE) — free to use, modify, and share. Generated artwork is yours to keep.
