"""
A checked list  ->  out/<name>_from_list_pages.csv   (websites named on "best of" pages)

Some results of a Google search are not companies. They are pages about companies: a blog post
of the best coffee roasters in Seattle, a guide, a directory. You would never email them, but
each one links to the companies you are looking for. This script opens those pages, collects
every website they link to, and keeps the ones that are not in your list yet. Then you check
the new file the same way you checked the first one.

    python3 list_pages.py checked.csv --name coffee               rows whose reason starts with MEDIA
    python3 list_pages.py checked.csv --name coffee --label "LIST PAGE"
    python3 list_pages.py checked.csv --name coffee --all-no      every row marked no

It reads the pages from this computer. It uses no Serper credits and no paid service.
Standard library only.
"""
import argparse, csv, re, ssl, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

from common import HERE, OUT, root_domain, skip_set, skipped

AGENT = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) '
         'Chrome/126.0 Safari/537.36')
LINK = re.compile(r'<a\s[^>]*?href\s*=\s*["\'](https?://[^"\'#\s>]+)', re.I)


def fetch(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': 'text/html,*/*'})
        with urllib.request.urlopen(req, timeout=20, context=ssl.create_default_context()) as r:
            if 'html' not in (r.headers.get('Content-Type') or 'html'):
                return None
            return r.read(3_000_000).decode('utf-8', 'replace')
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description='Collect the websites that list pages link to.')
    ap.add_argument('csv', help='your checked list (the file the website check wrote)')
    ap.add_argument('--name', required=True, help='the same short name you gave run_searches.py')
    ap.add_argument('--label', default='MEDIA', help='use rows whose reason starts with this word (default MEDIA)')
    ap.add_argument('--all-no', action='store_true', help='use every row marked no, whatever its reason')
    ap.add_argument('--have', action='append', default=[], help='another CSV of websites you already have (can repeat)')
    a = ap.parse_args()

    with open(a.csv, newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit('That file has no rows.')
    cols = rows[0].keys()
    for need in ('found_url', 'fit'):
        if need not in cols:
            sys.exit(f'No "{need}" column in {a.csv}. This step needs a list from run_searches.py that the website check has marked.')
    reason_col = 'fit_reason' if 'fit_reason' in cols else None
    have = {r.get('root_domain') or root_domain(r.get('website', '')) for r in rows}
    for extra in [str(OUT / f'{a.name}.csv')] + a.have:
        try:
            with open(extra, newline='') as f:
                have |= {r.get('root_domain') or root_domain(r.get('website', '')) for r in csv.DictReader(f)}
        except FileNotFoundError:
            pass
    skip = skip_set()

    no_rows = [r for r in rows if r['fit'].strip().lower() == 'no' and r['found_url'].startswith('http')]
    if a.all_no:
        pages = no_rows
    else:
        if not reason_col:
            sys.exit('No fit_reason column, so the label cannot be read. Use --all-no.')
        pages = [r for r in no_rows if r[reason_col].strip().upper().startswith(a.label.upper())]
    print(f'{len(rows):,} rows · {len(no_rows):,} marked no · {len(pages):,} pages to open'
          + ('' if a.all_no else f' (reason starts with "{a.label}")'))
    if not pages:
        sys.exit('Nothing to open. Check the label, or use --all-no.')

    found, read = {}, 0
    with ThreadPoolExecutor(30) as pool:
        for r, html in zip(pages, pool.map(lambda r: fetch(r['found_url']), pages)):
            if not html:
                continue
            read += 1
            own = root_domain(r['found_url'])
            for link in set(LINK.findall(html)):
                d = root_domain(link)
                if d and d != own and d not in have and not skipped(d, skip):
                    found.setdefault(d, set()).add(r['found_url'])

    OUT.mkdir(exist_ok=True)
    out = OUT / f'{a.name}_from_list_pages.csv'
    with out.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['title', 'website', 'root_domain', 'found_url', 'found_title', 'pages_linking'])
        for d, p in sorted(found.items(), key=lambda t: (-len(t[1]), t[0])):
            w.writerow([d, 'https://' + d, d, sorted(p)[0], '', len(p)])
    print(f'{read:,} of {len(pages):,} pages could be read · they link to {len(found):,} websites that are not in your list')
    print(f'Wrote {out.relative_to(HERE)}. These are not checked yet: most will not be a fit. '
          f'Run the same website check on this file.')


if __name__ == '__main__':
    main()
