# html2pdf

Convert HTML presentations (browsable slide decks) into clean, mobile-friendly PDFs.

No more white lines between slides.  No LibreOffice dependency.  
Each slide is captured natively in the browser, then assembled directly into a multi-page PDF.

```
  HTML presentation           Multi-page PDF
  ┌──────────────┐           ┌──────────────┐
  │  Slide 1     │  ──▶     │  Page 1      │
  │  Slide 2     │           │  Page 2      │
  │  Slide 3     │           │  Page 3      │
  │  ...         │           │  ...         │
  └──────────────┘           └──────────────┘
```

## Quick start

```bash
# 1. Install
pip install html2pdf
playwright install chromium

# 2. Convert
html2pdf presentation.html result.pdf

# From a URL
html2pdf https://example.com/slides.html slides.pdf

# Custom width (default 1080px)
html2pdf presentation.html -w 1440
```

## How it works

1. Playwright opens the HTML in a headless Chromium browser
2. Each slide is activated and captured as a PNG screenshot (2× retina)
3. Screenshots are stitched directly into a multi-page PDF via Pillow
4. No PPTX, no LibreOffice — just clean PDF output

## Installation

```bash
pip install html2pdf
playwright install chromium
```

Requirements: Python 3.9+

## Docker

```bash
docker build -t html2pdf .
docker run --rm -v $(pwd):/work html2pdf input.html output.pdf
```

## Use as a library

```python
from html2pdf import convert

convert("presentation.html", "output.pdf", width=1080)
```

## Why not LibreOffice / wkhtmltopdf?

- **LibreOffice** renders CSS animations, transforms, and modern web features unreliably
- **wkhtmltopdf** is unmaintained and chokes on flexbox/grid
- **Playwright** uses a real Chromium — what you see in the browser is what you get in the PDF

## License

MIT
