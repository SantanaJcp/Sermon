import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

def test_wrap_page_adds_html_document():
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'workers'))
    from pdf_compiler import _wrap_page
    result = _wrap_page("<div>Hello</div>")
    assert result.startswith("<!DOCTYPE html>")
    assert "<div>Hello</div>" in result
    assert result.endswith("</html>")

def test_compile_book_generates_pdf(monkeypatch):
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'workers'))
    import pdf_compiler as compiler

    mock_supabase = MagicMock()
    mock_supabase.get_compilation.return_value = {'id': '123', 'year': 2026, 'quarter': 1, 'type': 'quarterly'}
    mock_supabase.get_compilation_sermons.return_value = []
    mock_supabase.upload_pdf.return_value = 'https://signed-url'

    monkeypatch.setattr(compiler, 'SupabaseIntegration', lambda: mock_supabase)

    with patch.object(compiler, 'generate_pdf_from_html_string') as mock_pdf:
        result = compiler.compile_book('123', 'quarterly')
        mock_pdf.assert_called_once()
        assert result == 'https://signed-url'