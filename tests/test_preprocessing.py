"""
Unit tests for text preprocessing functions.
"""
from src.preprocessing import clean_text, extract_handles

def test_clean_text_html_entities():
    raw = "@sprintcare &amp; how do you propose we do that? &lt;3"
    expected = "@sprintcare & how do you propose we do that? <3"
    assert clean_text(raw) == expected

def test_clean_text_whitespace():
    raw = "  Hello   world \n\n  This is   a test  "
    expected = "Hello world\nThis is a test"
    assert clean_text(raw) == expected

def test_extract_handles():
    text = "Hey @sprintcare, thanks for replying! CC: @AppleSupport"
    handles = set(extract_handles(text))
    assert handles == {"@sprintcare", "@AppleSupport"}
