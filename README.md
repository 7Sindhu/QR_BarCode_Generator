<div align="center">

# ◈ QR & Barcode Studio

### *Generate. Style. Export.*

**Version 2.0** &nbsp;|&nbsp; **Developed by 7Sindhu Team**

[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)](https://python.org)
[![Tkinter](https://img.shields.io/badge/UI-Tkinter-lightgrey)](https://docs.python.org/3/library/tkinter.html)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-orange)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

**QR & Barcode Studio** is a free, open-source QR code and barcode generator with a fully styled dark-theme desktop UI built with Python + Tkinter.
Generate, customize, and export codes with gradient colors, logo overlays, and multiple module styles.

</div>

---

## ✨ Features

### 📱 QR Code Generator
| Feature | Description |
|---|---|
| Error Correction | L / M / Q / H levels |
| Module Styles | Square, Circle, Rounded, Gapped Square, Horizontal Bars, Vertical Bars |
| Color Masks | Solid, Radial Gradient, Square Gradient, Horizontal Gradient, Vertical Gradient |
| Logo Overlay | Embed any PNG/JPG logo with adjustable size (10–40%) |
| Box Size & Border | Fully adjustable |

### 🔢 Barcode Generator
- 13 barcode formats: Code128, Code39, EAN-13, EAN-8, EAN-14, UPC-A, ISBN-13, ISBN-10, ISSN, ITF, GS1-128, Codabar, PZN
- Format-specific input hints

### 🎨 UI
- Dark theme with accent colors (`#e94560` red, `#7c3aed` purple)
- Scrollable sidebar with live preview canvas
- Soft shadow rendering on preview
- Animated generate/save buttons with hover effects
- Status bar with live feedback

### 💾 Export
- Save as PNG or JPEG
- Native save dialog

---

## 🚀 Getting Started

### Prerequisites
- **Python** ≥ 3.9
- `pip`

### Installation

```bash
git clone https://github.com/7Sindhu/QR_BarCode_Generator.git
cd QR_BarCode_Generator
pip install -r requirements.txt
python app.py
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `qrcode[pil]` | QR code generation with styled image factory |
| `python-barcode[images]` | Barcode generation |
| `Pillow` | Image processing, logo overlay, export |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Made with ◈ by **7Sindhu Team**

◈ **QR & Barcode Studio** — Generate. Style. Export.

</div>
