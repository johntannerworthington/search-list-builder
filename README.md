# Build a list of companies from Google Search

For companies you can only describe by what they sell. There is no Google Maps category for "brands that need
printed pouches" and no filter for it in a lead database. But those brands all have websites, and Google has read
them. You write the searches, this folder runs them and gives you a spreadsheet with one row per website.

One example runs through the folder: coffee brands, for a company that sells printed coffee bags.

You use it by opening this folder in Claude Code and talking to it. You do not need a terminal. (If you like
terminals, see "Or run it yourself".)

## What is in this folder

| File | What it is |
|---|---|
| `CLAUDE.md` | The instructions Claude Code reads when you open the folder: what to ask you, in what order, and when to stop for a yes. |
| `README.md` | This page. |
| `searches.txt` | Your searches, one per line. It ships with the 181 coffee searches. |
| `skip.txt` | Websites that are never a prospect (social sites, marketplaces, news). Add your own. |
| `run_searches.py` | Step 1. Sends the searches to Serper, goes through every page, writes one row per website. |
| `list_pages.py` | Step 3. Opens the "best of" pages in your checked list and collects the companies they link to. |
| `skills/writing-searches.md` | How to write searches that bring back companies and not articles. |
| `skills/serper-search.md` | What Claude Code needs to know about Serper's Search API: the call, prices, limits, errors, what we measured. |
| `examples/fit-coffee.md` | The question we used to check the coffee list, as a pattern for yours. |
| `.env.example` | Copy it to `.env` and put your Serper key in the copy. `.env` stays on your computer. |
| `out/` | Made by the first run. Your lists land here. |

## The steps

1. **Write the searches.** Tell Claude Code who you sell to. It writes the searches with you. Read them: you know
   your customer better than it does.
2. **Run them.** You see the cost first and say yes. The list lands in `out/<name>.csv`.
3. **Check every website.** The list is not clean yet. Use the website check in
   [clean-maps-list](https://github.com/johntannerworthington/clean-maps-list): it reads every website and marks it
   yes, no or unclear against your own question.
4. **Mine the list pages.** Some of the "no" rows are pages about companies ("the best coffee roasters in Seattle").
   `list_pages.py` opens them, collects the websites they link to, and gives you the ones you do not have. Check
   those the same way.

## What we measured

Coffee brands, United States, 4 December 2026. Your market will differ.

**What we tested about the searches themselves (5 December 2026, coffee, one run each).** "buy online" and "online
store" in a search help: 20 searches with them found 786 coffee brands, the same 20 without found 646, for about the
same credits. "best" and "top 10" searches bring back fewer companies (43 in 100 websites, against 59 in 100), but
their articles link to companies, which `list_pages.py` collects. Adding a state or a city ("coffee roaster texas")
found 302 coffee brands in 20 searches that 181 other searches, run twice, had not. `skills/writing-searches.md` has
the details.

**One search, five times.** "buy coffee online usa", every page, five runs:

| After run | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Different websites | 113 | 135 | 166 | 199 | 233 |

Only 7 websites were in all five runs. Google does not return the same list twice.

**All 181 searches.**

| | Credits | Results | New websites | Coffee brands among them | Credits per coffee brand |
|---|---|---|---|---|---|
| First pass | 2,810 | 22,329 | 5,875 | 3,408 | 0.8 |
| Second pass (the same searches again) | 2,768 | 22,058 | 2,381 | 1,163 | 2.4 |
| Both | 5,578 | 44,387 | 8,256 | 4,571 | 1.2 |

"Coffee brands" is the website check's yes pile: of the 8,256 websites, 4,571 were marked yes, 3,346 no and 339
unclear. A search used 9 to 24 credits, 15 in the middle. Each pass took about three and a half minutes.
About 4 in 5 websites were first found on page 4 or later, so going through every page matters.

**List pages.** 260 of the "no" rows were blogs, guides and news pages. 220 could be opened. They linked to 638
websites that were not in the list. The website check marked 85 of them yes. Opening the pages cost nothing.

## The output

`out/<name>.csv` has one row per website:

| Column | What it is |
|---|---|
| `title` | The title of the page Google showed. Not always the company's name. |
| `website` | The website, as `https://` plus the root domain. |
| `root_domain` | The website with everything else taken off: `example.com`. |
| `found_url` | The exact page Google showed. |
| `found_title` | That page's title. |
| `query` | The search that found it first. |
| `page` | The results page it was first on. |
| `pass` | 1 for the first time through the searches, 2 for the second. |
| `times_found` | How many searches brought it up. |

Also in `out/`: `<name>_pages.csv` (every result of every page, as it arrived), `<name>_done.tsv` (which searches
finished) and `<name>_summary.json` (credits and new websites for every search).

## Or run it yourself

```
cp .env.example .env                                  # then put your Serper key in .env
python3 run_searches.py --name coffee --estimate      # what it can cost; spends nothing
python3 run_searches.py --name coffee --limit 3       # a trial
python3 run_searches.py --name coffee                 # every search
python3 run_searches.py --name coffee --pass 2        # the same searches again
python3 list_pages.py checked.csv --name coffee       # after the website check
```

Python 3.9 or newer. No packages to install. Stopping and running the same command again never pays twice for a
search that finished.
