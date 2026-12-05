"""
searches.txt  ->  out/<name>.csv   (one row per website)

Sends every search in searches.txt to Serper's Google Search API, goes through every page of
results until Google runs out, and keeps one row per website (root domain).

    python3 run_searches.py --name coffee --estimate      what it can cost, spends nothing
    python3 run_searches.py --name coffee --limit 3       a trial: the first 3 searches only
    python3 run_searches.py --name coffee                 every search
    python3 run_searches.py --name coffee --pass 2        ask every search again, keep only new websites

Safe to stop and run again: every page is saved the moment it arrives, and a search that
finished is never paid for twice. Standard library only.
"""
import argparse, csv, json, os, random, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

from common import HERE, OUT, load_env, read_lines, root_domain, skip_set, skipped

URL = 'https://google.serper.dev/search'
LIKELY_CREDITS = (12, 20)     # credits one search used in our coffee run (see README). Yours can differ.
PAGE_FIELDS = ['pass', 'query', 'page', 'position', 'root_domain', 'link', 'title']
LIST_FIELDS = ['title', 'website', 'root_domain', 'found_url', 'found_title', 'query', 'page', 'pass', 'times_found']


class Stop(Exception):
    pass


def main():
    ap = argparse.ArgumentParser(description='Build a list of websites from Google Search.')
    ap.add_argument('--name', required=True, help='a short name for this list; files land in out/<name>...')
    ap.add_argument('--searches', default=str(HERE / 'searches.txt'), help='one search per line')
    ap.add_argument('--estimate', action='store_true', help='show what it can cost, then stop')
    ap.add_argument('--limit', type=int, default=0, help='only the first N searches')
    ap.add_argument('--pass', dest='pass_no', type=int, default=1, help='2 or more: ask every search again')
    ap.add_argument('--max-pages', type=int, default=30, help='most pages for one search (default 30)')
    ap.add_argument('--max-credits', type=int, default=0, help='stop this command after about this many credits')
    ap.add_argument('--country', default='us', help='Google country code (default us)')
    ap.add_argument('--yes', action='store_true', help='do not ask before spending')
    a = ap.parse_args()

    load_env()
    searches = list(dict.fromkeys(' '.join(s.split()) for s in read_lines(a.searches)))
    if not searches:
        sys.exit(f'No searches in {a.searches}. Put one search per line.')
    if a.limit:
        searches = searches[:a.limit]
    skip = skip_set()
    OUT.mkdir(exist_ok=True)
    pages_path, done_path = OUT / f'{a.name}_pages.csv', OUT / f'{a.name}_done.tsv'
    list_path, summary_path = OUT / f'{a.name}.csv', OUT / f'{a.name}_summary.json'

    # ---- what earlier commands already did
    done = {}                                    # (pass, query) -> (pages, credits, results)
    if done_path.exists():
        for line in done_path.read_text().splitlines():
            p = line.split('\t')
            if len(p) == 5:
                done[(int(p[0]), p[1])] = (int(p[2]), int(p[3]), int(p[4]))
    todo = [q for q in searches if (a.pass_no, q) not in done]

    lo, hi = LIKELY_CREDITS
    print(f'{len(searches):,} searches in {os.path.basename(a.searches)} · pass {a.pass_no} · '
          f'{len(searches) - len(todo):,} already finished · {len(todo):,} to run')
    print(f'Cost: 1 Serper credit for each page of 10 results. Least: {len(todo):,} credits. '
          f'Likely: {len(todo) * lo:,} to {len(todo) * hi:,} (about {lo} to {hi} credits a search in our coffee run). '
          f'Most: {len(todo) * (a.max_pages + 2):,}.')
    if a.max_credits:
        print(f'This command stops at about {a.max_credits:,} credits.')
    if a.estimate:
        print('Estimate only. Nothing was spent.')
        return
    if not todo:
        print('Nothing left to run for this pass.')
        write_list(a.name, searches, skip, done)
        return
    key = os.environ.get('SERPER_API_KEY') or sys.exit('No SERPER_API_KEY. Copy .env.example to .env and put your key in it.')
    try:
        qps = float(os.environ.get('SERPER_QPS') or 50)
    except ValueError:
        qps = 50.0
    if not a.yes and input('Run it? Type yes: ').strip().lower() != 'yes':
        sys.exit('Stopped. Nothing was spent.')

    lock, pace, halt = threading.Lock(), {'next': time.monotonic(), 'qps': qps}, threading.Event()
    spent = {'credits': 0, 'why': ''}

    def ask(query, page):
        """One page of results. Returns (results, credits). Raises Stop when the key is refused."""
        body = json.dumps({'q': query, 'gl': a.country, 'hl': 'en', 'page': page, 'autocorrect': False}).encode()
        for attempt in range(6):
            with lock:
                t = max(time.monotonic(), pace['next'])
                pace['next'] = t + 1.0 / pace['qps']
            time.sleep(max(0.0, t - time.monotonic()))
            try:
                req = urllib.request.Request(URL, data=body, headers={'X-API-KEY': key, 'Content-Type': 'application/json'})
                with urllib.request.urlopen(req, timeout=60) as r:
                    d = json.loads(r.read())
                return d.get('organic') or [], int(d.get('credits') or 1)
            except urllib.error.HTTPError as e:
                if e.code in (401, 403):
                    text = e.read().decode('utf-8', 'replace')[:200]
                    raise Stop(f'Serper refused the key or the credit ran out (HTTP {e.code}): {text}')
                if e.code == 400:
                    return [], 0
                if e.code == 429:
                    with lock:                           # too many requests: slow everything down
                        pace['qps'] = max(5.0, pace['qps'] * 0.7)
            except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
                pass
            time.sleep(min(30, 2 ** attempt + random.random()))
        return None, 0

    pages_file = pages_path.open('a', newline='')
    pages_w = csv.writer(pages_file)
    if pages_file.tell() == 0:
        pages_w.writerow(PAGE_FIELDS)
    done_file = done_path.open('a')

    def one_search(query):
        """Every page of one search. Returns (pages, credits, results) or None if it did not finish."""
        rows, credits, n = [], 0, 0
        page = 1
        while page <= a.max_pages:
            if halt.is_set():
                return None
            res, c = ask(query, page)
            if res is None:
                return None
            credits += c
            if not res:                                   # an empty page: ask once more before believing it
                res, c = ask(query, page)
                if res is None:
                    return None
                credits += c
                if not res:
                    break
            for i, r in enumerate(res, 1):
                link = r.get('link', '')
                rows.append([a.pass_no, query, page, i, root_domain(link), link, r.get('title', '')])
            n += len(res)
            page += 1
            with lock:
                spent['credits'] += c
                if a.max_credits and spent['credits'] >= a.max_credits and not halt.is_set():
                    spent['why'] = f'--max-credits {a.max_credits:,} reached'
                    halt.set()
        with lock:
            pages_w.writerows(rows)
            pages_file.flush()
            done_file.write(f'{a.pass_no}\t{query}\t{page - 1}\t{credits}\t{n}\n')
            done_file.flush()
            done[(a.pass_no, query)] = (page - 1, credits, n)
        return page - 1, credits, n

    t0, finished, failed, credits_now = time.time(), 0, 0, 0
    pool = ThreadPoolExecutor(max(1, min(len(todo), 40)))
    try:
        jobs = {pool.submit(one_search, q): q for q in todo}
        for job in as_completed(jobs):
            try:
                r = job.result()
            except Stop as e:
                spent['why'] = str(e)
                halt.set()
                r = None
            if r is None:
                failed += 1
            else:
                finished += 1
                credits_now += r[1]
            print(f'\r  searches finished: {finished}/{len(todo)} · credits: {credits_now:,} · {time.time() - t0:.0f}s   ',
                  end='', flush=True)
    except KeyboardInterrupt:
        spent['why'] = 'stopped by hand'
        halt.set()
    pool.shutdown(wait=True)
    pages_file.close()
    done_file.close()
    print()
    if spent['why']:
        print(f'STOPPED: {spent["why"]}. Everything that finished is saved. Run the same command again to carry on.')
    elif failed:
        print(f'{failed} searches did not finish (network). Run the same command again: only those are asked.')
    print(f'This command: {finished} searches, {credits_now:,} credits, {time.time() - t0:.0f} seconds.')
    write_list(a.name, searches, skip, done)


def write_list(name, searches, skip, done):
    """Rebuild out/<name>.csv and the summary from every saved page. Costs nothing."""
    pages_path, list_path, summary_path = OUT / f'{name}_pages.csv', OUT / f'{name}.csv', OUT / f'{name}_summary.json'
    if not pages_path.exists():
        return
    with pages_path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r['pass'], r['page'], r['position'] = int(r['pass']), int(r['page']), int(r['position'])
    order = {q: i for i, q in enumerate(searches)}
    rows.sort(key=lambda r: (r['pass'], order.get(r['query'], 10 ** 9), r['page'], r['position']))

    first, times, skipped = {}, {}, set()
    per_search, per_pass = {}, {}
    seen_in = {}                                          # website -> set of (pass, query) it appeared in
    for r in rows:
        d = r['root_domain']
        if not d:
            continue
        if skipped(d, skip):
            skipped.add(d)
            continue
        seen_in.setdefault(d, set()).add((r['pass'], r['query']))
        if d not in first:
            first[d] = r
            per_search[(r['pass'], r['query'])] = per_search.get((r['pass'], r['query']), 0) + 1
            per_pass[r['pass']] = per_pass.get(r['pass'], 0) + 1
    with list_path.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(LIST_FIELDS)
        for d, r in first.items():
            w.writerow([r['title'], 'https://' + d, d, r['link'], r['title'], r['query'], r['page'], r['pass'], len(seen_in[d])])

    passes = sorted({p for p, _ in done})
    table = []
    for p in passes:
        qs = [(q, v) for (pp, q), v in done.items() if pp == p]
        table.append({'pass': p, 'searches': len(qs), 'pages': sum(v[0] for _, v in qs), 'credits': sum(v[1] for _, v in qs),
                      'results': sum(v[2] for _, v in qs), 'new_websites': per_pass.get(p, 0)})
    searches_table = [{'pass': p, 'query': q, 'pages': v[0], 'credits': v[1], 'results': v[2],
                       'new_websites': per_search.get((p, q), 0)} for (p, q), v in done.items()]
    searches_table.sort(key=lambda s: (s['pass'], order.get(s['query'], 10 ** 9)))
    first_page = {}
    for r in first.values():
        first_page[r['page']] = first_page.get(r['page'], 0) + 1
    total_credits = sum(t['credits'] for t in table)
    summary = {'name': name, 'websites': len(first), 'credits': total_credits, 'skip_list_websites_dropped': len(skipped),
               'found_by_one_search_only': sum(1 for s in seen_in.values() if len(s) == 1),
               'passes': table, 'first_found_on_page': dict(sorted(first_page.items())), 'searches': searches_table}
    summary_path.write_text(json.dumps(summary, indent=1))

    print(f'\n{len(first):,} websites in {list_path.relative_to(HERE)}  ·  {total_credits:,} credits so far  ·  '
          f'{len(skipped):,} websites dropped by skip.txt')
    for t in table:
        per = f'{t["credits"] / t["new_websites"]:.1f} credits for each new website' if t['new_websites'] else 'no new websites'
        print(f'  pass {t["pass"]}: {t["searches"]:,} searches · {t["pages"]:,} pages · {t["credits"]:,} credits · '
              f'{t["results"]:,} results · {t["new_websites"]:,} new websites ({per})')
    last = [s for s in searches_table if s['pass'] == passes[-1]] if passes else []
    if len(last) >= 6:
        ranked = sorted(last, key=lambda s: -s['new_websites'] / max(1, s['credits']))
        print('  Searches that found the most new websites for each credit (latest pass):')
        for s in ranked[:3]:
            print(f'    {s["new_websites"]:>4} new · {s["credits"]:>3} credits · {s["query"]}')
        print('  And the least:')
        for s in ranked[-3:]:
            print(f'    {s["new_websites"]:>4} new · {s["credits"]:>3} credits · {s["query"]}')
        print('  (A search late in the file looks worse than it is: the searches above it already found its websites.)')
    if any(s['pages'] >= 30 for s in searches_table):
        print('  Some searches ended at the page limit. They may have had more to give: see --max-pages.')
    print(f'  Every search is in {summary_path.relative_to(HERE)}.')


if __name__ == '__main__':
    main()
