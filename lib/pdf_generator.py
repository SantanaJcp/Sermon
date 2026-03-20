import os
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

def generate_pdf_from_html_string(html: str, output_path: str) -> str:
    """Generate PDF from HTML string using Playwright."""
    async def _generate():
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            try:
                page = await browser.new_page()
                await page.set_content(html, base_url="file://")
                await page.pdf(
                    path=output_path,
                    format='A4',
                    landscape=True,
                    margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'},
                    print_background=True,
                )
            finally:
                await browser.close()

    asyncio.run(_generate())
    return output_path