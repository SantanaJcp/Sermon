# lib/keepbox.py
"""
Keepsake box assembly: generates pastoral letter PDFs with family name mail merge,
and creates a printable manifest of box contents for the print shop.
"""
import os
import sys
from pathlib import Path

# Add project root to path (parent of lib/)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jinja2 import Environment, FileSystemLoader
from lib.pdf_generator import generate_pdf_from_html_string

# Templates are in workers/templates relative to project root
PROJECT_ROOT = Path(__file__).parent.parent
TEMPLATES_DIR = PROJECT_ROOT / 'workers' / 'templates'
CHURCH_NAME = os.environ.get('CHURCH_NAME', 'Our Church')
PASTOR_NAME = os.environ.get('PASTOR_NAME', 'Pastor')

LETTER_CONTENT = """We are grateful for your family's faithful partnership in ministry this year.
As you gather around God's Word week after week, we pray these pages would be a lasting
reminder of the truths declared and the grace extended. May this archive be a treasured
keepsake for generations to come."""

jinja = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))

def _wrap_page(html_content: str) -> str:
    """Wrap a body fragment in a full HTML document."""
    return f"<!DOCTYPE html><html><head><meta charset='UTF-8'></head><body>{html_content}</body></html>"

def generate_pastoral_letter(family_name: str, year: int) -> str:
    """Generate a personalized pastoral letter PDF for one family."""
    context = {
        'FAMILY_NAME': family_name,
        'YEAR': str(year),
        'CHURCH_NAME': CHURCH_NAME,
        'PASTOR_NAME': PASTOR_NAME,
        'LETTER_CONTENT': LETTER_CONTENT,
    }
    html = jinja.get_template('pastoral_letter.html').render(**context)
    wrapped = _wrap_page(html)
    output_path = Path('/tmp/sermon-archive') / str(year) / f"letter_{family_name.replace(' ', '_')}.pdf"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    generate_pdf_from_html_string(wrapped, str(output_path))
    return str(output_path)

def generate_keepbox_manifest(families: list[str], year: int, best_art_title: str) -> dict:
    """Generate a manifest dict for all families' keepsake boxes."""
    return {
        'year': year,
        'families': [
            {
                'family_name': name,
                'contents': {
                    'annual_book': f"annual_{year}.pdf",
                    'bookmark': True,
                    'art_print': best_art_title,
                    'pastoral_letter': f"letter_{name.replace(' ', '_')}.pdf",
                }
            }
            for name in families
        ]
    }