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
- No "best", "top 10", "review", "vs", "near me", "how to", "jobs". Those bring back articles and lists.
- Leave out words a company would not write about itself. A coffee company does not write "buy online" on its own
  site, so "online store" and "buy online" add little.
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
