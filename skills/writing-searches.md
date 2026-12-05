# Writing the searches

Read this before you write or change `searches.txt`. The searches decide what is on the list: a company that none
of them brings up is never found, however carefully the rest is done.

## The idea

Companies put the words their customers search for on their own pages. So ask: what words are on the website of the
company we want? A coffee roaster's product page says "whole bean", "dark roast", "single origin", "roasted to order".
A search for those words brings back the companies that wrote them.

One search runs out after 100 to 250 results. Coverage comes from many specific searches (long-tail searches), each
bringing back a different set of websites.

## Build them as a tree

1. The industry (coffee).
2. The ways it divides: the product types, where it comes from, how it is sold, who it is for, where the company is.
3. Searches under each one ("dark roast" becomes "dark roast whole bean coffee", "dark roast espresso beans").

Ask the person what they know that you do not. In the coffee example the person added bean origins (Ethiopian,
Colombian, Guatemala Antigua) because that is how coffee people describe coffee.

## Rules

- Use the words that are on the company's own pages, for the product, the feature or the use.
- Never a company or brand name. A search that names a company finds the one company we already know.
- "best" and "top 10" searches bring back more articles and fewer companies. Tested on coffee, 5 December 2026: ten
  "best ..." searches, 43 in 100 websites were coffee brands; the same ten without "best", 59 in 100. They are still
  worth a few searches for one reason: the articles they bring back link to companies, and `list_pages.py` collects
  those (the ten "best" searches led to 56 readable pages and 133 more coffee brands). No "review", "vs", "how to",
  "jobs".
- Shopping words are fine. We expected "buy online" and "online store" to add little, because a company does not
  write them about itself. The test said otherwise (5 December 2026, 20 searches each way, one run): with the words,
  786 coffee brands for 291 credits; without, 646 for 318. The two sets also found different brands (433 only with,
  293 only without), so use both forms.
- Add places. "coffee roaster texas", "houston coffee roaster": 20 searches like these (ten states, ten cities) found
  703 coffee brands for 304 credits, and 302 of them were not in a list built from 181 searches run twice.
- 2 to 7 words, lowercase, the way a person types.
- Change what the search means, not how it is worded. Twenty rewordings of one idea return mostly the same websites.
  When we built a list of companies that sell to dentists, searches written from different angles (who the product
  is for, the problem it solves, the software it connects to, the trade shows) differed almost four times in new
  websites per credit, best against worst.

## How many

Start with 100 to 200 for one industry. The coffee example has 181. For several industries, write about 25 for each
and put them all in `searches.txt`. After a run, `out/<name>_summary.json` shows what every search found: write more
like the ones that found the most.

## Read them before you spend

Show the person the searches and ask them to read them. They know their customer better than you do.
