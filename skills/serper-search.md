# Serper's Google Search API: what we know

Read this before you change how `run_searches.py` calls Serper, or before you write new code that calls it.
Everything here was used or measured in this folder in December 2026. Prices and limits change: when the person's
account shows something different, their account is right.

## The call

- Address: `POST https://google.serper.dev/search`
- Headers: `X-API-KEY: <key>` and `Content-Type: application/json`
- Body: `{"q": "single origin whole bean coffee", "gl": "us", "hl": "en", "page": 2, "autocorrect": false}`
  - `page` starts at 1. Leave it out for page 1.
  - `gl` is the country. `autocorrect: false` keeps the search exactly as typed.
  - `location` is optional (for example `"Austin, Texas, United States"`). This folder does not send it.
  - `num` above 10 was ignored when we tested it. Every page is 10 results.
- The answer: `organic` is the list of results. Each has `title`, `link`, `snippet` and `position`. `credits` is what
  the call cost. One empty `organic` is not proof that Google has run out. The rule: a search is finished after two empty pages in a row (the script asks an empty page a second time before it stops).

## How it differs from the Maps and Places APIs

- It returns web pages, not businesses. No address, phone number, category, rating or review count.
- There is no map window and no zip code in the search, so the words of the search do nearly all the work.
- One company can come back many times, with a different page each time. Keep one row per root domain.
- A lot of what comes back is not a company at all: news, blogs, directories, marketplaces, social sites.

## Cost

- 1 credit for each page of 10 results. In our coffee run (181 searches) a search used 9 to 24 credits, 15 in the
  middle, and ran 13 to 14 pages before Google ran out. No search reached page 30.
- The script asks an empty page once more before it believes it, so every search pays for about two pages with
  nothing on them. That is in the figures above.
- Serper's home page listed these prices per 1,000 credits on 1 December 2026: Starter $1.00, Standard $0.75,
  Scale $0.50, Ultimate $0.30. New accounts got 2,500 free credits.

## Speed

- Each plan has a limit in requests a second. The home page listed Starter 50, Standard 100, Scale 200, Ultimate 300
  on 1 December 2026. `SERPER_QPS` in `.env` sets it; the script uses 50 when it is empty.
- Pages of one search are asked one after another, and the script runs up to 40 searches at a time. 181 searches took
  about three and a half minutes.

## Errors

| Answer | What it means | What the script does |
|---|---|---|
| 200 | Fine | Saves the page |
| 400 | Serper could not read the search | Treats it as an empty page |
| 401 or 403 | The key is wrong, or the credit ran out | Stops everything and says STOPPED. Nothing saved is lost |
| 429 | Too many requests a second | Slows down and tries again |
| 5xx, or no answer | Serper or the connection had a problem | Waits and tries again, up to six times |

## What we measured (coffee brands, December 2026)

- The same search does not return the same websites twice. One search run five times: 113 websites after the first
  run, then 135, 166, 199 and 233. Only 7 websites were in all five runs.
- All 181 searches, once: 2,810 credits, 22,329 results, 5,875 different websites.
- All 181 searches a second time: 2,768 credits, 2,381 websites that the first pass did not have.
- About 4 in 5 websites were first found on page 4 or later. The first pages are the big sites.
- After the website check: 3,408 of the first pass's 5,875 websites were coffee brands (58 in 100), and 1,163 of the
  second pass's 2,381 (49 in 100). A coffee brand cost about 0.8 credits in the first pass and 2.4 in the second.
