"""Shared by run_searches.py and list_pages.py. Standard library only."""
import os
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / 'out'

# Country endings where the company name is the third part from the end: example.co.uk
_SECOND = {'co', 'com', 'org', 'net', 'gov', 'edu', 'ac'}

# Shared addresses: every shop on one of these has its own name in front (bluebird.square.site), so the
# part in front is kept. Without this, every shop on square.site would collapse into one row.
# In our coffee run, 49 different shops were on square.site alone.
SHARED_HOSTS = {'square.site', 'myshopify.com', 'mybigcommerce.com', 'company.site', 'toast.site', 'wixsite.com',
                'wordpress.com', 'blogspot.com', 'weebly.com', 'godaddysites.com', 'squarespace.com', 'webflow.io',
                'netlify.app', 'github.io', 'carrd.co', 'bigcartel.com'}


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
    """https://shop.example.com/page -> example.com   ·   https://www.example.co.uk/x -> example.co.uk
    https://bluebird.square.site/menu -> bluebird.square.site (a shared address keeps the name in front)"""
    host = (url or '').split('//')[-1].split('/')[0].split('?')[0].split('#')[0].split('@')[-1].split(':')[0].lower().strip('.')
    if host.startswith('www.'):
        host = host[4:]
    parts = [p for p in host.split('.') if p]
    if len(parts) < 2 or not all(c.isalnum() or c in '-.' for c in host):
        return ''
    if len(parts) >= 3 and parts[-2] in _SECOND and len(parts[-1]) == 2:
        return '.'.join(parts[-3:])
    if len(parts) >= 3 and '.'.join(parts[-2:]) in SHARED_HOSTS:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:])


def skipped(domain, skip):
    """On the skip list, either itself or the shared address it sits on (shop.myshopify.com -> myshopify.com)."""
    return domain in skip or '.'.join(domain.split('.')[-2:]) in skip


def read_lines(path):
    """A text file as a list of lines, without blanks and # notes."""
    p = Path(path)
    if not p.exists():
        return []
    return [l.strip() for l in p.read_text().splitlines() if l.strip() and not l.lstrip().startswith('#')]


def skip_set():
    return {l.lower() for l in read_lines(HERE / 'skip.txt')}
