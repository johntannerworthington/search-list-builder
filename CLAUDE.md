# Build a list of companies from Google Search

This folder builds a list of company websites from Google Search. It is for companies that have no Google Maps
category and no filter in a lead database: the only way to describe them is by what they sell or do. The person you
are working with is probably not a programmer and will not use a terminal. You run everything for them and explain
what happened in plain words.

Two scripts do the work. `run_searches.py` sends every search in `searches.txt` to Serper (which asks Google), goes
through every page of results, and writes one row per website. `list_pages.py` opens the "best of" pages that came
back and collects the companies they link to. `README.md` explains the output columns and what we measured.

This folder does not decide which websites are a fit. That is the website check in the `clean-maps-list` folder
(https://github.com/johntannerworthington/clean-maps-list): it reads every website and marks it yes, no or unclear.

## When someone asks you for a list

Do these in order. Do not skip steps.

1. **Ask who they sell to,** if they did not say. What do they sell, and what kind of company buys it? What does that
   company make or do? Do not guess.

2. **Write the searches with them.** Read `skills/writing-searches.md` first. `searches.txt` ships holding the coffee
   example (181 searches for coffee brands): if they want something else, replace it. Write 100 to 200 searches, one
   per line, built as a tree (the industry, the ways it divides, searches under each). Show them the file and ask
   them to read it and tell you what is missing: they know their customer better than you do. Go back and forth
   until the searches read like the words on their customers' websites. For several industries, write about 25 for
   each.

3. **Key and rate limit (ask for both in one message).** The script needs `SERPER_API_KEY` in a file named `.env` in
   this folder. If `.env` is missing, copy `.env.example` to `.env`. If the key is empty, tell them to make an
   account at serper.dev, sign in, and find their API key on their account page. Two ways to give it to you: paste
   it in the chat (then it is visible in this conversation, so say that), or open `.env` in the editor and paste it
   after `SERPER_API_KEY=` themselves. If they paste it to you, change only the value and say "saved". Never print a
   key back, never put one in any other file, and never show the contents of `.env`. Then ask which Serper plan they
   are on and put its requests-per-second limit in `.env` as `SERPER_QPS` (see `skills/serper-search.md`). If they
   cannot tell, leave it empty: the script uses 50.

4. **Show the cost, and get a yes.** Run `python3 run_searches.py --name <short-name> --estimate`. Tell them in plain
   words: how many searches, and the credits as a range (least, likely, most). Turn the likely range into dollars at
   their plan's price. Ask what their credit balance is and compare. Do not run anything that spends until they have
   said yes to that amount in the chat.

5. **Trial.** Run `python3 run_searches.py --name <short-name> --limit 3 --yes` (about 40 to 60 credits). Open
   `out/<short-name>.csv` and show them fifteen rows as a small table (website, found_title, query). Ask: are the
   right kind of companies in here? Wrong ones will be in it too, and that is expected. If the right ones are
   missing, change the searches.

6. **The full run.** Only after the yes in step 4. Run `python3 run_searches.py --name <short-name> --yes`. Then
   report, using only this run's numbers (never the README's): how many websites, what it cost, how many websites
   the skip list dropped, and which searches found the most and the least. If it says STOPPED, say why and run the
   same command again once it is fixed. Nothing paid for is lost.

7. **A second pass.** The same search does not return the same websites twice. `--pass 2 --estimate` shows the cost
   (about the same again); without `--estimate` it asks every search again and adds only websites that are not in
   the file. In our coffee run the second pass added 41 websites for every 100 the first pass found, and each real
   coffee brand cost about three times as many credits as in the first pass. Offer it after the first pass, say
   both numbers as coffee numbers and not a promise, and get a yes for the amount.

8. **The skip list.** `skip.txt` holds websites that are never a prospect (social sites, marketplaces, news). When
   you or the person see another one in the output, add its root domain at the bottom. Running the same command
   again rebuilds the list without it and costs nothing.

9. **Check every website.** Tell them the list is not clean: it holds blogs, retailers, news pages and companies of
   the wrong kind. The next step reads every website and marks it. That is the `clean-maps-list` folder. Its
   `fit.md` must describe their fit, not the example in it. `examples/fit-coffee.md` in this folder shows one
   written for a Google Search list: it tells the model to start each reason with a label, and `MEDIA` is the label
   for blogs, guides and "best of" lists. Keep that label in their `fit.md`: step 10 needs it.

10. **List pages.** After the check, run `python3 list_pages.py <checked file> --name <short-name>`. It opens every
    page marked no with a reason that starts with `MEDIA`, collects the websites those pages link to, and writes the
    ones that are not in the list to `out/<short-name>_from_list_pages.csv`. It costs nothing. Say how many pages it
    opened and how many websites it found, and that most of them will not be a fit: in our coffee run 85 of 638
    were. Then run the same website check on that file. The model does not write the label on every row (about a
    quarter of rows in our run), so this finds some list pages, not all of them. `--all-no` opens every page marked
    no: more pages, more websites to check, more cost in the check.

11. **Say how complete the list is, honestly.** It is "the websites Google showed for these searches", not "every
    company that exists". More searches, written from a different angle, find more. Never promise a share of a
    market: this folder has no way to measure one.

## Rules

- Never delete `out/` without asking. It holds what they paid for.
- Standard library only: do not add packages.
- Read `skills/serper-search.md` before you change how Serper is called.
- Read `skills/writing-searches.md` before you write or change searches.
- One row per root domain. Never match or block on part of a domain: `skip.txt` holds whole root domains.
  A shop on a shared address (`name.square.site`, `name.myshopify.com`) keeps the name in front, so each shop is its own row.
- A search is finished after two empty pages in a row, never after one.
