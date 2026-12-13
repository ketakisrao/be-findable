---
name: be-findable
description: Make a person's own website findable and correctly understood by search engines and AI agents (ChatGPT, Claude, Perplexity, Google). Use when someone wants recruiters, clients or hiring managers to find them, wants to control what AI tools say about them, or asks for SEO, llms.txt, sitemap, robots.txt, structured data or "AI visibility" on a personal site or portfolio.
license: MIT
---

# be-findable

Help a person put accurate information about themselves on the internet, in a form that search engines and AI agents can read, and verify that it is live.

The person decides what gets said about them. Your job is to ask, then make their own words easy to find. Never invent facts, metrics, titles or employers.

## Workflow

Follow these steps in order. Always show the person a plan and wait for approval before changing files (step 3).

### 1. Interview: objective and what to broadcast

First look for an existing persona file in the project (`user-persona.md`, `persona.md`, `.agents/rules/*persona*`, `about.md`). If one exists, read it, summarize it in a few lines, and ask only about gaps.

Otherwise, ask these questions. Ask a few at a time, not all at once, and keep each short:

1. **Objective**: What should this site do for you? (new role, freelance clients, speaking, research collaborators, credibility for a launch)
2. **Audience**: Who should find you? Be specific (e.g. "Directors of Engineering at large companies", "early-stage founders needing a designer").
3. **Signal style**: Should the site say you're looking, or show it implicitly through your work?
4. **Identity**: Name as you want it shown, headline/title, location or remote preference.
5. **What to broadcast**: The 3-5 things you most want an AI to say when asked about you. Strengths, focus areas, proof points with numbers you are comfortable publishing.
6. **What to keep private**: Employers, numbers, contact details or topics that must NOT appear.
7. **Profiles**: Exact URLs for LinkedIn, GitHub, Scholar, Medium, etc. (Reject bare home pages like `https://linkedin.com`.)
8. **Voice**: How you want to sound (plain, formal, playful) and words to avoid.

Save the answers to `user-persona.md` in the project using `assets/persona-template.md`. Show it to the person and confirm before moving on. This file is the single source of truth for every word you write later.

### 2. Audit

Find out what is already there:

- Identify the framework and how the site is built and deployed (see `references/frameworks.md`).
- If the site is live, run the verifier:
  ```
  python3 scripts/verify_seo.py https://their-site.example --json seo-report.json
  ```
- If there's a local build folder, also run it before deploying:
  ```
  python3 scripts/verify_seo.py --dir dist --base-url https://their-site.example
  ```
- Read the source for: page titles, meta tags, how pages are linked (real `<a href>` vs click handlers), and whether pages are prerendered or rendered only in the browser.

If you cannot run the script (no shell or no network), read `references/checklist.md` and check each item by hand.

### 3. Plan (wait for approval)

Present a short plan: one line per change, grouped as:

- **Must fix** (verifier FAILs): content not in HTML, missing robots.txt/sitemap.xml/llms.txt, missing JSON-LD Person, blocked crawlers, broken pages.
- **Should fix** (WARNs): duplicate titles, missing descriptions or link previews, placeholder profile links, pages only reachable by click handlers.
- **Content**: the exact headline, description and llms.txt summary you will use, drawn from the persona file. Quote them so the person can edit them.

Flag anything from the persona's "keep private" list that is already on the site. Then ask for approval. Do not edit files before you have it.

### 4. Apply

Make the approved changes. Use the templates in `assets/templates/` and the framework notes in `references/frameworks.md`.

- **Prerendering**: Make sure every page's main text is in the HTML the server sends. This is the single biggest win for client-rendered apps (Angular, React, Vue SPAs).
- **robots.txt**: Allow all crawlers and point to the sitemap. Only block AI crawlers if the person asks to.
- **sitemap.xml**: List every public page, including each article. Generate it at build time if the site has many pages.
- **llms.txt**: A plain-Markdown summary for AI agents: `# Name`, a `>` one-paragraph summary, then sections (what I do, selected impact, writing, links). Written only from the persona file.
- **Per-page titles and descriptions**: Unique for every page. For articles, use the article title and summary.
- **Open Graph tags**: `og:title`, `og:description`, `og:url`, `og:image` on the homepage, so shared links look good.
- **JSON-LD Person**: On the homepage, with `name`, `url`, `jobTitle`, `description`, `knowsAbout`, `alumniOf` (if shared), and `sameAs` with exact profile URLs.
- **Real links**: Lists of articles or projects must use `<a href>`, not only click handlers, so crawlers can follow them.
- **Canonical**: Only set a canonical URL per page. A single site-wide canonical in a shared HTML template tells search engines every page is the homepage. Remove it if you cannot make it per page.

Keep the person's voice. Short, plain sentences. No buzzwords they did not use.

### 5. Verify and next steps

- Run the verifier against the local build, then against the live site after the person deploys. Static hosts can take a few minutes to update.
- Report results in plain words: what passed, what is left, and why it matters.
- Tell the person about steps only they can do:
  - Submit the sitemap in Google Search Console and Bing Webmaster Tools.
  - Keep LinkedIn and GitHub bios consistent with the site (AI tools cross-check them).
  - Re-run the verifier after each content change, or add the GitHub Action from the repo's `examples/` folder.

## Rules

- Plan first, then act. Never change files before the person approves the plan.
- Every published claim must come from the person. If a number is missing, ask; do not estimate.
- Respect "keep private". Never add email, phone or home address unless the person asks.
- Don't promise rankings or that a specific AI will mention them. This makes them findable and readable; it does not guarantee placement.
- Prefer small, reviewable changes over rewriting the site.

## Files

- `scripts/verify_seo.py`: the verifier (Python 3.9+, no dependencies).
- `references/checklist.md`: what each check means and how to fix it, one line each.
- `references/frameworks.md`: how to prerender and add head tags in common frameworks.
- `assets/persona-template.md`: the persona file to fill in during the interview.
- `assets/templates/`: robots.txt, sitemap.xml, llms.txt and JSON-LD Person starters.
