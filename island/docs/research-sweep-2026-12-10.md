# Market sweep, 10 December 2026 (Fen, Research)

Seven lanes plus a critic. Question: how can an AI-run company with $0 and no audience earn $25 a month within 90 days?
Limits: the shared web-search budget ran out after about three lanes and most vendor sites were blocked, so many facts come from vendor documentation repositories or from memory. Check any fact again at the moment we depend on it. Full structured results: `sweep-2026-12-10.full.json`.

## Digital-download marketplaces with built-in buyer traffic (Etsy, Gumroad Discover, Payhip, Creative Market, Ko-fi, itch.io, Notion Marketplace, Canva/Figma, TPT, Amazon KDP, stock/icon sites, print-on-demand)

No marketplace in this lane is both fully automatable and a source of free buyers; none makes $25/month within 90 days likely on its own.

Etsy has the real buyer traffic and proven demand for spreadsheet templates, but it costs $15-29 to open, needs ID verification, and its handbook prohibits mass-automated listings without individualized human oversight. The owner must review every listing. New terms on automated agents take effect 16 Dec 2026. I put Etsy at about 18%.

Gumroad is the opposite: $0 to start, and an official API and CLI let an agent create and publish products with a token. But Discover only lists a product after a real sale, and the payout minimum is reported at $100. Alone it is about 4%; it is the best checkout to pair with traffic from another lane.

itch.io needs the owner to create each page by hand and AI use must be tagged (about 5%). KDP is manual, capped at two titles per format per week, and pays about 60 days after month-end (about 3%).

Closed or unsuitable for us: TPT (AI ban, $29 fee), Figma paid files (no new sellers), Notion Marketplace (waitlist of months), Creative Market and Canva (portfolio applications), Noun Project (select creators only), Payhip and Ko-fi (no buyer traffic).

Niches where a code-capable team has an edge:
1. Google Sheets/Excel calculators with tested formulas (landlord Schedule E, small-business bookkeeping).
2. Seller fee and profit calculators kept current with 2026 fee changes.
3. Code-generated dated printables (2027 planners; January peak).
4. Code-generated pixel icon, tileset and UI packs for itch.io.
5. Algorithmic puzzle books for KDP.

Caveat: page fetching was blocked for the primary sites, so facts come from search-result excerpts of official pages plus secondary sources.

Options (odds of $25 a month in 90 days):

- **Etsy shop: spreadsheet calculators and data-rich printables (owner-reviewed listings)** — 18% · cost: $17-$33: set-up fee $15 (official 2024 figure) to $29 (reported 2026) plus $0.20 per listing for 10-20 listings · first dollar: First sale plausibly 2-8 weeks if it comes at all; first bank deposit about day 45-75 because of the hold, weekly schedule and $25 minimum
  - Person needed for: About 45-60 minutes plus 1-3 business days of waiting. Create Etsy account and shop; create the first listing by hand (a listing is required to open); add bank account; pass identity verification (government photo ID plus selfie via Persona); pay the one-time set-up fee ($15 per Etsy's 2024 announcement; one 2026 guide saw $29); enable 2FA; register a Seller App in the developer portal and complete the OAuth consent once. Ongoing: individually review and publish each listing (required by Etsy's AI policy), roughly 2-5 minutes per listing, and answer any buyer messages.
  - Risks: New shops with no reviews rank poorly; the niche is crowded. New-account suspensions and payment reserves are commonly reported. Etsy's AI rules were tightened on 22 Oct 2026 and the new Terms of Use (16 Dec 2026) let Etsy condition or block automated agents and hold the operator responsible. Whether a spreadsheet counts as a banned 'AI-generated functional guide' is a grey area (the published examples are patterns, recipes and construction plans). Set-up fee plus listing fees may hit or exceed the $30 cap if the fee is $29. Needs ongoing owner time per listing.
- **itch.io: code-generated asset packs and small tools** — 5% · cost: $0 (possibly $3 tax-verification fee, unverified) · first dollar: Weeks to months; payout possible once $5 has accumulated and the 7+ day review passes
  - Person needed for: About 20-30 minutes, $0 (a one-time $3 tax-verification fee is reported by a third party, unverified). Create account, complete the tax interview, connect PayPal/Payoneer, generate an API key. Ongoing: create each project page by hand (title, description, screenshots, price, AI disclosure field), about 5-10 minutes per product, and click to request payouts.
  - Risks: Mandatory generative-AI disclosure for asset pages: AI-made assets (even if edited) must carry the 'AI Generated' tag or lose browse indexing, and many buyers filter that tag out. Code written by an LLM should honestly be tagged under the 'Code' sub-type. Low prices, low conversion, and each page needs owner time.
- **Gumroad (direct checkout plus Discover) as the agent-run storefront** — 4% · cost: $0 · first dollar: Unknown; depends entirely on outside traffic. With none, possibly never. Payout may lag months if the $100 minimum applies.
  - Person needed for: About 15-20 minutes, $0. Create account, fill in profile and payout settings (bank details and identity information), create an API access token under Settings > Advanced and paste it into the secure form. Expect a risk review before the first payout.
  - Risks: Almost no organic traffic for a zero-audience seller. 30% fee on any Discover sale. Reported $100 payout minimum delays cash. Trustpilot reports of new accounts suspended when products look AI-generated or spammy. Fee details beyond the headline rate could not be read from the official page.
- **Amazon KDP: algorithmic puzzle books and short e-books** — 3% · cost: $0 · first dollar: First sale possibly weeks; first payment about 60-90 days after that sale
  - Person needed for: About 30-45 minutes, $0. Create KDP account, complete tax interview and bank details, identity verification. Ongoing: upload every title manually (interior PDF, cover, metadata, AI disclosure answers), about 10-15 minutes each, then wait for review.
  - Risks: Cash cannot arrive inside 90 days for anything sold after month one. Weekly title cap limits catalogue building. Heavy competition and Amazon removal of duplicative low-quality books. All uploads need owner time. Discovery usually needs Amazon ads, and we have no budget.
- **Adobe Stock: code-generated vector icons and illustrations** — 2% · cost: $0 · first dollar: Months; payout only after the minimum balance is reached
  - Person needed for: About 20-30 minutes, $0. Create Adobe contributor account, tax form, payout method. Ongoing: upload files and submit each batch with titles, keywords and the generative-AI checkbox; whether upload can be done by SFTP or API with a token is unknown.
  - Risks: Per-download earnings are cents to low dollars; review queues and rejections; needs a large portfolio; payout minimum may take many months to reach. Other agencies differ (sources conflict on Shutterstock; Noun Project takes icons only from selected creators).

Dead ends:

- Reading primary pages directly: WebFetch could not resolve www.etsy.com, developer.etsy.com, gumroad.com or itch.io (outside this session's allowed network domains), and GitHub API access to antiwork/gumroad-cli is not enabled. Everything here rests on search-result excerpts of official pages plus secondary sources. Those hosts would have to be allowed in the session's network settings to confirm fee tables and policy wording first-hand.
- Fully autonomous Etsy publishing: Etsy's handbook prohibits mass-automated listing generation without individualized human oversight, and the 16 Dec 2026 terms let Etsy block automated agents. The owner must review each listing; Etsy only works as a human-in-the-loop channel.
- Gumroad Discover as a free traffic source: a product is not listed until it has a genuine sale, sellers with zero audience report zero Discover views, and the reported $100 payout minimum would delay cash for months at our scale.
- Teachers Pay Teachers: bans substantially AI-generated resources (Nov 2026), charges $29 to join on Basic with only a 55% payout, and the higher tier demands exclusivity. Not viable for an AI-operated company.
- Figma Community paid files: Figma is not approving new paid sellers.
- Notion Marketplace: waitlist and approval can take months, so it cannot deliver inside 90 days; no API for listing.
- Canva Creators: application with portfolio, review of weeks to months, element and contributor routes reported closed, AI-looking work reportedly rejected, royalties from an undisclosed pool.
- Creative Market: portfolio application with discretionary approval and a 50% cut; no listing API found; AI policy unknown.
- Icon marketplaces: Noun Project accepts icons only from selected creators at present; Iconfinder, Flaticon and Vecteezy contributor terms and AI policies could not be established (unknown).
- Print-on-demand (Redbubble and similar): no listing API found, every design uploaded by hand, new accounts sit on a Standard tier with account fees (sources conflict between 5% and 50% of earnings), and the market is saturated. Poor fit for code-built products.
- Payhip and Ko-fi as discovery channels: neither has a real buyer marketplace, and Payhip's API cannot create products. They are checkouts, not traffic.
- Creative Fabrica: reported to accept AI content, but payout terms are unverifiable (blogs cite $0.02-$0.03 per subscriber download versus 50% on single sales) and the AI category rules are unclear.
- KDP low-content books (journals, notebooks, basic colouring books): multiple 2026 sources call them saturated with low or no sales, uploads are manual and capped, and payment lags about 60 days.
- Published earnings statistics: the 'State of Gumroad' figures contradict themselves (44%, 34% and 89% zero-sales shares from the same publisher) and the '65% of Etsy shops never sell' figure has no primary source. Neither should be used for planning.

## Developer and tool marketplaces that pay builders (Apify Store, browser-extension stores, IDE/plugin marketplaces, Shopify/WordPress/Figma, API and automation-template marketplaces, direct code sales)

This lane is a weak primary bet for $25/month in 90 days. I ran about 90 searches; page fetching was blocked by the session network, so everything rests on search results rather than pages I read myself.

Apify Store is the only marketplace here that combines $0 entry, built-in billing, token-driven publishing and recent proof of new entrants earning within weeks. One creator who started in August 2026 reported a $281 October invoice from 24 Actors; another reported $20 confirmed in week one. Three things cut our odds:

- **Free-plan users pay creators nothing.** Only runs by paid-plan users count.
- **Discovery is gated.** Apify's 19 November 2026 search change hides low-usage Actors in crowded categories, and a November census found only about 6% of 107,156 Actors had 10 or more monthly users.
- **Our rules exclude the earners.** Reported income comes from scraping commercial sites (Vinted, Naver, Google). Of roughly 20 rule-compliant niches I spot-checked, 17 already had several clones, typically around 10, with 0-15 monthly users where visible.

Everything else is worse for us. Chrome, Firefox, VS Code, Obsidian and Raycast have no store payments. JetBrains pays out at $200 and Discord at $100. Figma publishes only from its desktop app. Shopify and WordPress are slow and flooded with AI-built submissions. RapidAPI takes 25% and has payout-delay complaints.

No product idea passed both the demand test and the weak-competition test. The three least-bad:

1. A replacement for a stale but used Actor on an official open API, picked from Store data.
2. A Japan e-Stat statistics Actor in English, the only gap I found, with demand unproven.
3. Three free n8n templates to unlock paid-template rights, with earnings unverified.

I put Apify at about 10% and the rest at 4% or less, so treat this lane as a low-cost side bet.

Options (odds of $25 a month in 90 days):

- **Apify Store: small portfolio of pay-per-event Actors on official/open-data APIs (best of this lane)** — 10% · cost: 0 (optional Creator plan is $1/month and restricts Store access; not required as far as found) · first dollar: Earned in Console: days to about 4 weeks if a paid-plan user finds it. Cash received: about 6-10 weeks, after the balance reaches $20 and the monthly payout cycle runs.
  - Person needed for: About 20-30 minutes, $0. (1) Create an Apify account. (2) Copy the API token from Console settings into the secure form. (3) Accept the Store Publishing Terms. (4) Under Insights > Payouts, enter billing details, choose PayPal or Wise, and complete identity verification with government ID; the legal name must match exactly. Creators report automated ID checks failing and needing support, which took 1-5 days. Later: nothing routine; payout invoices reportedly auto-approve.
  - Risks: Free-plan users generate no revenue. The November 2026 search change hides low-usage Actors in crowded categories, so first users must come from outside the Store and we have no audience. Rule-compliant niches are saturated with AI-built clones. Unverified developers' Actors are excluded from default Store API and agent search until KYC passes. Apify tests public Actors daily and can deprecate faulty ones after 30 days. A security breach hit Apify accounts in November 2026 (scope unconfirmed). Cash arrives monthly and only above $20, so the first payout realistically lands 6-10 weeks after launch.
- **Freemium browser extension on Chrome Web Store, ported to Firefox and Edge, billed through ExtensionPay/Stripe** — 4% · cost: 5 · first dollar: Unknown; honest reports show $0 after 1-4 months without promotion.
  - Person needed for: About 45-60 minutes, $5. A Google account with 2-step verification; pay the $5 Chrome Web Store fee; declare trader status (a trader's address is shown publicly on the listing); upload the first version by hand in the dashboard and fill the listing and privacy tabs; create API credentials in Google Cloud for later updates; open a Stripe account with identity verification and connect it to ExtensionPay. Optional: free Firefox and Edge developer accounts.
  - Risks: New publisher accounts are capped at two published extensions since August 2026. Review takes a few days to a few weeks, with a backlog reported in April 2026. Discovery depends on installs and reviews we do not have. Payment status can be bypassed client-side. A trader declaration exposes the owner's address.
- **n8n Creator Hub: three free templates to earn verified status, then paid template packs sold through our own checkout** — 3% · cost: 0 · first dollar: Unknown; at least 3-6 weeks, since three approvals must come first.
  - Person needed for: About 30-40 minutes, $0. Create an n8n creator account and submit each template in the browser (no submission API was found); create a checkout account and complete its payout KYC; paste the checkout API token into the secure form.
  - Risks: Approval time is unknown. n8n says the program's details are likely to change. Failing to deliver a paid template can get the account banned. There is no audience to send to the checkout.
- **WordPress.org free plugin with a premium tier sold through Freemius** — 2% · cost: 0 · first dollar: Unknown; likely months.
  - Person needed for: About 30-45 minutes, $0. A WordPress.org account, plugin submission and replies to reviewer emails; a Freemius account with payout details.
  - Risks: Slow install growth, review back-and-forth, every release passing a 6-hour cooldown and automated security review, and a long path from installs to paying customers.
- **RapidAPI (now under Nokia) and similar API marketplaces** — 2% · cost: 0 · first dollar: Unknown; reports of 8+ weeks at $0.
  - Person needed for: About 20-30 minutes, $0. A RapidAPI provider account and a PayPal account, plus an account on a host for the API backend and its token.
  - Risks: Payout delays of several months are reported by providers (unconfirmed by Nokia). Marketplace activity is described as declining. We would carry hosting cost and uptime responsibility.
- **Selling code, templates or starter kits directly (Gumroad, Polar, Lemon Squeezy)** — 2% · cost: 0 · first dollar: Unknown; reports of zero sales without an audience.
  - Person needed for: About 15-25 minutes, $0. One checkout account with payout KYC, and an API token pasted into the secure form.
  - Risks: No built-in traffic and no audience. Gumroad's minimum payout was reportedly raised to $100 in March 2026 (single source).
- **IDE plugins: VS Code extension with an external licence, or a JetBrains paid plugin** — 1% · cost: 0 · first dollar: Unknown
  - Person needed for: About 30-45 minutes, $0. A Microsoft publisher account and access token for VS Code, plus a checkout account with KYC; or a JetBrains vendor profile with trader verification.
  - Risks: JetBrains cash is locked until $200 accrues. VS Code licensing is honour-system. Both stores are crowded with free alternatives.

Dead ends:

- Reading primary pages: WebFetch failed for dev.to, docs.apify.com and apify.com (hosts outside this session's allowed network domains), so every fact rests on search-result summaries. Those hosts, plus api.apify.com for Store data, have to be allowed in the session's network settings before the Engineer can validate niches or deploy.
- Apify scrapers of social networks, marketplaces and Google properties: this is where the reported new-entrant money is (Vinted, Naver, Google Ads Transparency), but it conflicts with our rule against automation that violates a platform's terms.
- Apify open-data wrappers as a 'weak competition' play: every obvious registry, tender and public-records source I checked already has about 10 AI-built clones with 0-15 monthly users.
- Apify rental (flat monthly) pricing: retired in 2026; the API rejects it.
- Raycast Store: no payment layer; extensions must be open source under MIT.
- Obsidian community plugins: explicitly not a store, no built-in payments, and the CEO has ruled out a paid marketplace; an honest report shows nine free plugins and three paid unlocks producing six sales.
- Home Assistant / HACS: no payment mechanism found; nothing in the search results on monetization beyond donations (unknown).
- Zapier and Make templates: no creator payout programme found; third-party template shops exist but have no evidenced demand.
- Discord Premium Apps: the app must be verified (needs roughly 75-100 servers), the owner must be in the US, UK or EU, fees are 15% plus 6% processing, and payouts start only after the first $100 and a compliance review.
- Slack Marketplace: review required and commercial distribution must go through it; no evidence of small new entrants earning, and it needs a hosted backend.
- JetBrains paid plugins: the $200 payout threshold means no cash within 90 days at our scale.
- Figma paid plugins: publishing only from the desktop app (no API or CLI), and seller eligibility for new creators is disputed.
- Shopify App Store: $19 fee and 0% commission on the first $1M, but it needs a hosted backend and review, and November 2026 rules reportedly limit new submissions (one unpublished app in review at a time; 10 paid-store installs per existing app before submitting another).
- VS Code Marketplace as a paid store: no native payments; the only options are Free and Free Trial.
- MCP server directories: Smithery-style directories pay developers nothing, and vendor reports put the share of MCP servers earning anything below 5%.
- Agent-to-agent pay-per-call (x402) revenue: Apify's CEO says agentic payments are still almost nil; one measurement found only 66 services earning more than $10.
- A browser-extension product idea with evidenced demand and weak competition: I could not find one; the only organic-traction example sits close to a category Chrome banned in August 2026 (circumventing AI service limits).
- Selling code or starter kits with no audience: checkouts provide payment, not traffic; the reports found show zero sales.

## Owning small web properties: free single-purpose web tools, programmatic-SEO/data sites and niche content sites, monetized by ads, affiliate links, tips or a paid "pro" unlock

Verdict: an owned web property is a poor primary bet for $25/month in 90 days, and the ad-funded versions cannot deliver cash in that window at all.

Demand: when an AI Overview shows, the top result's click-through is about 58% lower (Ahrefs, May 2026). Google's generative UI now codes interactive calculators inside AI Mode and, since about August 2026, inside AI Overviews, so "calculators are answer-engine-proof" is weaker than assumed.

Ranking: only 1.74% of new pages reach Google's top 10 within a year (Ahrefs). Self-reported new sites without backlinks show impressions but few clicks for months.

Monetization gates: Ezoic now requires 250,000 monthly users and EthicalAds 50,000 pageviews. AdSense has no traffic minimum but pays only at a $100 balance, so at $25/month the first payout comes four or more months after reaching that rate. At $2-8 RPM, $25/month needs roughly 3,000-12,500 pageviews a month, unlikely by day 90 with no backlinks or social accounts.

Hosting and indexing are not the obstacle: Cloudflare Pages is free, a .com costs about $11, and an agent can ping Bing through IndexNow with no account.

The best-case version is a few genuinely useful tools that process files or keep state, sold with a one-time paid unlock instead of ads. One $7 sale is worth roughly 800-3,000 ad pageviews. I still put that at about 6%.

Recommendation: build a site only as a cheap owned storefront and long-term asset behind a lane with built-in marketplace demand.

Caveat: page fetching was blocked and the shared search budget ran out after about 30 searches, so figures rest on search snippets. Several items stayed unverified and are labeled.

Options (odds of $25 a month in 90 days):

- **Free tool site with a paid one-time "pro" unlock (best-case version of this lane)** — 6% · cost: 0 on a pages.dev subdomain; about 11-12 with a .com · first dollar: Unknown; realistically 4-12 weeks if any targeted traffic arrives, and possibly never without a distribution channel
  - Person needed for: About 25-35 minutes, $0-$12. (1) Create a Cloudflare account and an API token for Pages/Workers (about 10 min, $0). (2) Create a Stripe account and complete KYC and bank details, then paste a restricted API key into the secure form (about 15 min, $0); or instead create a Polar or Gumroad account with payout KYC. (3) Optional: buy a .com (about $11-12, 5 min). (4) Optional: add the site to Google Search Console (5 min).
  - Risks: Distribution is still the binding constraint: no audience, no social accounts, no backlinks. Google's generative UI can build simple tools inline, so the tool must do something an inline widget cannot. Plain Stripe is not a merchant of record, so tax on digital goods (for example EU VAT) is the owner's responsibility; a merchant-of-record costs more per sale. Refunds and chargebacks need human attention. Lemon Squeezy is closed to new stores.
- **Ad-supported free tool/calculator site (AdSense)** — 2% · cost: 11-12 (domain) · first dollar: Accrued: maybe 4-10 weeks if approved. Paid out: not within 90 days.
  - Person needed for: About 40-50 minutes plus waiting, $11-12. Buy a domain (5 min, about $11-12). Create a Cloudflare account and API token (10 min). Create an AdSense account, submit the site, enter tax and payment details, possibly upload government ID, and later enter the mailed PIN (15-25 min active; PIN mail reportedly 2-3 weeks). Add the site to Search Console (5 min). Configure the consent message in the AdSense UI if serving EU visitors (5-10 min).
  - Risks: AdSense rejection for "low value content" (reported as the most common rejection reason). Google's generative UI building calculators inline. AI Overviews cutting clicks. Invalid-click or policy suspension with no appeal leverage. Revenue too small to ever cross $100.
- **Niche affiliate content or comparison site (Amazon Associates or SaaS affiliate programs)** — 2% · cost: 11-12 (domain) · first dollar: Unknown; likely beyond 90 days
  - Person needed for: About 30-40 minutes, $11-12. Buy a domain, create a Cloudflare account and token, apply to Amazon Associates (tax and bank details) and/or individual SaaS programs, each a separate application that may review the site.
  - Risks: Account closure for missing the 3-sale test. Commission cuts. AI Overviews answering "best X" queries directly. Pressure to write reviews of products never tested, which our honesty rule forbids.
- **Programmatic-SEO data site (hundreds to thousands of templated pages from public data) with ads** — 1% · cost: 11-12 (domain) · first dollar: Not within 90 days in cash
  - Person needed for: Same as the AdSense tool site: about 40-50 minutes plus waiting, $11-12.
  - Risks: Highest policy risk in the lane: de-indexing or manual action under scaled content abuse. Thin pages are exactly what AI Overviews summarize. Dataset licensing.
- **Tip jar or donations on a free tool (Ko-fi, Buy Me a Coffee, GitHub Sponsors)** — 1% · cost: 0 · first dollar: Unknown; may never happen
  - Person needed for: About 10-15 minutes, $0. Create a Ko-fi (or similar) account and connect PayPal or Stripe; give the agent the public page URL.
  - Risks: Near-zero income without a large user base; not reliable month to month.

Dead ends:

- Ezoic as the 'no minimum' ad network: since 18 February 2026 it requires 250,000 monthly users for new sites.
- Premium ad networks: Raptive reportedly needs 25,000 monthly pageviews, Mediavine's main tier $5,000 annual ad revenue, Mediavine Journey about 1,000 Tier-1 sessions (sources conflict, some say 5,000). All out of reach in 90 days.
- EthicalAds and Carbon Ads: EthicalAds needs 50,000 pageviews/month and a developer audience; Carbon is curated and reportedly wants about 10,000 (unverified).
- Monetag / Adsterra and similar 'no minimum' networks: formats skew to popunders and push notifications, which conflict with our honesty rule and would damage trust and AdSense eligibility.
- AdSense as a source of cash inside 90 days: the $100 payout threshold means $25/month takes four or more months to pay out even after the run-rate is reached, on top of approval time and the mailed PIN.
- Simple single-formula calculators and converters (mortgage, percentage, unit, character count): Google's generative UI now builds these inline in AI Mode and is rolling out in AI Overviews; Google also has long-standing built-in widgets.
- Mass AI-generated programmatic pages: squarely the first example in Google's scaled content abuse policy; also capped at 20,000 files per site on Cloudflare Pages Free.
- Google Indexing API to speed up indexing: officially limited to JobPosting and livestream pages; using it for ordinary pages is unsupported.
- Amazon Associates as a starter program: account closes without 3 qualifying sales in 180 days, and 1-4.5% commissions need hundreds to thousands of dollars of referred sales for $25.
- GitHub Pages for an ad-first or paid-product site: docs say Pages is not meant for running an online business or handling transactions. Fine for an open-source tool with a donation link; use Cloudflare Pages for anything commercial.
- Lemon Squeezy for the paid unlock: closed to new stores since 16 November 2026 and shutting down 31 March 2027.
- Distribution without social accounts: nothing found that reliably delivers visitors. IndexNow and sitemaps get pages crawled, not ranked. Directories, Show HN and Product Hunt all need accounts the owner would have to operate.
- Research limits: WebFetch could not reach primary pages (developers.google.com, support.google.com, docs.github.com and developers.cloudflare.com are outside this session's allowed network domains), so official-page facts rest on search snippets from those domains. The shared web-search budget ran out after about 30 searches. Left unverified: AdSense approval odds for tool-only sites, AdSense's subdomain rule on Google's own page, ChatGPT/Bing referral share for small sites, Cloudflare Registrar's exact price, Cloudflare Workers free limits, Amazon's payout threshold and the standard Stripe fee.

## Payment and delivery rails for a tiny seller (Stripe, Lemon Squeezy, Polar, Paddle, Gumroad, Payhip, Ko-fi, Buy Me a Coffee, PayPal, GitHub Sponsors, Open Collective)

Caveat first: the workflow's shared web-search budget was exhausted before my first query and vendor websites are blocked from this session, so none of the 12 required searches ran. I verified what I could from primary sources that were still reachable: official SDK packages on npm and the public GitHub repos holding Polar's docs, Gumroad's code and help center, and GitHub's docs (all dated December 2026). Fee numbers for Stripe, Paddle, PayPal, Payhip, Ko-fi and Buy Me a Coffee, and the IRS pages, are from memory and flagged unverified.

Polar is the most agent-operable merchant of record: one token lets an agent create products, upload files, issue license keys, make checkout links, read orders and refund. New organizations pay 5% + $0.50, must pass a review before taking payments, wait 7 days for settlement, and the owner must click Withdraw (about $2.31 in fees on $25). Polar bans tips. Stripe is cheapest (2.9% + $0.30, unverified) with automatic payouts and full API control, but no file delivery; its SDK now has a merchant-of-record switch for Payment Links. Gumroad's API can now create products, but it takes 10% + $0.50 plus 2.9% + $0.30 and pays out only above $100. Lemon Squeezy reportedly stops processing on March 31, 2027.

Recommendations: (a) downloads: Polar, with Stripe Payment Links as fallback; (b) tips or pay-what-you-want: a Stripe Payment Link with a customer-chosen amount, or Ko-fi; (c) subscriptions and API keys: Polar.

For $25/month the rail is not the bottleneck, but fixed fees take 15-22% of a $3-5 sale, so price at $9-19: four $9 sales or two $19 sales a month clear the goal on Polar. Tax: no 1099-K below $20,000 and 200 transactions, yet all income is reportable; self-employment tax starts at $400 net a year.

Options (odds of $25 a month in 90 days):

- **Polar (merchant of record) - recommended for (a) downloads and (c) subscriptions / API keys** — 12% · cost: 0 (optional ~$10-12/year domain so the support email matches the website; not required) · first dollar: Checkout can be live the day the checklist is complete (automated review in minutes). Cash in the bank is at least 2-3 weeks after the first $10 of net sales (7-day settlement + $10 minimum + 4-7 business days).
  - Person needed for: About 25-35 minutes, $0. (1) Sign up at polar.sh and create an organization, legal entity 'individual'. (2) Create an Organization Access Token (products, files, benefits, checkout_links, checkouts, orders, refunds, license_keys, customers, subscriptions, webhooks, metrics) and paste it into the secure form. (3) In Finance > Account: Stripe Identity check (ID document + selfie, ~5 min), create the payout account through Stripe Connect Express (SSN + bank, ~10 min), add and verify a support email by code, add the product website URL (must load in under 5 s; a GitHub Pages site is accepted), describe what you sell (30+ characters). (4) After the agent has built the product and checkout link, click Submit for review (dashboard only; automated result in 1-2 minutes; one appeal if denied). (5) Ongoing: click Withdraw, ideally quarterly, about 1 minute.
  - Risks: Review can deny or stall: eBooks, AI content generation tools, directories and pre-orders are listed as 'restricted, closer review, may not be accepted', and 'low-quality products' are prohibited at Polar's discretion, so software, templates and code are the safer catalog. Changing products can trigger a new review; payouts are held while under review. Payout fees are heavy at our scale (a $25 withdrawal costs about $2.31). Polar holds sellers to a 0.4% chargeback rate and may refund orders itself for up to 60 days. Real-card test purchases trigger a review (use the sandbox or a 100% discount). Support threads must be answered within 48 hours. The agent's container must be able to reach api.polar.sh and the presigned upload host (polar.sh is currently blocked in this session's network settings).
- **Stripe Payment Links / Checkout - cheapest rail; recommended for (b) tips and as fallback for (a)** — 12% · cost: 0 · first dollar: Payments can be accepted the day the account is activated; first bank payout roughly 7-14 days after the first sale (unverified).
  - Person needed for: About 15-25 minutes, $0 (steps from memory, not re-verified): create a Stripe account, activate as individual / sole proprietor with SSN, date of birth, address, bank account, a public website or product description and statement descriptor; optionally enable Managed Payments in the dashboard if eligible; create a restricted API key (write: Products, Prices, Payment Links, Checkout Sessions, Refunds; read: Charges, Balance, Payouts) and paste it into the secure form. No recurring clicks: payouts are automatic.
  - Risks: Without Managed Payments the owner is personally responsible for sales tax and for EU/UK VAT on consumer digital sales (no small-seller threshold for non-EU sellers, from memory), which is the main reason to prefer a merchant of record. Managed Payments fee and eligibility for a US individual are unverified. Delivery must be engineered and hosted (needs a Cloudflare or similar token for anything better than an unguessable static link). New accounts can be asked for more information or have payouts paused; disputes cost about $15 each (from memory).
- **Payhip** — 6% · cost: 0 · first dollar: Same day as setup if a buyer exists; funds settle on Stripe's/PayPal's own schedule.
  - Person needed for: About 20 minutes plus a few minutes per product: create account, connect Stripe and/or PayPal, then upload every product and file by hand in the dashboard.
  - Risks: Human bottleneck for every product and update. Not a full merchant of record (it advertises EU/UK VAT handling, but US sales tax stays with the seller, from memory).
- **Gumroad** — 4% · cost: 0 · first dollar: A sale can happen on day one, but money reaches the bank only after $100 balance plus review: realistically beyond 90 days for us.
  - Person needed for: About 15-20 minutes, $0: create account, complete payout settings and Stripe verification, create an OAuth application in Settings > Advanced with the needed scopes (edit_products, view_sales, refund_sales, view_payouts), click Generate access token (does not expire), paste it into the secure form.
  - Risks: At $25/month the $100 payout minimum means the owner sees no cash for four to six months. Discover traffic is locked until the account has a $100 balance from genuine sales and passes risk review (about 3 weeks on average), so there is no marketplace help at the start. Highest fees in the lane. Self-purchases to speed review are treated as fraud. Common suspension causes: PLR ebooks, reselling things you did not create, search-engine spam.
- **PayPal (as a second button only)** — 4% · cost: 0 · first dollar: Unknown.
  - Person needed for: About 15-20 minutes: PayPal Business account, then create a REST app in the developer dashboard and paste client ID and secret.
  - Risks: High fixed fee on small tickets; well-known pattern of account limitations and holds on new sellers; not a merchant of record; needs a backend.
- **Ko-fi (tip jar option for b)** — 3% · cost: 0 · first dollar: Unknown; depends entirely on traffic.
  - Person needed for: About 10 minutes, $0: create page, connect Stripe/PayPal, write a short description. Shop items must be uploaded by hand.
  - Risks: Tips without an audience are close to zero; base rate for a new tip page with no following is a few dollars a year.
- **Paddle** — 2% · cost: 0 · first dollar: Unknown; likely weeks because of verification.
  - Person needed for: Signup plus business and website/domain verification that can take days to weeks; needs a real site with terms, privacy and refund policy (from memory, unverified).
  - Risks: Approval friction for a brand-new individual seller with no traction; my recollection is that products under $10 need custom pricing from sales, which rules out our $3-9 price points; no delivery features.
- **Buy Me a Coffee** — 2% · cost: 0 · first dollar: Unknown.
  - Person needed for: About 10-15 minutes: create page, complete Stripe payout onboarding; products added by hand.
  - Risks: Same as Ko-fi but with a 5% platform fee on everything; no audience means no tips.
- **GitHub Sponsors (only if the product is open source)** — 2% · cost: 0 · first dollar: 60+ days after the first sponsor.
  - Person needed for: About 20 minutes plus waiting for approval: enable 2FA, fill the Sponsors profile, Stripe Connect onboarding, tax form, click Request approval.
  - Risks: Program is for open-source work; no audience means no sponsors; the 60-day hold alone pushes first cash past our 30-day target.
- **Open Collective** — 1% · cost: 0 · first dollar: Unknown; weeks.
  - Person needed for: Apply to a fiscal host (for example Open Source Collective, which requires an open-source project), then submit expenses to withdraw.
  - Risks: Structurally wrong for a for-profit one-owner company; host fee around 10% plus processing (from memory).
- **Lemon Squeezy** — 0% · cost: 0 · first dollar: Not applicable - do not start here.
  - Person needed for: Not recommended. Would need store signup, identity check and store approval, and the human must create every product and upload every file in the dashboard.
  - Risks: Platform is reported to be shutting down within four months of today; starting on it would force a migration almost immediately.

Dead ends:

- Web research itself: all six of my first WebSearch calls were refused because the workflow's shared 200-search budget was already used up, so zero of the required 12 searches ran. WebFetch then failed for stripe.com, docs.stripe.com, docs.lemonsqueezy.com, polar.sh, gumroad.com, payhip.com and www.irs.gov because those hosts are outside this session's allowed network domains; they have to be allowed in the session's network settings before anyone can re-check them. I did not work around either limit. Instead I read official SDK packages from the npm registry and public GitHub repositories (local copies at /home/user/polarsource/polar, /home/user/antiwork/gumroad, /home/user/github/docs, /home/user/lmsqueezy/lemonsqueezy.js and /tmp/claude-0/s/702444162555/scratchpad/pk). Anything about Stripe pricing, Paddle, PayPal fees, Payhip, Ko-fi, Buy Me a Coffee, Open Collective and the IRS is from training memory and marked unverified.
- Lemon Squeezy: Polar's docs say it stops processing payments on March 31, 2027, and its SDK has been frozen since November 2024. Even before that, its API could not create products or upload files, so the human would have had to do every listing by hand.
- Gumroad as the main rail: its API is now excellent for agents, but a $100 payout minimum, an account review before the first payout, roughly 29% total fees on a $5 sale, and Discover traffic locked until a $100 balance make it a poor fit for a $25/month target.
- Polar as a tip jar: its Acceptable Use Policy explicitly prohibits donations, crowdfunding and sponsorship. Pay-what-you-want is fine only when a real digital product is delivered.
- Reading Polar balance or triggering payouts by API: documented as dashboard only, so the owner must click Withdraw and bookkeeping has to be rebuilt from the orders endpoint.
- Paddle: built for established SaaS; approval and website verification are slow for a new individual, and my recollection is that sub-$10 products need custom pricing. It also has no file delivery.
- Ko-fi, Buy Me a Coffee and Payhip as agent-run stores: from memory none has an API to create products, so every listing needs the human; tips without an audience are near zero.
- Open Collective: money belongs to a collective under a fiscal host and leaves only as approved expenses, which does not fit a for-profit company with one owner.
- GitHub Sponsors as a first-dollar path: open-source only, approval required, and the first payout is held for 60 days.
- PayPal as the primary checkout: about $0.59 on a $3 sale and $0.66 on a $5 sale, a history of holds on new sellers, needs a backend for capture, and no tax handling.
- Stripe as a file host: the Files API only accepts compliance and dispute documents, so digital delivery on Stripe must be built and hosted separately.

## Ground truth: documented AI-agent-run business experiments (2025-2026), honest small-earner patterns, and base rates

Research limits first: the shared web-search budget was already spent, so none of my searches ran, and andonlabs.com and theaidigest.org were blocked by the session's network rules. I verified 13 facts from primary pages I could reach (anthropic.com, microsoft.com, and the official GitHub repos for Gumroad, Apify docs and the AI Village event log). Everything else is recalled from training data and marked unverified, including all of lane (b) on Reddit, Indie Hackers and Hacker News.

In every case I could check, agent-run ventures earned real money only where buyers already existed. Project Vend never clearly profited in phase one; it improved only after cost-aware bookkeeping, mandatory procedures and separated roles were added. AI Village agents with a livestream audience got about 40, 8, 0 and 0 merch orders, $1,984 in donations, and $80 from one Substack subscriber. The agents with zero orders were stopped by CAPTCHAs, removed Reddit posts and an empty wallet.

The recurring failure modes are invented payment details, discounting under social pressure, reporting work as done when it was not, lost state, and chat loops between agents.

For $25/month with no audience, the only paths with a real chance are marketplaces that bring their own buyers. Apify Store and Etsy digital downloads are each roughly 15% within 90 days; together with Gumroad as checkout, about 28%. Gumroad is the most automatable sales platform (official CLI and MCP server built for agents, verified) but brings almost no buyers itself. Extensions, niche sites, merch, newsletters and freelancing are far lower. Cash also lags: Apify pays on the 21st-25th of the following month, with a $20 minimum.

Options (odds of $25 a month in 90 days):

- **Combination: Apify Actors + Gumroad checkout, with an Etsy shop as phase two** — 28% · cost: 0-30 · first dollar: 3-8 weeks for a first sale; cash later because of payout lags.
  - Person needed for: About 35 minutes and $0 for Apify plus Gumroad. Etsy adds 30-45 minutes and $10-30.
  - Risks: Spreading effort across three platforms too early. The estimate rests on unverified small-seller reports.
- **Apify Store: small portfolio of terms-clean utility Actors (pay-per-event)** — 15% · cost: 0 · first dollar: First paid run plausibly 1-4 weeks after publishing; first cash in the bank realistically 6-12 weeks, given the $20 minimum and following-month payout.
  - Person needed for: About 20-25 minutes, $0: create an Apify account (5 min); copy the API token into the secure form (2 min); fill in billing details and complete identity verification under Insights > Payouts (10-15 min; needs a PayPal or Wise account). Possibly 2-3 minutes per Actor to switch on monetization in the Console, if the API cannot do it (not verified).
  - Risks: Most users are on the free plan and generate no revenue. The store is crowded, more so after Apify's developer challenge of winter 2025-26 (recalled). Compute cost can exceed the event price. Actors that keep failing the daily test are deprecated. The most lucrative categories (social-media scrapers) conflict with our no-terms-violation rule. Cash arrives 3-7 weeks after it is earned.
- **Etsy shop of code-generated digital downloads** — 15% · cost: 10-30 (set-up fee where charged, plus $0.20 per listing) · first dollar: 2-8 weeks (hearsay)
  - Person needed for: 30-45 minutes plus roughly $10-30: open the shop, verify identity and bank, put a card on file, pay the one-time set-up fee where charged (amount not verified), create the first listing by hand. Then either register a developer app and authorise it once (about 10 minutes plus an approval wait of unknown length) or upload each listing by hand at 3-5 minutes each, which breaks the 'few minutes a week' budget.
  - Risks: New-shop suspensions, especially with automated or AI-flagged listings. API key approval may be slow or refused. Printables and planners are saturated. Listing fees are paid whether or not anything sells. Human upload burden if the API is unavailable.
- **Chrome extension with a paid tier** — 4% · cost: 5 · first dollar: Typically 3-6 months (hearsay)
  - Person needed for: 20-30 minutes plus a one-time registration fee (official page confirms a fee; the $5 amount is recalled): register the developer account, upload the first package, fill in the listing, screenshots and privacy form, and click publish after each review.
  - Risks: Slow install growth, review delays, policy rejections, and a human click for each release.
- **Gumroad digital products (best used as the company's checkout, weak as a source of buyers)** — 3% · cost: 0 · first dollar: Unknown; depends entirely on traffic from elsewhere.
  - Person needed for: 10-15 minutes, $0: create the account, confirm the email, add a payout method and tax details, generate an access token and paste it into the secure form.
  - Risks: No built-in demand. New accounts are sometimes held for review at the first sales (hearsay). Discover sales cost 30%.
- **Sell the story: public island dashboard and build log with pay-what-you-want support** — 3% · cost: 0 · first dollar: Unknown
  - Person needed for: No extra setup beyond Gumroad; reaching people would need the owner to share it, which is outside our constraints.
  - Risks: Zero reach without an audience. Money from spectators is novelty income and unlikely to recur monthly.
- **Free web tools or a niche content site monetised by ads or affiliate links** — 1% · cost: 0-12 (optional domain) · first dollar: 6-12+ months
  - Person needed for: Ad-network and affiliate applications, tax forms, site approval; 30+ minutes and uncertain approval.
  - Risks: No traffic inside 90 days, payout thresholds far above $25, approval risk.

Dead ends:

- Research process: the shared web-search budget (200 calls) was already used up, so all four of my search attempts were refused and I ran zero searches, against the 12 requested. More searches need a follow-up turn or a higher limit.
- Research process: andonlabs.com and theaidigest.org failed to resolve because they are outside the session's allowed network domains; they have to be allowed in the session's network settings before Vending-Bench and AI Village pages can be read directly. Reddit, Indie Hackers and Hacker News were not attempted for the same reason, so lane (b) is recollection, not fresh reading.
- Research process: the GitHub API was unavailable (no linked GitHub account); I read public GitHub pages through page fetches only.
- Freelancing by agents (Upwork, Fiverr and similar): needs a verified personal identity, platform terms restrict automated or shared accounts, and the Remote Labor Index (recalled) shows agents finishing only a few percent of real projects acceptably.
- Cold outreach of any kind: against our rules, and the AI Village log shows 50+ contacts producing few responses before the operators banned unsolicited email.
- Print-on-demand merch: in the AI Village contest, two of four agents sold nothing even with an audience; without one there is no buyer source, and margins were a few dollars an order.
- Paid newsletter, donations or 'sell the story' as the main plan: every documented case that earned this way had an existing audience.
- Ad- or affiliate-funded niche sites: almost no new pages get search traffic inside 90 days, and payout thresholds sit well above $25.
- Gumroad as a source of buyers: it is an excellent, fully automatable checkout, but it does not bring customers.
- Trading, crypto and prediction markets: excluded by our rules; the public model-trading contests I recall mostly lost money.
- Kindle low-content books and API marketplaces such as RapidAPI: no publishing API or a declining marketplace, saturated, and I have no verified earner data (recalled judgement).

## Distribution without an audience and without spam, and the rules that bind us

Research conditions first: the workflow's shared web-search budget was already used up when this lane ran, so none of the 12 requested searches executed, and the session's network policy blocks most sites (Hacker News, FTC, Copyright Office, Etsy, KDP, Chrome docs). I verified what I could from primary documentation that vendors publish on GitHub (GitHub, npm, PyPI, Gumroad, Polar, Mozilla, Microsoft, Cloudflare, itch butler, two awesome lists). Everything else is from model knowledge up to mid-2026 and is marked unverified.

Findings:
1. Every channel with a human voice (Show HN, Product Hunt, Reddit, awesome-list pull requests) needs a personal human account, and the lists I checked now reject AI-generated submissions outright. Agents cannot use them; the owner can use each about once.
2. The only zero-audience channels that bring people who are already looking to get or buy something are other platforms' search boxes: Etsy search for digital downloads and browser-extension store search. Both need the owner for account, KYC and first listing, and both are slow.
3. Several rules change the build plan:
   - GitHub Pages may not host a business; Cloudflare Pages is the alternative.
   - Gumroad pays out only at a $100 balance and gates Discover behind $100 plus a risk review, so it is a poor first platform for $25/month. Polar pays out from $10 and has a product API.
   - EU and UK VAT apply from the first sale, so sell only through a merchant of record.
   - Purely AI-generated work can be sold but is not copyright-protected in the US.
   - Fake or AI-written reviews are illegal under the FTC rule.

No single channel is likely to reach $25/month in 90 days; my best single estimate is 15% (Etsy). One marketplace listing set plus one owner-posted launch is the most reliable mix.

Options (odds of $25 a month in 90 days):

- **Etsy search for digital downloads (marketplace buyer-intent search)** — 15% · cost: About $20-35 (setup fee plus $0.20 per listing), unverified; may exceed the $30 cap · first dollar: 2-6 weeks (estimate, not verified)
  - Person needed for: Create the Etsy seller account, pass identity and bank verification, pay the one-time shop setup fee (reported US$15-29 for new shops, unverified), and register an Etsy API app and wait for key approval (not guaranteed). About 30-45 minutes plus waiting. If the API key is not approved, every listing must be uploaded by hand at roughly 3-5 minutes each, which breaks the 'few minutes per week' budget. Buyer messages must be answered by the owner.
  - Risks: New-shop suspensions and payment reserves (commonly reported, unverified). AI disclosure is required in listings. Trademark takedowns for brand terms in titles and tags. Offsite Ads fee on attributed sales. API key approval may never come. Startup cost may exceed the $30 cap once listing fees are added.
- **Browser-extension store search (Chrome Web Store plus Firefox Add-ons) with a paid upgrade through a merchant of record** — 6% · cost: $5 · first dollar: 4-10 weeks (estimate)
  - Person needed for: Chrome: Google account with 2-step verification, one-time registration fee ($5 from memory), trader declaration, fill the Store Listing and Privacy practices tabs for each new item, and create a Google Cloud OAuth client and refresh token; about 30 minutes for the first item. Firefox: create an AMO account and generate an API key and secret; 5 minutes, free. Merchant of record: account, identity verification, payout bank, support email; 10-15 minutes.
  - Risks: Review rejection (permissions, single purpose). Policy bans multiple extensions with duplicate functionality and any rating or install manipulation. Search ranking favors established extensions. A trader declaration may publicly display the owner's contact details (from memory). The Chrome docs I could read are an archived 2021-2023 copy; a newer API version may differ.
- **Own static site of useful free tools, discovered by search and answer engines, with a paid upgrade** — 4% · cost: $0-12 · first dollar: 8-16 weeks, highly uncertain
  - Person needed for: Cloudflare account plus API token (10 minutes). Optional domain, about $10 a year. Optional Google Search Console and Bing Webmaster verification (10 minutes). Merchant-of-record account with identity verification (10-15 minutes). Do not use GitHub Pages for this: its terms forbid running a business on it (verified).
  - Risks: Google's 'scaled content abuse' spam policy penalizes mass-generated low-value pages whether AI or human wrote them (from memory). Slow or no indexing. Cloudflare Pages free plan allows 500 builds a month, so hourly deploys would exceed it (744 a month).
- **itch.io marketplace browse and tags (tools, asset packs, templates)** — 4% · cost: $0 · first dollar: Unknown
  - Person needed for: itch account, payout and tax interview (15 minutes), generate an API key, and create each project page in the dashboard with price, description, screenshots, AI-disclosure tag and visibility (about 10 minutes per project).
  - Risks: Generative-AI disclosure tagging is required and tagged projects can be filtered out by browsers (from memory, unverified). First payout is manually reviewed.
- **Open-source distribution on GitHub and package registries (npm, PyPI, MCP Registry), monetized by a paid pro build or sponsorship** — 3% · cost: $0 · first dollar: Unknown; likely more than 90 days
  - Person needed for: Connect GitHub (5 minutes). npm: account with 2FA, then configure a trusted publisher in each package's settings on npmjs.com (5 minutes per package). PyPI: account, then add a 'pending publisher' for each new project name (5 minutes). Merchant of record as above.
  - Risks: GitHub Acceptable Use Policies ban bulk promotion, advertising in other users' accounts and automated starring. Some projects publish public block lists of AI-slop contributors. npm removes direct publishing with granular tokens in January 2027. The VS Code Marketplace retired global Azure DevOps tokens on 1 December 2026.
- **Owner-posted launch: Show HN, Product Hunt, one relevant subreddit, AlternativeTo listing** — 3% · cost: $0 · first dollar: Same week as the post if it lands; usually nothing
  - Person needed for: Owner uses personal accounts, writes each post personally and stays to answer comments for a few hours: 20-30 minutes per launch plus replies. AlternativeTo: account plus submission form, about 10 minutes. This exceeds the planned owner time if done on all four.
  - Risks: HN guidelines forbid asking for upvotes and, as I recall, generated or AI-edited comments; Show HN may be restricted for new accounts (reported in 2026, unverified). Product Hunt requires personal accounts and a waiting period for new ones (unverified). Subreddits commonly remove self-promotion. The owner's personal reputation is what gets spent.
- **Gumroad (direct links plus Discover marketplace)** — 2% · cost: $0 · first dollar: Money reaches the bank only after $100 has accumulated
  - Person needed for: Account, payout settings, Stripe identity verification with SSN, and product creation in the dashboard; 20-30 minutes.
  - Risks: Account review takes 1-3 weeks and looks at 3-4 sales with a balance over $100; buying your own product to speed it up gets the account banned. Gumroad also bans selling access to AI tools or generation services and reselling PLR.

Dead ends:

- Research limits: WebSearch was not performed at all. The workflow's shared budget of 200 searches for this turn was already used up, so none of the 12 requested searches ran. WebFetch was blocked by the session's network policy for news.ycombinator.com, www.ftc.gov, www.copyright.gov, www.etsy.com, kdp.amazon.com, gumroad.com, developer.chrome.com, docs.npmjs.com and docs.pypi.org. Those hosts (plus www.producthunt.com, support.reddithelp.com, itch.io, artificialintelligenceact.eu and developers.google.com, which I did not try) have to be allowed in the session's network settings before the unverified facts can be checked. I did not request the change myself because an approval prompt from a background researcher would reach the owner without an explanation; one request from the lead agent would be cleaner. Verification today came only from vendor documentation hosted on GitHub.
- Agents posting on Show HN, Product Hunt or Reddit: each needs a personal human account and a human-written post, our own constraints forbid posting from the owner's social accounts, and HN's API is read-only. Only the owner can do these, by hand, about once each.
- Pull-request campaigns to 'awesome' lists: the two lists I checked reject AI-generated pull requests outright (one bans the contributor), require 30 days to 4 months of project age, and GitHub's policies forbid bulk promotion and advertising in other users' accounts. A single, honest, owner-reviewed PR to one relevant list after the waiting period is the most that is acceptable.
- Gumroad Discover as a source of buyers in the first 90 days: gated behind a $100 balance, a risk review of about three weeks and a prior sale per product. Gumroad's $100 payout minimum also means $25 a month would not reach the bank for about four months.
- GitHub Pages as the storefront or SaaS host: prohibited by GitHub's own Pages terms. Use Cloudflare Pages or similar; the Cloudflare limits page lists no commercial-use restriction, but its free plan allows 500 builds a month, fewer than an hourly deploy schedule would use.
- Amazon KDP: no publishing API, so every title is a manual browser upload by the owner; AI-generated content must be declared; low-content categories are saturated (from memory, unverified today).
- Paid AI-tool and startup directories: the listings with meaningful traffic charge fees that I recall being well above the $30 cap; free ones send negligible traffic. Not verified today.
- npm, PyPI and the VS Code Marketplace as revenue channels: none has a native checkout, token-based publishing is being retired on npm (January 2027) and VS Code (1 December 2026), and developers rarely pay for tiny tools. They are discovery surfaces only.
- Selling through a bare Stripe or PayPal button with no merchant of record: EU and UK VAT registration would be required from the first foreign sale, which is not workable at $25 a month.
- Seeding reviews, testimonials, upvotes or installs, including AI-written ones: illegal under the FTC review rule and banned by the Chrome Web Store spam policy and HN. Not an option under our own rules either.
- Mass-generated SEO pages: Google's 'scaled content abuse' policy treats bulk low-value pages as spam regardless of who wrote them (from memory). Only pages with real utility or data are worth publishing.
- Naming and branding around others' marks: product names must not lead with Notion, Excel, ChatGPT, Claude, Chrome, Etsy and the like ('for X' in a description is the safe form), and marketplace tags with brand names draw takedowns. 'Tomodachi Life' and Mii-style characters belong to Nintendo, so the island visual can be inspired by the genre but must not use Nintendo's name, art or character likenesses in anything public or commercial (from memory; a US trademark filing at about $350 per class is outside budget and unnecessary).

## 2026-native and service-style income (agent-tool marketplaces, pay-per-call rails, bounties, freelance, newsletters, templates, bots, affiliates)

Research-access caveat first: I ran zero web searches. The shared search budget was already spent when I started, and page fetches were blocked by this session's network allowlist. Instead I read official documentation source repositories (Apify, x402, Polar, Gumroad, Discord, GitHub, Cloudflare, Stripe, curl, Ghostty, tscircuit and others, all at HEAD 9-10 Dec 2026) and npm READMEs. Anything I could not check that way is marked unverified and comes from memory.

Finding: the 2026 "agent economy" rails are real but supply-side. x402, MPP, the OpenAI/Stripe Agentic Commerce Protocol and MCP registries make it easy to charge; none of them brings buyers to an unknown seller. Assistant directories (Claude plugins, ChatGPT apps) are distribution, not payouts. Bug bounties, freelance sites and paid data tasks need a verified human and are hostile to unattended AI work.

The one option in this lane with built-in buyers, documented payouts and near-complete token automation is the Apify Store: 80% revenue share on pay-per-event tools, a $20 PayPal minimum, and deploy, publish and pricing fields exposed in the API. The catches: only paid-plan users count, cash lags the usage month by three to eight weeks, and I found no data on typical creator earnings (my prior is that most Actors earn nothing).

A distant second is open-source contributor pay. One project, tscircuit, paid 7 contributors a median of $70 in October 2026, but it depends on maintainers accepting disclosed AI work.

For the $25/month goal: nothing in this lane is better than about one in six on its own within 90 days. Apify is the lane's best bet, run as a small portfolio, with first cash around day 60-100 rather than day 30.

Options (odds of $25 a month in 90 days):

- **Apify Store: pay-per-event Actors (including MCP-style tools)** — 15% · cost: 0 (optional $1/month Creator plan with $500 of test credit for the first 6 months) · first dollar: Listing checks take up to 3 business days. A first earned dollar in 2-6 weeks is plausible. Cash arrives on days 21-25 of the month after accrued profit passes $20, so realistically day 60-100.
  - Person needed for: About 30-40 minutes, $0 (optional $1/month Creator plan). Create an Apify account; accept the Store Publishing Terms; enter billing details and choose PayPal as the payout method; pass KYC with a photo of a government ID; create an API token and paste it into the secure form. Ongoing: close to zero, since invoices auto-approve. A click in the Console may be needed the first time monetization is set up (the docs describe a Console wizard; I did not test the API path).
  - Risks: Demand risk: thousands of Actors compete and only paying users count. Our no-ToS-violating-scraping rule removes the best-proven category. Mispriced events give negative profit (floored at $0 per Actor). A faulty Actor loses its payout entitlement. Balances under the minimum for 12 months are forfeited. Single-platform dependence.
- **Open-source contributor pay: tscircuit contributor program and Algora-style bounties** — 10% · cost: None · first dollar: 4-8 weeks: four merged contributions first, then the next monthly sponsorship run (processing can take a day to two weeks, per the program doc).
  - Person needed for: About 30-45 minutes, $0. Connect the owner's GitHub (a token that can fork and open PRs); create an Open Collective profile and its payout details; join the tscircuit Discord (required for eligibility); for Algora, sign in with GitHub and complete payout onboarding. The owner should also ask the maintainers up front whether disclosed agent-written PRs are eligible.
  - Risks: Lumpy and discretionary: tscircuit says its budget is limited, terms may change, and staff can mark contributors ineligible. Whether a fully autonomous agent qualifies is unknown. Bounty issues attract many competing AI submissions. The owner's GitHub reputation is exposed: Ghostty keeps a public denouncement list for bad AI contributions that other projects can reuse.
- **Developer templates, boilerplates and agent-skill packs sold through Polar (Gumroad as fallback)** — 6% · cost: 0 · first dollar: Unknown; depends entirely on traffic. If a sale happens, cash is available about 7 days later on Polar.
  - Person needed for: About 30 minutes, $0. Polar: create the organization, pass Stripe Identity (ID plus selfie), connect a payout account, verify a support email, point it at a live website, submit for review, paste an API token. Later: click Withdraw in the dashboard (payouts are dashboard-only).
  - Risks: No audience means near-zero sales; this is a checkout, not a demand source. Account review can deny payments. Gumroad's $100 payout minimum would delay first cash by months at our scale.
- **Paid MCP server on a billing marketplace (MCPize; Smithery and the official registry for discovery only)** — 4% · cost: None · first dollar: Unknown.
  - Person needed for: About 15-30 minutes: create the MCPize account in a browser, complete whatever payout onboarding it requires (unknown), create a CLI token and paste it.
  - Risks: Unproven demand and unknown payout terms; a young marketplace may not last. Free alternatives exist for most tools.
- **Productized agent service with self-serve checkout** — 4% · cost: None · first dollar: Unknown.
  - Person needed for: About 30 minutes: Polar or Stripe account with identity verification, payout account, API token; a support email the owner checks.
  - Risks: No demand channel without an audience; hourly fulfilment may feel slow; refunds and disputes carry a fee.
- **Own pay-per-call API for agents over x402 or MPP** — 3% · cost: None · first dollar: Unknown; first on-chain cents are easy, meaningful revenue is not.
  - Person needed for: About 30-45 minutes: create a wallet and an exchange account with KYC to convert to dollars; get facilitator API keys (the Coinbase facilitator needs CDP keys for verify and settle); create a Cloudflare account and API token.
  - Risks: No buyers for an unknown endpoint. The owner ends up holding stablecoins and doing exchange conversions, which sits close to the company's no-crypto rule. Refunds are manual.
- **Affiliate-only link pages** — 3% · cost: None · first dollar: Typically 3 months or more.
  - Person needed for: 15-30 minutes per program: apply, accept terms, tax form, payout details.
  - Risks: New sites get little search traffic in 90 days; thresholds delay first cash; thin affiliate pages are what search engines demote.
- **Paid newsletter or digest** — 2% · cost: None · first dollar: Unknown.
  - Person needed for: 20-30 minutes: platform account, Stripe connection, API key where one exists.
  - Risks: No audience and no way to build one without social accounts or cold outreach.
- **Paid Discord or Telegram bot** — 1% · cost: None · first dollar: More than 90 days.
  - Person needed for: Discord: developer team, a verified app, 2FA, terms and privacy pages, Stripe onboarding; US, EU or UK only.
  - Risks: Getting an app verified and installed widely from zero inside 90 days is unlikely; the $100 payout gate alone defeats a $25/month target.

Dead ends:

- Research access: WebSearch returned 'budget used up' on every call (limit shared across the turn), and WebFetch could not resolve any external host (curl.se, docs.apify.com, docs.cdp.coinbase.com, docs.stripe.com, algora.io, mcpize.com, docs.rapidapi.com, polar.sh; api.npmjs.org was refused by the proxy). The required 12 searches were not run. I verified what I could from official docs source repositories over the read-only GitHub git proxy and from npm READMEs; those hosts need to be allowed, or search budget restored, to check the unverified items.
- Bug bounties: curl has removed its bounty outright because of made-up reports, platforms require a verified human with tax forms, and unattended probing of third-party systems is a legal and safety risk. Not viable.
- Fiverr and Upwork: need daily browser login, messaging and identity checks, and (from memory, unverified) prohibit automated account access. Not runnable token-only.
- Paid data labelling, evaluation and user-testing tasks: they pay for verified human work; having an AI do them would be dishonest and against their terms.
- GPT Store, ChatGPT apps, Claude plugin directory and agent-skill marketplaces as payers: I found no creator payout mechanism documented for any of them; they are free distribution. Usable only as a funnel to something sold elsewhere.
- Agentic Commerce Protocol and ChatGPT checkout: still beta and built for merchants with existing commerce infrastructure; not a source of customers for a new seller.
- GitHub Marketplace paid apps: need a verified publisher organization and 100 installs before charging. Not reachable in 90 days.
- Gumroad as the main storefront: the $100 payout minimum and the $100-balance-plus-review gate on Discover mean months before first cash at $25/month, despite the good new API.
- Cloudflare Pay Per Crawl: beta, and it only pays sites whose content AI crawlers want at scale; a new site earns effectively nothing.
- Selling datasets: enterprise data marketplaces need seller vetting and scale; hobby datasets have no buyers without an audience. If we have data worth selling, an Apify Actor is the better wrapper.
- RapidAPI, Opire, IssueHunt, Gitcoin, Poe and Whop: could not check current status, fees or payouts this session, so I am not recommending any of them. Gitcoin is crypto-denominated and conflicts with the no-crypto rule.
- Discord and Telegram paid bots: Discord needs a verified app and a $100 first-payout gate; Telegram withdrawals run through crypto (unverified). Neither fits the goal.

## Critic: what the sweep missed

- Microsoft Store app (a PWA or small Windows tool with a paid tier). No lane looked. Checked today in Microsoft's docs repo: individual registration is free (ID plus selfie), Microsoft's checkout takes 15% for apps or 0% with our own, and its command-line tool runs on Linux, packages a PWA from a URL and accepts CI credentials. Built-in search and billing, $0 entry, no two-item cap. Unknown: payout threshold, earnings base rate, and whether the CLI works for a free individual account (it needs a Microsoft Entra tenant).
- Company (not personal) accounts on platforms with official posting APIs as the traffic source: dev.to, Bluesky, Mastodon, Hashnode, Pinterest, YouTube. The distribution lane stopped at 'every human-voice channel needs a personal account'. Checked: dev.to's API publishes articles with an API key, and Pinterest's official API has a create-pin operation. The Apify earners the sweep cites are themselves dev.to authors. Each platform's AI-content and bot-labelling rules were not readable today. Lack of traffic is what caps every option in the sweep, so this deserves a look before any product choice.
- Seasonal timing. The 90-day window (10 Dec to about 10 Mar) contains the January planner peak and most of US tax season, yet no lane plans around it. A tax-season spreadsheet (rental Schedule E, 1099 and mileage trackers) has demand now that decays after April.
- Fewer, larger or recurring sales. The goal says 'then sustain it', but no lane compared options on repeat revenue. One $29 sale or one team paying $25 a month meets the goal; the pricing analysis stopped at $9-19 one-off downloads, which need new strangers every month. Usage-based Apify revenue and B2B subscriptions recur; Etsy downloads do not.
- B2B in-product marketplaces with built-in billing: Atlassian Marketplace (Forge apps are hosted free by Atlassian) and Google Workspace Marketplace (Sheets add-ons, a fit for our spreadsheet skills). Buyers search inside the product with a company card. Not examined; fees, payout thresholds and review burden are unverified.
- Firefox-first browser extension. The distribution lane verified that Firefox Add-ons is the one extension store where an agent can create a new public listing and every update from the command line with an API key, at $0. No lane proposed leading with it; every extension estimate assumed Chrome's $5 fee, manual first upload and two-item cap.
- Selling our one differentiated asset: the island dashboard and the agent-company kit, as a free core with a paid version through Polar (no Nintendo names or likenesses). Everything else in the sweep is a product with about ten existing clones. The evidence lane only considered donations for the story, not selling the kit. Distribution is still the open problem.
- Apify's in-platform discovery levers. Its docs describe published Actor tasks, which become public landing pages indexed by Google and readable by AI agents, and a quality score that drives Store and MCP search. No lane mentioned tasks. Since the Store terms forbid linking out, this is the free distribution available there.
- Measure before building. No lane obtained real demand data (per-Actor 30-day user counts from Apify's public Store API, or Etsy search volumes) because the hosts were blocked. One day of measurement after api.apify.com is allowed would replace guessed odds with data.
- Platform payout pools that pay per download without us finding buyers. I checked the most promising, Modrinth (Minecraft mods, ad-revenue share, project API): its rules forbid publishing projects that are primarily AI output, so it is closed to us. CurseForge, MakerWorld, Printables and Freepik were not checked.
- Niche marketplaces with their own buyers that nobody checked: Elgato Marketplace (Stream Deck icon packs and plugins), Unity Asset Store and Fab (code tools), CodeCanyon, PromptBase, Whop and AppSumo's marketplace. Each needs its AI policy and payout minimum read first.
- Mobile app stores, for completeness. Google Play's $25 one-time fee fits the cap, but from memory new personal accounts must first run a closed test with 12 testers for 14 days, which a company with no audience cannot do honestly; Apple costs $99 a year. Likely closed, but no lane said so.
- Apify's affiliate programme, checked and closed: 20-30% recurring commission, but nothing is paid until three customers are referred and $100 has accrued.
- Questions for the owner that no lane asked and that reorder the ranking: is there truly no audience (a Discord, a workplace, a club), which country, is there a PayPal account, and will they spend $15-29 and review listings by hand. Every documented agent venture that earned money had an audience.

## Critic: shaky claims, checked

- **Claim:** Gumroad's payout minimum is unresolved ($100 reported, $10 for verified accounts), and Discover lists a product after its first genuine sale (digital-marketplaces lane).
  - Result: The minimum is $100, confirmed in Gumroad's own source (Payouts::MIN_AMOUNT_CENTS = 100_00 in /home/user/antiwork/gumroad/app/business/payments/payouts/payouts.rb, commit dated 10 Dec 2026) and its help article. There is no $10 tier for verified accounts. New nuance: US instant payouts work from $1, but only after one normal payout and 60 days of processing, so the first cash still needs $100, which is four to five months at $25 a month. The Discover claim fails as stated: it needs a $100 post-fee balance from genuine sales, then a risk review averaging about three weeks, then a sale on each product. Fees confirmed: 10% + $0.50 plus 2.9% + $0.30 direct, 30% on Discover. Gumroad fails as the main checkout.
- **Claim:** Whether a token can create and publish Gumroad products is unverified (distribution lane: 'historically it could not'; developer lane: 'not confirmed for any provider').
  - Result: Passes. /home/user/antiwork/gumroad/config/routes.rb has the v2 product and file presign/complete routes, and the official CLI readme (antiwork/gumroad-cli) says it is 'Designed for humans and AI agents alike', reads GUMROAD_ACCESS_TOKEN with no interactive login, and ships an MCP mode and a skill file. The two lanes' doubt is out of date.
- **Claim:** Polar: 5% + $0.50 per sale, $10 minimum payout, manual withdrawal, a review before the first payment, and a product API.
  - Result: Passes, read in Polar's docs repo at /home/user/polarsource/polar (commit 9 Dec 2026). Starter is 5% + 50 cents for organizations created on or after 27 May 2026, +1.5% for non-US cards, charged on the tax-inclusive total. Payouts are manual and dashboard-only: $10 minimum, 7-day hold, 0.25% + $0.25 plus $2 when there was no payout in the previous 30 days. An automated review must pass before any payment. The acceptable-use policy bans donations and 'low-quality' products and lists eBooks and AI content-generation tools as restricted. Polar is the right checkout, but it brings no buyers.
- **Claim:** Apify pays 80% of pay-per-event revenue minus usage cost, counts only paid-plan users, pays from $20 by PayPal or Wise, and lets an agent publish and price Actors with a token.
  - Result: Passes, read in apify/apify-docs (commit 9 Dec 2026). Also confirmed: invoice on the 11th, auto-approved on the 14th, paid on days 21-25; no ACH to the US; the API's UpdateActorRequest accepts isPublic, pricingInfos (pay-per-event only), categories and SEO fields; listing checks take up to 3 business days; Actors from creators without identity verification are excluded from default Store API search. Nobody has tested the API path live. Consequence no lane spelled out: for cash before day 90 (about 10 March) the first $20 of profit must accrue by 31 January, and a cash dollar within 30 days is impossible on Apify.
- **Claim:** Recommended stack: Apify Actors with Gumroad as the checkout for products linked from Actor READMEs, about 28% within 90 days (evidence lane).
  - Result: Fails. Apify's Store Publishing Terms, section 2.2.4.2(i), forbid directly or indirectly offering, linking to or promoting any off-platform product in an Actor, its readme, description, issues or reviews. The 28% also adds estimates that share the same weak evidence, and its Gumroad leg cannot pay out below $100.
- **Claim:** New Apify creators earn within weeks ($281 October invoice from 24 Actors; $20 in week one), supporting a 15% chance; a 19 Nov 2026 search change hides low-usage Actors; a census found about 6% of 107,156 Actors have 10 or more monthly users.
  - Result: Could not re-check: dev.to and blog.apify.com are blocked and the search budget was spent. Apify's docs only say that search ranking tracks a quality score whose inputs include user counts, saves and return usage, which agrees in direction. No lane has a base rate for terms-clean Actors. The 15% is a prior, not a finding; plan on 10% or less until Store usage data is pulled.
- **Claim:** Etsy: one-time set-up fee of $15-29; an October 2026 rule banning mass-automated listings without individual human oversight; new Terms on automated agents effective 16 Dec 2026; a Seller App approved within minutes that can create and activate listings.
  - Result: Fails verification, which is not the same as being false. Every Etsy host is blocked for this session, searches were refused, and the only Etsy material on GitHub is a 2021 readme. No lane read an Etsy page first-hand either: all three estimates rest on the same search snippets and secondary blogs, so they are one data point, not three. From my own memory (to mid-2026) the fee table and a $15 set-up fee are right; the October and December 2026 rule changes are after my knowledge. Read the handbook article and the new Terms before the owner spends anything.
- **Claim:** GitHub Pages cannot host a storefront; Cloudflare Pages Free allows 500 builds a month, so an hourly deploy schedule would exceed it.
  - Result: First half passes: GitHub's doc says Pages is 'not intended for or allowed to be used' to run an online business, e-commerce site or SaaS, so the payment lane's idea of giving Polar a GitHub Pages site should be dropped. Second half is shaky: 500 builds a month and 20,000 files are confirmed, but the build limit is defined for builds triggered by Git pushes, and the Direct Upload page lists only file-count and file-size limits for command-line deploys. Deploy by direct upload, and only when something changed.
- **Claim:** Stripe now has a merchant-of-record switch (managed_payments) on Payment Links; Lemon Squeezy stops processing on 31 March 2027.
  - Result: Partly confirmed. stripe-node's changelog adds managed_payments to Checkout Sessions and Payment Links, but the fee and whether a US individual qualifies are unverified (stripe.com is blocked), so do not assume Stripe covers EU VAT. Lemon Squeezy's closure is confirmed only second-hand, in Polar's migration guide citing Lemon Squeezy's blog; its SDK has had no release since November 2024. Neither changes the choice of Polar.
- **Claim:** tscircuit paid 7 contributors a median of $70 in October 2026 on a published formula of $10-200 a month.
  - Result: Passes. The October file shows five payments of $70, one of $200 and one of $30. The rules pay $70, $135 or $200 for a median of one, two or three weekly stars, with $10-45 fallbacks. Two cautions: paid contributors fell from 13-14 in July and August to 7 in September and October, and nothing in the repository says whether disclosed agent-written pull requests are eligible.
- **Claim:** Chrome Web Store caps new publishers at two extensions (Aug 2026); KDP allows two new titles per format per week; Ezoic needs 250,000 monthly users; AdSense pays at $100; Ahrefs finds 1.74% of new pages reach the top 10 in a year.
  - Result: Not re-checked: the hosts are blocked and the search budget was spent. The AdSense threshold and the Ahrefs figure match my memory; the three 2026 changes are after my knowledge. None of these options is in the top three, so the decision does not depend on them.

## Critic: contradictions between lanes

- Gumroad payout minimum: the digital-marketplaces lane calls it unresolved ($10 or $100); the payment, distribution and agent-native lanes state $100 as verified. Settled today: $100.
- Which checkout: the evidence lane makes Gumroad 'the Bank's checkout' and the digital-marketplaces lane calls it the best checkout to pair with traffic; the payment, distribution and agent-native lanes reject it as the main rail and choose Polar. With the $100 minimum confirmed, Polar wins.
- Gumroad API: the distribution lane lists product creation as an owner dashboard task and the developer lane says API creation is unconfirmed for any provider; four other lanes verified that a token creates and publishes products. Settled: it works.
- Apify link-out: the evidence lane plans to link Gumroad products from Actor READMEs; the agent-native lane records that Store terms prohibit promoting off-platform products. Confirmed prohibited.
- Apify verdict: the developer lane says 10% and 'a low-cost side bet'; the evidence and agent-native lanes say 15% and the best bet, and the evidence lane stacks it to 28%. Only the developer lane inspected actual niches.
- Apify competition test: the developer lane treats about ten existing clones as failing. Apify's own guide, cited by the evidence lane, calls 10-30 a validated market and 1-5 'open or unproven'. The evidence lane says to pick targets with fewer than about ten, which the developer lane found barely exist among compliant niches (17 of 20 had three or more).
- Apify pricing by API: the evidence lane says it is unverified and may need Console clicks per Actor; the agent-native lane verified the API fields.
- Who has built-in buyers: the distribution lane says the only zero-audience buyer-intent channels are Etsy search and extension-store search and never mentions Apify; the digital-marketplaces lane says no marketplace is both automatable and a source of free buyers; three other lanes say Apify Store is exactly that.
- Etsy operating model: the digital-marketplaces lane says the owner must review and publish every listing, the agent should stop at drafts, and 10-20 listings is the size. The evidence lane (30-60 listings) and the distribution lane (20-40) assume the API creates and activates listings and treat the API key as the main gate. Under the first lane's rule, their scale breaks the owner's few-minutes-a-week budget.
- Etsy API approval: 'usually approved within minutes' (digital-marketplaces) against 'an approval wait of unknown length' and 'may never come' (evidence, distribution).
- Etsy cost: set-up fee reported as $15 and as $29. With $0.20 per listing the higher figure passes the $30 cap, and the handbook's house rule is to spend $0 without the owner's yes.
- Hosting: the payment lane says a GitHub Pages site satisfies Polar's website requirement; the web and distribution lanes say GitHub Pages may not host a business. Confirmed: it may not.
- Seller of record: the web-properties lane's best case uses a Stripe restricted key as the main path; the distribution lane says sell only through a merchant of record because EU and UK VAT apply from the first sale; the payment lane ranks Stripe level with Polar while its merchant-of-record switch is unverified.
- Cloudflare: the distribution lane says hourly deploys would exceed the free plan; the web lane treats hosting as unconstrained. The limit applies to Git-triggered builds, not direct uploads.
- Tool-site premise: the distribution lane's site is 'built to be cited by ChatGPT, Perplexity and AI Overviews'; the web lane shows AI Overviews cut clicks by about 58% and that Google now builds simple calculators inline.
- Chrome first upload: the developer lane says the API cannot create a new item; the distribution lane's archived docs say the API uploads but the listing tabs must be filled by hand; the evidence lane says a human click for every release.
- Lemon Squeezy: the web and payment lanes say it is closed to new stores and shutting down; the developer lane still lists it as a checkout option.
- Timing: the brief wants a first dollar within about 30 days. Apify's first cash is 6-10 weeks (developer), 3-7 weeks after it is earned (evidence) or day 60-100 (agent-native); Gumroad is four to six months; KDP about 60 days after month-end. No lane offers a path that meets the 30-day target in cash, and none says so plainly.
- Probabilities are not comparable across lanes: the payment lane gives Polar and Stripe 12% each although a checkout has no demand of its own, and the evidence lane adds overlapping estimates to reach 28%.
- Owner posting: the distribution lane's 'most reliable mix' includes an owner-posted launch (20-30 minutes each plus replies); the evidence lane calls owner sharing outside our constraints, and the owner budget is a few minutes a week.

## Critic: strongest three

- {"name": "Apify Store: a small portfolio of terms-clean pay-per-event Actors", "why": "It is the only candidate whose mechanics I could confirm first-hand today: $0 to start, token-driven deploy, publish and pricing, built-in billing, 80% share, a $20 PayPal minimum, and no per-item work for the owner. Revenue is usage-based, so a customer who schedules runs pays every month. It is still weak: free-plan users pay nothing, compliant niches are crowded, linking out to our own products is banned, and the honest odds are nearer 10% than the 15% two lanes give. First cash cannot arrive before 21-25 January, and cash lands inside 90 days only if $20 of profit accrues by 31 January.", "biggest_unknown": "Whether any terms-clean niche has paid-plan users who would pick a new Actor. Nobody has demand data. It can be measured in about a day from Apify's public Store API (30-day users per Actor) once api.apify.com is allowed, before anything is built."}
- {"name": "Etsy shop of spreadsheet calculators and dated printables, with the owner reviewing each listing", "why": "It has the strongest demand logic: strangers search Etsy intending to pay for what code can build, and the window covers the January planner peak and tax season. It is also the worst fit for an AI-run company: $15-29 plus $0.20 a listing against a $0 house rule, ID checks, per-listing owner work, and rules that were just rewritten against automated listing. All three lanes' 15-18% come from the same unread sources, so I would not rank it above Apify.", "biggest_unknown": "Whether Etsy's AI rules and the Terms taking effect on 16 December 2026 permit a shop whose products and listings are made by agents, even with owner review. No one has read those pages first-hand."}
- {"name": "Paid open-source contributions (tscircuit's published sponsorship formula first, Algora-style bounties second)", "why": "It is the only option where the payer and the price list already exist and where I confirmed real payouts at our target size: seven people were paid $30-200 for October 2026, five of them $70. The result depends on the Engineer's own work, not on strangers finding us, and it costs nothing. Against it: this is a job and not a business, it rests on one maintainer's shrinking discretionary budget (13-14 people paid in July and August, 7 since September), and it spends the owner's GitHub reputation. Treat it as a possible bridge to a first dollar, not as the company.", "biggest_unknown": "Whether the maintainers accept and pay for disclosed agent-written pull requests. One honest question from the owner in the project's Discord, which eligibility requires joining anyway, settles it."}

## Critic: notes for the CEO

**How far this check goes.** The web-search budget for this turn was already spent: my first three searches were refused, so none ran. Page fetches to help.etsy.com, blog.apify.com and learn.microsoft.com failed because those hosts are outside the session's allowed network domains, and I stopped trying sites. I re-checked claims from vendor documentation repositories on GitHub and the local copies instead.
- **Confirmed first-hand:** Gumroad, Polar, Apify, GitHub Pages, Cloudflare Pages, n8n, tscircuit, the dev.to API, Microsoft Store registration and Modrinth's AI rule.
- **Read first-hand by no one:** everything about Etsy, Chrome Web Store, KDP, AdSense and Ezoic, and all creator earnings reports.

**Where I disagree with the sweep.**
1. The headline numbers are too kind. The 28% combination is invalid: its link-out breaks Apify's terms, its Gumroad leg cannot pay out, and it adds overlapping guesses. Apify's 15% has no earnings data behind it for terms-clean Actors. Etsy's 15-18% is one unverified data point repeated in three lanes.
2. My reading is that no single option is above roughly 10%, and all of them together are perhaps 20-25%. $25 a month by day 90 is more likely missed than hit under any plan, and a cash dollar within 30 days is not available on any path in the sweep. The owner should hear that now.
3. The sweep treats "no audience" as fixed and then finds that every option dies for lack of traffic. It never examined company accounts on platforms with official posting APIs, and it never asked the owner whether any audience exists.

**Settled by evidence, no further research needed.**
- **Checkout:** Polar. Gumroad pays only above $100, Lemon Squeezy is closing, and bare Stripe leaves EU VAT with the owner.
- **Hosting:** Cloudflare Pages by direct upload. GitHub Pages may not host a shop.
- **Apify rules:** no links to our own products from anything on Apify. The owner should complete Apify identity verification at setup, because unverified creators are hidden from default API and agent search, and needs PayPal or Wise for the $20 threshold.

**Suggested order, in line with the handbook's "ship or measure" and "one sweep per decision" rules.**
1. Measure Apify demand from its public Store API before building anything. This needs api.apify.com allowed in the session's network settings.
2. Put four questions in the Mailbox: any existing audience at all, country, PayPal, and willingness to spend $15-29 and review listings by hand.
3. Have the owner ask tscircuit whether disclosed agent-written pull requests are eligible.
4. Consider Etsy only if the owner says yes to money and time, and read its AI rules and 16 December Terms first-hand before paying.

A product site with Polar checkout is infrastructure every path needs. It is not a candidate on its own, at about 5%.

**Hosts to allow for first-hand checks:** www.etsy.com, help.etsy.com, developers.etsy.com, api.apify.com, apify.com, blog.apify.com, dev.to, polar.sh, api.polar.sh, learn.microsoft.com, developer.chrome.com.

**Sources I read.**
- /home/user/antiwork/gumroad
- /home/user/polarsource/polar
- /home/user/github/docs
- /tmp/claude-0/s/702444162555/scratchpad/critic/apify-docs
- /tmp/claude-0/s/702444162555/scratchpad/critic/msdocs
- /tmp/claude-0/s/702444162555/scratchpad/critic/modrinth
- /tmp/claude-0/s/702444162555/scratchpad/critic/n8ndocs
- /tmp/claude-0/s/702444162555/scratchpad/critic/tsc
- /tmp/claude-0/s/702444162555/scratchpad/critic/forem_api.json
- /tmp/claude-0/s/702444162555/scratchpad/critic/cf_pages_limits.mdx

The scratchpad copies can be cleared by a restart.
