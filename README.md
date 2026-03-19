# ◈ QR & Barcode Studio

Developed by **7Sindhu Team**

A modern desktop application for generating styled QR codes and barcodes, built with Python and Tkinter.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey?style=flat-square)

---

## Features

- **QR Code Generation**
  - 6 module styles: Square, Circle, Rounded, Gapped Square, Horizontal Bars, Vertical Bars
  - 5 color masks: Solid, Radial Gradient, Square Gradient, Horizontal Gradient, Vertical Gradient
  - Custom front/back colors and gradient colors via color picker
  - Configurable error correction (L / M / Q / H), box size, and border
  - **Logo overlay** — embed any image at the center of the QR code with adjustable size (10–40%)

- **Barcode Generation**
  - Supports 13 formats: Code128, Code39, EAN-13, EAN-8, EAN-14, UPC-A, ISBN-13, ISBN-10, ISSN, ITF, GS1-128, Codabar, PZN
  - Format-specific input hints

- **UI**
  - Dark theme with GitHub-inspired color palette
  - Live preview with soft shadow rendering
  - Scrollable sidebar
  - Export to PNG or JPEG

---

## Screenshots

> Run the app and generate a QR code to see it in action.

---

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`:

```
qrcode[pil]
python-barcode[images]
Pillow
```

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/7Sindhu/QR_BarCode_Generator.git
cd QR_BarCode_Generator

# 2. Create and activate a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

---

## Usage

### Generating a QR Code

1. Enter your data (URL, text, etc.) in the **Data** field.
2. Select the **QR Code** tab.
3. Choose error correction level — use **H** when adding a logo (allows up to 30% obstruction).
4. Adjust box size and border as needed.
5. Pick a module style and color mask.
6. *(Optional)* Under **Logo**, click **Browse** to select an image and set its size with the slider.
7. Click **⚡ Generate**.

### Generating a Barcode

1. Enter your data in the **Data** field.
2. Select the **Barcode** tab.
3. Choose a barcode format from the dropdown. The hint below shows the expected input format.
4. Click **⚡ Generate**.

### Saving

Click **💾 Save Image** and choose PNG or JPEG as the output format.

---

## Project Structure

```
QR_BarCode_Generator/
├── app.py              # Main application
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── LICENSE             # MIT License
```

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## About

Developed and maintained by **7Sindhu Team**.
