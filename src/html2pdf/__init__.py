"""HTML presentation to PDF converter — core logic."""
import asyncio, os, tempfile
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright


async def _capture_slides(html_path: str, tmp_dir: str, width: int):
    """Open HTML, capture each slide as PNG, return list of image paths."""
    slides = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": width, "height": 800},
            device_scale_factor=2,
        )
        page = await context.new_page()

        url = html_path if html_path.startswith(("http://", "https://")) else \
              f"file://{Path(html_path).resolve()}"
        await page.goto(url, wait_until="networkidle")
        await page.wait_for_timeout(1000)

        total = await page.evaluate("""
            (() => {
                if (typeof slides !== 'undefined') return slides.length;
                const els = document.querySelectorAll('.slide');
                return els.length || 1;
            })()
        """)

        if total == 1:
            # No slide structure — full-page screenshot
            out = os.path.join(tmp_dir, "slide_1.png")
            await page.screenshot(path=out, full_page=True)
            slides.append(out)
        else:
            for i in range(total):
                await page.evaluate(f"showSlide({i})")
                await page.wait_for_timeout(300)

                bbox = await page.evaluate(f"""() => {{
                    const s = document.querySelectorAll('.slide')[{i}];
                    if (!s) return null;
                    const r = s.getBoundingClientRect();
                    return {{x: r.x, y: r.y, width: r.width, height: r.height}};
                }}""")
                if not bbox or bbox["width"] == 0:
                    continue

                out = os.path.join(tmp_dir, f"slide_{i+1}.png")
                await page.screenshot(path=out, clip=bbox)
                slides.append(out)

        await browser.close()

    return slides


def _images_to_pdf(image_paths: list, output_pdf: str):
    """Stitch screenshots into a multi-page PDF with dark background."""
    images = [Image.open(p).convert("RGB") for p in image_paths]
    images[0].save(output_pdf, save_all=True, append_images=images[1:], quality=92)
    return output_pdf


def convert(html_path: str, output_pdf: str = None, width: int = 1080):
    """
    Convert an HTML presentation to PDF.

    Args:
        html_path: Path or URL to the HTML file.
        output_pdf: Output PDF path.  Defaults to input name + .pdf.
        width: Screenshot width in CSS pixels (default 1080).

    Returns:
        Path to the generated PDF.
    """
    if output_pdf is None:
        output_pdf = str(Path(html_path).with_suffix(".pdf"))

    tmp = tempfile.mkdtemp(prefix="html2pdf_")

    try:
        slides = asyncio.run(_capture_slides(html_path, tmp, width))
        if not slides:
            raise RuntimeError("No slides captured")

        _images_to_pdf(slides, output_pdf)
        return output_pdf

    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
