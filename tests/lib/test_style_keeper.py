import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

def test_get_current_style_prompt_returns_stored():
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from lib.style_keeper import StyleKeeper

    mock_supabase = MagicMock()
    mock_supabase.client.table.return_value.select.return_value.eq.return_value.execute.return_value = {
        'data': [{'style_prompt_text': 'Stored prompt'}]
    }

    with patch('lib.style_keeper.StyleKeeper.__init__', lambda self: setattr(self, 'supabase', mock_supabase)):
        sk = StyleKeeper()
        sk.supabase = mock_supabase
        result = sk.get_current_style_prompt(1, 2026)
        assert result == 'Stored prompt'

def test_get_current_style_prompt_falls_back_to_default():
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from lib.style_keeper import DEFAULT_STYLE_PROMPT, StyleKeeper

    mock_supabase = MagicMock()
    mock_supabase.client.table.return_value.select.return_value.eq.return_value.execute.return_value = {'data': []}
    mock_supabase.client.table.return_value.select.return_value.order.return_value.limit.return_value.execute.return_value = {'data': []}

    sk = StyleKeeper()
    sk.supabase = mock_supabase
    result = sk.get_current_style_prompt(1, 2026)
    assert result == DEFAULT_STYLE_PROMPT