# Changelog

All notable changes to **QR & Barcode Studio** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-03-19

### 🎉 Initial Release by 7Sindhu Team

---

### Architecture

- Single-file application — all UI and logic in `app.py`
- Class-based structure: `CodeGeneratorApp` owns all state and widgets
- Helper classes: `ColorSwatch` (clickable color picker button), `AnimatedButton` (hover-animated button), `StyledCombo` (themed combobox)
- Left sidebar with scrollable canvas — accommodates all controls without clipping
- Right preview panel — canvas-based image display with soft shadow rendering
- `ttk.Notebook` tab switcher — separates QR Code and Barcode settings cleanly
- `ttk.Style` theming — all `ttk` widgets styled to match the dark palette via `clam` theme

---

### ✨ Features Added

#### ◈ QR Code Generation
- Powered by `qrcode[pil]` library with `StyledPilImage` factory
- **6 Module Styles** (via `qrcode.image.styles.moduledrawers`):
  - Square, Circle, Rounded, Gapped Square, Horizontal Bars, Vertical Bars
- **5 Color Masks** (via `qrcode.image.styles.colormasks`):
  - Solid Fill — custom front color + back color
  - Radial Gradient — center color, edge color, background
  - Square Gradient — center color, edge color, background
  - Horizontal Gradient — center color, edge color, background
  - Vertical Gradient — center color, edge color, background
- Color mask UI dynamically switches between solid color swatches and gradient color swatches
- **Error Correction Levels**: L (7%), M (15%), Q (25%), H (30%)
- **Box Size**: configurable 4–30 px per module via spinbox
- **Border**: configurable 0–10 quiet zone modules via spinbox
- All QR settings update live on Generate click

#### 🖼️ Logo Overlay
- Optional logo image embedded at the center of the QR code
- Supported formats: PNG, JPG, JPEG, BMP, GIF, WEBP
- Logo size slider: 10%–40% of QR code dimensions
- White padded background (6px) automatically added behind logo for readability
- Logo composited using `Image.paste()` with RGBA mask for transparency support
- Uses `Image.LANCZOS` resampling for high-quality logo scaling

#### 📊 Barcode Generation
- Powered by `python-barcode[images]` with `ImageWriter`
- **13 Supported Formats**:

| Format | Input Requirement |
|---|---|
| Code 128 | Any alphanumeric string |
| Code 39 | Any alphanumeric string |
| EAN-13 | 12–13 digits |
| EAN-8 | 7–8 digits |
| EAN-14 | 13–14 digits |
| UPC-A | 11–12 digits |
| ISBN-13 | 12–13 digits |
| ISBN-10 | 9–10 digits |
| ISSN | 7–8 digits |
| ITF | Even number of digits |
| GS1-128 | Any alphanumeric string |
| Codabar | Any alphanumeric string |
| PZN | 6–7 digits |

- Dynamic input hint — label below format selector updates to show required input format per barcode type
- Barcode rendered to in-memory `BytesIO` buffer, then loaded as PIL image (no temp files)

#### 💾 Export
- Save generated image as **PNG** or **JPEG**
- File dialog with format filter
- Status bar updates with saved filename on success

---

### 🎨 UI & Design

#### Color Palette
| Token | Hex | Usage |
|---|---|---|
| `BG` | `#0d1117` | App background |
| `PANEL` | `#161b22` | Sidebar + panels |
| `CARD` | `#1c2333` | Header bar |
| `CARD2` | `#21262d` | Canvas frame, status bar |
| `ACCENT` | `#e94560` | Primary accent, active tab, section headers |
| `ACCENT2` | `#7c3aed` | Save button, version badge |
| `TEXT` | `#f0f6fc` | Primary text |
| `SUBTEXT` | `#8b949e` | Labels, hints, secondary text |
| `ENTRY_BG` | `#0d1117` | Input field backgrounds |
| `BORDER` | `#30363d` | Borders, dividers |
| `SUCCESS` | `#3fb950` | Success status dot |
| `BTN_HV` | `#ff6b6b` | Generate button hover |

#### Header Bar
- Accent top bar — 3px `#e94560` stripe at very top
- App icon `◈` in accent color
- Title: "QR & Barcode Studio" in bold
- Subtitle: "Generate · Style · Export"
- Version badge: `v2.0` pill in `#7c3aed`
- Team credit: "by 7Sindhu Team" right-aligned in italic

#### Sidebar
- Scrollable via `tk.Canvas` + `ttk.Scrollbar` + mouse wheel binding
- Canvas window resizes with sidebar width via `<Configure>` binding
- Section headers with `▸` arrow prefix and horizontal rule divider
- Consistent row layout: 14px-wide label + expanding widget

#### Preview Canvas
- Placeholder state: dot grid background + dashed border + centered `◈` icon + hint text
- Generated state: image centered on canvas with soft drop shadow
  - Shadow: `RGBA(0,0,0,120)` layer with `GaussianBlur(radius=6)`, offset by 2px
- Canvas size: 400×400 px, image thumbnailed to 380×380 max

#### Color Swatches
- `ColorSwatch` widget: label + colored button that opens `colorchooser.askcolor()`
- Highlighted border using `highlightthickness=2` + `highlightbackground=BORDER`
- Dynamically shown/hidden based on selected color mask type

#### Animated Buttons
- `AnimatedButton` class: `<Enter>` → hover color, `<Leave>` → base color
- Generate button: `#e94560` → `#ff6b6b` on hover
- Save button: `#7c3aed` → `#9d5cf6` on hover

#### Status Bar
- Colored dot indicator: grey (idle), red (error), green (success)
- Italic status message via `tk.StringVar`

---

### 🔧 Technical Details

- `StyledPilImage` used as `image_factory` for all styled QR rendering
- Color mask objects constructed fresh on each Generate call with current swatch values
- `hex_to_rgb()` helper converts `#rrggbb` strings to `(r, g, b)` tuples for qrcode API
- Barcode written to `io.BytesIO()` — avoids writing temp files to disk
- `Image.thumbnail()` used for non-destructive resize (preserves aspect ratio)
- `ImageFilter.GaussianBlur(6)` applied to RGBA shadow layer before compositing
- `ttk.Style` configured once in `_apply_theme()` at startup — applies globally to all `ttk` widgets
- Combobox dropdown colors set via `root.option_add()` for Listbox sub-widget theming
- Mouse wheel scroll bound to `<MouseWheel>` on the entire canvas (`bind_all`) for sidebar scrolling

---

### 📦 Dependencies

| Package | Purpose |
|---|---|
| `qrcode[pil]` | QR code generation with styled image support |
| `python-barcode[images]` | Barcode generation with PIL image writer |
| `Pillow` | Image processing, compositing, export |

---

## [Unreleased]

### Planned
- [ ] Batch generation from CSV input
- [ ] QR code scanner / decoder tab
- [ ] Animated GIF QR codes
- [ ] Copy to clipboard button
- [ ] Custom quiet zone color
- [ ] Round corner QR codes
- [ ] SVG export support
- [ ] Recent history panel

---

*Maintained by [7Sindhu Team](https://github.com/7Sindhu)*
