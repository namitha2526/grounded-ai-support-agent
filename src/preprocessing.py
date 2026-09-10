"""
Text preprocessing and cleaning utilities for tweet text.
"""
import re
import html

def clean_text(text):
    """
    Cleans tweet text:
    - Decodes HTML entities (e.g. &amp; -> &)
    - Normalizes multiple spaces/newlines
    - Strips leading/trailing whitespace
    
    Args:
        text (str): Raw tweet text.
        
    Returns:
        str: Cleaned tweet text.
    """
    if not isinstance(text, str):
        return ""
    
    # HTML unescape
    text = html.unescape(text)
    
    # Replace non-breaking spaces and zero-width spaces
    text = text.replace('\xa0', ' ').replace('\u200b', '')
    
    # Normalize excessive whitespace while preserving single newlines
    lines = [line.strip() for line in text.splitlines()]
    lines = [re.sub(r'[ \t]+', ' ', line) for line in lines if line]
    cleaned = '\n'.join(lines)
    
    return cleaned.strip()

def extract_handles(text):
    """
    Extracts all Twitter handles (e.g., @115712, @sprintcare) from text.
    
    Args:
        text (str): Tweet text.
        
    Returns:
        list of str: Unique handles mentioned.
    """
    if not isinstance(text, str):
        return []
    return list(set(re.findall(r'@\w+', text)))
