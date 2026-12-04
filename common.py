"""Shared by run_searches.py and list_pages.py. Standard library only."""
import os
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / 'out'

# Country endings where the company name is the third part from the end: example.co.uk
_SECOND = {'co', 'com', 'org', 'net', 'gov', 'edu', 'ac'}


def load_env():
    """Read KEY=value lines from .env in this folder. Values already in the environment win."""
    f = HERE / '.env'
    if f.exists():
        for line in f.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                k, v = line.split('=', 1)
                if v.strip():
                    os.environ.setdefault(k.strip(), v.strip())


def root_domain(url):
    """https://shop.example.com/page -> example.com   ·   https://www.example.co.uk/x -> example.co.uk"""
    host = (url or '').split('//')[-1].split('/')[0].split('?')[0].split('#')[0].split('@')[-1].split(':')[0].lower().strip('.')
    if host.startswith('www.'):
        host = host[4:]
    parts = [p for p in host.split('.') if p]
    if len(parts) < 2 or not all(c.isalnum() or c in '-.' for c in host):
        return ''
    if len(parts) >= 3 and parts[-2] in _SECOND and len(parts[-1]) == 2:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:])


def read_lines(path):
    """A text file as a list of lines, without blanks and # notes."""
    p = Path(path)
    if not p.exists():
        return []
    return [l.strip() for l in p.read_text().splitlines() if l.strip() and not l.lstrip().startswith('#')]


def skip_set():
    return {l.lower() for l in read_lines(HERE / 'skip.txt')}
