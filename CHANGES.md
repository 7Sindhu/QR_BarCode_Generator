# 📋 CHANGES — QR & Barcode Studio

All notable changes to **QR & Barcode Studio** are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/).

Developed by **7Sindhu Team**

---

## [2.0.0] — Current Release

### ✅ Added

#### 📱 QR Code Generator
- 6 module styles: Square, Circle, Rounded, Gapped Square, Horizontal Bars, Vertical Bars
- 5 color masks: Solid, Radial Gradient, Square Gradient, Horizontal Gradient, Vertical Gradient
- Logo overlay with adjustable size slider (10–40%)
- Error correction levels: L / M / Q / H
- Adjustable box size (4–30) and border (0–10)
- Color pickers for front/back (solid) and center/edge/background (gradient)

#### 🔢 Barcode Generator
- 13 barcode formats: Code128, Code39, EAN-13, EAN-8, EAN-14, UPC-A, ISBN-13, ISBN-10, ISSN, ITF, GS1-128, Codabar, PZN
- Format-specific input hints (digit count requirements)

#### 🎨 UI
- Dark theme: `#0d1117` background, `#e94560` / `#7c3aed` accents
- Scrollable sidebar with canvas scroll binding
- Live preview canvas (400×400) with dot-grid placeholder
- Soft shadow rendering on generated codes
- Animated buttons with hover color transitions
- Status bar with dot indicator (ready / generating / success / error)
- Centered window on launch

#### 💾 Export
- Save as PNG or JPEG via native file dialog

---

## [1.0.0] — Initial Release

### ✅ Added
- Basic QR code generation with solid colors
- Basic barcode generation (Code128, EAN-13)
- Simple Tkinter UI
