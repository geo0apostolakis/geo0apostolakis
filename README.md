<a href="https://georgeapostolakis.com"><img src="banner.svg" width="100%" alt="George Apostolakis, Athens, Greece. A paper plane loops over the Acropolis."></a>

### <a href="https://bargain-io.rork.app"><img src="assets/silver.svg" width="25" alt="" align="absmiddle"></a> We took 2nd place out of 18 teams at Commit Athens 2

A friend and I built [Liar Liar Price on Fire](https://bargain-io.rork.app) in three hours at the hackathon. You haggle out loud with Kostas over a €30 umbrella. Laugh at your own "final offer" and he knows you're bluffing.

### <a href="https://poomly.app"><img src="assets/poomly.png" width="25" alt="" align="absmiddle"></a> I'm building [Poomly](https://poomly.app), my own taekwondo app

I want to film my form on my phone and see which moves would cost me points before I take my next belt test.

<a href="api/city.py">
  <picture>
    <source media="(max-width: 640px)" srcset="assets/compact.svg">
    <img width="100%" src="assets/city.svg" alt="My GitHub activity over the past year. Each house is a day I contributed. Taller buildings mark busier days.">
  </picture>
</a>

## Open source

### [Net Worth Tracker](https://github.com/geo0apostolakis/networth-tracker)

I use this to track my own money. My bank, broker, cash and crypto balances stay in their original currencies. Live exchange rates bring them together in one chart.

<details>
<summary>How it syncs accounts and handles conflicting edits</summary>

- Revolut syncs through Enable Banking with 90 days of consent and at least four hours between bank requests. The Freedom24 API supplies broker positions. Read-only wallets use public endpoints for Bitcoin, Solana and eight EVM chains.
- The app stores one versioned JSON row in Postgres. If I leave a tab open, save a change elsewhere and come back, the old tab gets a `409` instead of overwriting the newer save.
- It turns card statements into a ledger. I can correct a category by hand and that choice takes priority over the merchant rules.
- The wallet map filters out zero-value transfers and fake tickers. It also flags addresses that share their first four and last four characters with one of mine.
- Each API route checks the session. I use a passkey or password. Ten failed attempts in 15 minutes lock password sign-in. Both tables have row-level security enabled with no policies.
- Each person runs their own deployment. There's no test suite yet.

[TypeScript source](https://github.com/geo0apostolakis/networth-tracker) · [MIT license](https://github.com/geo0apostolakis/networth-tracker/blob/main/LICENSE)

</details>

### [AI Command Center](https://github.com/geo0apostolakis/ai-command-center)

I built this for a sales demo in June 2026. Three agents answer tax questions with citations, file PDFs and draft emails in Outlook. The firm and all the client records in the demo are fictional.

<details>
<summary>Where the model makes decisions and where the code takes over</summary>

- The Librarian splits documents into chunks of up to 150 words and indexes them in Pinecone. It searches tax law, IRS guidance and client records, then cites the best four matches in its answer.
- The Sorter reads the first 3,000 characters of each PDF. It returns the client, the tax year and one of 14 document types as JSON. If the result fails validation, the document goes to review.
- The Newsletter agent turns an instruction into targeting rules. Code chooses the recipients. Microsoft Graph creates an Outlook draft for each person. A human checks the drafts and sends them.
- I ran the demo with sample answers so it would work without a network connection or API keys. The app only listens on localhost because it has no login. Citation page numbers are estimates. If a newsletter rule matches nobody, it falls back to everyone, so check the draft list.

[Express source](https://github.com/geo0apostolakis/ai-command-center) · [MIT license](https://github.com/geo0apostolakis/ai-command-center/blob/main/LICENSE)

</details>

### [Handoff](https://github.com/geo0apostolakis/handoff)

A prototype for sending a tokenized stock to a GitHub or X handle. The recipient can sign in later, even if they didn't have a wallet when you sent it.

<details>
<summary>What happens if the recipient changes their username</summary>

- The server looks up the permanent account ID and asks Privy to create a wallet for it. A unique constraint on the platform and ID keeps the wallet tied to the same person through a rename.
- The recipient signs in with the original account to access the wallet. There's no separate claim transaction.
- The sender gets a QR code and an address. The server checks the balance before and after the transfer. Without a sender login it can't tell who paid, so two identical requests can race for the same deposit.
- For X, the resolver uses the official API when configured and a public mirror otherwise. It checks that the returned handle matches and the account ID is numeric.

[Next.js source](https://github.com/geo0apostolakis/handoff) · [MIT license](https://github.com/geo0apostolakis/handoff/blob/main/LICENSE)

</details>

### [SAC Capital](https://github.com/nikolas-sapa/sac-capital)

Our team built a paper trading system for the 2026 Turing Test Hackathon. I worked on the investment strategy and funded the Mantle deployment. [Nikolas Sapalidis](https://github.com/nikolas-sapa) led development and Ilias Konstantakopoulos worked on safety and stock research.

<details>
<summary>How we checked what the agents decided</summary>

- A Haiku model screens events. Two Sonnet agents argue opposite sides of the trade before an auditor reviews it.
- The code sizes positions at quarter Kelly, caps exposure at 25% per stock and 35% per sector, and checks 90 days of returns for correlation. It halts at a 5% daily loss or a 15% drawdown. It blocks entries from 24 hours before to two hours after FOMC, CPI and NFP releases.
- Each decision becomes a SHA-256 hash on Mantle. The dashboard recomputes it in the browser so you can check the original decision against the record.
- We used a $100,000 paper account. In week six, five of six open positions were up, with about $3,980 in combined unrealized gains. Some of the biggest percentage gains came from positions worth about $5.

[Team repository](https://github.com/nikolas-sapa/sac-capital)

</details>

I also built the landing pages and Supabase waitlists for [LinkSense AI](https://github.com/geo0apostolakis/LinkSense-AI) and [FixMyLinkedIn](https://github.com/geo0apostolakis/FixMyLinkedIn).

## How I got here

<p>
  <picture>
    <source media="(max-width: 640px)" srcset="story-mobile.svg">
    <img src="story.svg" width="100%" alt="Origami in 2020, Python and reselling in 2024, an AI agency in 2025, investing in 2026 and Poomly today.">
  </picture>
</p>

I'm 15 and live in Athens. At nine I sold origami to my classmates. I later ran an AI automation agency for a year and closed it in October 2026 to build my own apps. I also invest in the companies behind the AI tools I use.

I write TypeScript and Python. Most of my web apps use Next.js, React, Node.js, Supabase and Postgres. I use Claude Code with my own skills, run n8n workflows and deploy on Vercel.

[georgeapostolakis.com](https://georgeapostolakis.com) · [X @Apostolakis_Geo](https://x.com/Apostolakis_Geo) · [LinkedIn](https://www.linkedin.com/in/apostolakis-george)
