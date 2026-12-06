# Search plan: "exploring mycofi" / "mycofi book" → Amazon.ca first, mycofi.earth second

Written 2026-12-06. Paperback: ASIN B0HRQ8CJBP, ISBN 979-8141997228.
Canonical Amazon.ca URL (link this exact form, never `/ref=` or affiliate-tagged):
https://www.amazon.ca/Exploring-MycoFi-Mycelial-Design-Patterns/dp/B0HRQ8CJBP

## Where things stood (2026-12-05)

- Google results for "exploring mycofi": gitcoin.co/research, Blurb (1st ed.), allo.capital,
  greenpill.network (PDF and library), YouTube, mycofi.earth (~#11), book.mycofi.earth (~#16).
  No Amazon product page in the top 20.
- The Amazon listing has **no description**, no Kindle edition, no Look Inside, no reviews,
  no author pages. Google has almost nothing on the page to match.
- mycofi.earth's "Buy the Book" buttons pointed at `#buy-book`, which does not exist.
- book.mycofi.earth was images only: no description, snippet read "Slide 1. Slide 2...".
- Open Library lists the 1st edition under author "Web3 Friends". Wikidata has nothing.
- Cloudflare AI-bot blocking is off (good: GPTBot, ClaudeBot, PerplexityBot can crawl).

## Done in code

- mycofi.earth: `/buy-book` page (old /book 308s there) (Book + FAQPage JSON-LD, Amazon.ca as the primary action),
  every Buy button → Amazon.ca, home title names the book, canonicals, `sitemap.xml`,
  `robots.txt`, `llms.txt`, IndexNow key. (mycofi-earth-website dev af421c2)
- book.mycofi.earth: description, canonical, OG, JSON-LD, visible "Buy paperback" link,
  h1, page alt text, 301 root redirect. (flipbook-service dev 3d36291)

## Amazon listing (KDP → Bookshelf → Edit paperback details)

Description: the back cover (`mycofi_print/cover.py`) plus the chapter pairings, with the
endorsements in full. KDP forbids URLs and contact details in descriptions, so none here.
In the KDP editor, paste into the HTML/source view (KDP allows p, b, i, br, ul, li, h4-h6;
4,000 characters max; this is ~2,300).

```html
<p><b>Exploring MycoFi: Mycelial Design Patterns for Web3 and Beyond</b> guides readers on an underground exploration into the world wise web of mycelial networks, the most prolific producers of public goods on Earth. This book examines how the evolutionary adaptability of fungi could help us imagine biomimetic alternatives to status-quo economic systems that demand infinite growth on a finite planet.</p>
<p>MycoFi (mycelial finance) translates six design patterns of mycelial ecologies to Web3 economies:</p>
<ul><li>Network Infrastructure</li><li>Fractal Nature</li><li>Emergent Coordination</li><li>Dynamic Flow</li><li>Mutual Reciprocity</li><li>Polycentric Pluralism</li></ul>
<p>Each pattern is paired with an "Imagining Fungal Futures" chapter: mesh stability, endosymbiotic finance, adaptive myco-organizations, vote streaming, generosity networks, and collective flourishing.</p>
<p>If there is any hope for a transition away from extraction, domination, and planetary overshoot, towards regeneration, equity, and planetary healing, our economies must be realigned with nature's ecologies, and for that, we can't afford to ignore what mushrooms have to teach us.</p>
<h4>Praise for Exploring MycoFi</h4>
<p><i>"MycoFi beautifully illustrates and underscores that mycelium's design is borne from the universe."</i><br>Paul Stamets, mycologist and author of <i>Mycelium Running</i></p>
<p><i>"Fungi invite us to participate in a commons-based economy where resources are metabolized, shared, and regenerated simultaneously through the very same process. MycoFi is less about how to imitate them than how to join in the dance."</i><br>Douglas Rushkoff, author and host of <i>Team Human</i></p>
<p><i>"Nature is a magical long-term, stable code base, with time for revisions and optimization. Hopefully, this work will provide another reminder that the answers have always been there. Let's listen together."</i><br>Amber Case, author of <i>Calm Technology</i></p>
<p>Second edition, with a foreword by Scott Morris. Full color, 86 pages. Released under a Creative Commons Attribution-ShareAlike license.</p>
```

Seven keyword slots (KDP backend; each up to 50 chars):

1. mycofi mycelial finance book
2. regenerative economics web3 public goods
3. mycelium networks fungi economics biomimicry
4. decentralized governance DAO commons
5. crypto economics regenerative finance refi
6. mycoeconomics permaculture currencies
7. solarpunk post growth economy systems thinking

Categories (KDP lets you pick three): Business & Economics > Economics > General;
Nature > Plants > Mushrooms; Computers > Blockchain & Cryptocurrency (or Social Science >
Sustainable Development, whichever KDP offers).

## Off-site, ranked by effect on the two targets

1. **Amazon listing**: description + keywords above. Biggest single lever for Amazon.ca.
2. **Pages that already rank, swap their Buy link to Amazon.ca**: gitcoin.co/research/
   exploring-mycofi ("Buy the book: Blurb"), greenpill.network/library, allo.capital/
   resources/mycofi, letswork.studio/web, psilo-cyber.net, entangledfutures.fm, your two
   YouTube videos (0A4jXL5eBaI is yours: edit the description), jeffemmett.com/writings,
   links.mycofi.earth, shop.mycofi.earth. Each of these already ranks for the query; a
   link with the anchor "Exploring MycoFi" from them is what lifts the Amazon page.
3. **Blurb 1st-edition listing**: add "Second edition: <Amazon.ca URL>" to its description,
   or retire it. It competes for buy intent.
4. **Google Search Console + Bing Webmaster Tools** for mycofi.earth: submit
   sitemap.xml, request indexing of /book. Bing feeds ChatGPT search and Copilot.
5. **Amazon Author Central** (author.amazon.com): claim Jeff and Jessica, attach the book.
   Author pages rank for name + book queries and link to the product.
6. **Kindle edition** (can be priced low; the book is CC BY-SA). It links to the paperback,
   adds Look Inside, and gives Amazon a second format to rank.
7. **Reviews**: ask readers of the giveaway copies for honest Amazon.ca reviews (no
   incentives; Amazon removes those). Reviews are text Google indexes on the page.
8. **Goodreads**: claim the author profile (book/show/265024742), add the 2nd edition by
   ISBN, set it as primary edition.
9. **Open Library**: fix author "Web3 Friends" → Jeff Emmett, Jessica Zartler; add the 2nd
   edition (ISBN 9798141997228). Open Library is in most LLM training sets.
10. **Wikidata**: items for the work and the 2nd edition (ISBN, authors, publication date,
    official website mycofi.earth/buy-book). Feeds Google's Knowledge Graph and LLMs.
11. **Greenpill PDF** (greenpill.network/pdf/mycofi.pdf ranks #1 for "mycofi book"; its
    PDF title reads "Mycofi Pages_Full_Draft.indd"): ask them to replace it with the
    2nd-edition PDF, ideally one whose credits page links mycofi.earth/buy-book and Amazon.ca.

## What to expect

No one can promise a position. Google geo-targets Amazon: searchers in Canada get
amazon.ca, US searchers get amazon.com (same ASIN, both linked from /book). With the
listing filled in and the ranked pages above linking to it, the Amazon page should reach
the top of google.ca within weeks; mycofi.earth/buy-book should hold the next spot. AI answer
engines follow the same sources plus llms.txt and the JSON-LD; re-test in ChatGPT,
Perplexity, Gemini and Claude a month after the links change.
