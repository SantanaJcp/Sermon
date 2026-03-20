import os
import sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jinja2 import Environment, FileSystemLoader
from lib.supabase_integration import SupabaseIntegration
from lib.pdf_generator import generate_pdf_from_html_string

TEMPLATES_DIR = Path(__file__).parent / 'templates'
OUTPUT_DIR = Path(os.environ.get('OUTPUT_DIR', '/tmp/sermon-archive'))
CHURCH_NAME = os.environ.get('CHURCH_NAME', 'Our Church')

jinja = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))

def compile_book(compilation_id: str, book_type: str):
    """Compile a full book (quarterly or annual) from approved sermons."""
    supabase = SupabaseIntegration()

    # Fetch compilation + sermons
    compilation = supabase.get_compilation(compilation_id)
    sermons = supabase.get_compilation_sermons(compilation_id)

    year = compilation['year']
    quarter = compilation.get('quarter')

    # Generate cover — quarterly vs annual use different templates
    if book_type == 'quarterly':
        cover_context = {
            'YEAR': str(year),
            'TITLE': f"Quarter {quarter}",
            'SUBTITLE': 'Quarters of Faith',
            'QUARTER': f'Q{quarter}',
        }
        cover_html = jinja.get_template('quarterly_cover.html').render(**cover_context)
    else:
        cover_context = {
            'YEAR': str(year),
            'CHURCH_NAME': CHURCH_NAME,
        }
        cover_html = jinja.get_template('annual_cover.html').render(**cover_context)

    html_parts = [cover_html]

    for sermon in sermons:
        chapter_context = {
            'artwork_url': sermon.get('art_source_url') or None,
            'sermon_title': sermon['title'],
            'date': datetime.fromisoformat(sermon['upload_date']).strftime('%B %d, %Y'),
            'summary': sermon.get('summary') or '',
            'quotes': sermon.get('quotes') or [],
        }
        html_parts.append(jinja.get_template('sermon_chapter.html').render(**chapter_context))

    # Add back matter
    html_parts.append(jinja.get_template('back_matter.html').render(YEAR=str(year), CHURCH_NAME=CHURCH_NAME))

    # Wrap each part as a proper HTML document for Playwright
    full_html = '\n\n'.join([_wrap_page(h) for h in html_parts])

    # Generate PDF
    output_dir = OUTPUT_DIR / str(year)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"quarter_{quarter}_{year}.pdf" if book_type == 'quarterly' else f"annual_{year}.pdf"
    output_path = output_dir / filename

    generate_pdf_from_html_string(full_html, str(output_path))

    # Upload to Supabase storage
    remote_path = f"compilations/{year}/{filename}"
    signed_url = supabase.upload_pdf(str(output_path), remote_path)

    # Update compilation status
    supabase.update_compilation(compilation_id, {
        'status': 'ready',
        'pdf_url': signed_url,
    })

    print(f"Compiled {book_type} book: {output_path}")
    return signed_url

def _wrap_page(html_content: str) -> str:
    """Wrap a body fragment in a full HTML document."""
    return f"<!DOCTYPE html><html><head><meta charset='UTF-8'></head><body>{html_content}</body></html>"

if __name__ == '__main__':
    import argparse
    from flask import Flask, request, jsonify
    app = Flask(__name__)

    @app.route('/compile', methods=['POST'])
    def compile_route():
        body = request.json
        result = compile_book(body['compilation_id'], body['book_type'])
        return jsonify({ 'success': True, 'url': result })

    parser = argparse.ArgumentParser()
    parser.add_argument('--dev', action='store_true')
    args = parser.parse_args()
    if args.dev:
        app.run(port=5001)
    else:
        parser.add_argument('--compilation-id', required=True)
        parser.add_argument('--book-type', required=True)
        args = parser.parse_args()
        compile_book(args.compilation_id, args.book_type)