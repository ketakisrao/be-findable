---
name: be-findable
description: Make a person's own website or portfolio findable and correctly understood by search engines and AI assistants (ChatGPT, Claude, Gemini, Perplexity), so questions like "Who is <name>?" or "Is <name> a good fit for <role/company>?" get accurate answers. Use when someone wants recruiters, clients or collaborators to find them, wants to control what AI tools say about them, or asks for SEO, llms.txt, sitemap, robots.txt, structured data or "AI visibility" on a personal site.
license: MIT
---

# be-findable

Help a person put accurate information about themselves on their own site, in a form search engines and AI assistants can read and quote, then verify it is live.

The goal: when someone asks an AI assistant "Who is <name>?", "What has <name> built?" or "Is <name> a good fit for <role or company>?", the assistant can find the person's site and answer from facts the person chose to publish.

The person decides what gets said about them. Never invent facts, numbers, titles, employers, seniority or fit.

## Workflow

Follow these steps in order. Always show a plan and get approval before changing files (step 4).

### 1. Extract a draft persona from what already exists

Look for an existing persona file first (`user-persona.md`, `persona.md`, `.agents/rules/*persona*`). If one exists, read it, summarize it in a few lines, and go to step 2 for any gaps.

Otherwise, draft one from the portfolio itself:

- **Source files**: page templates and content (`*.html`, `*.md`, `*.mdx`, component templates, CMS content folders), About, Projects, Writing/Blog, Experience, a resume (`resume.pdf`, `cv.md`), the README, and data files (`*.json`, `*.yaml`) that hold page copy.
- **Live site**: if there's a URL and the site renders in a browser only, read the rendered pages too.
- **Profiles**: profile links found on the site (LinkedIn, GitHub, Scholar, Dribbble, etc.). Note them, but only use what's on the person's own site as facts unless they confirm the rest.

Fill in `assets/persona-template.md`. For every fact, note where it came from, e.g. `(from src/pages/about.md)`. Mark anything you inferred as `[guess]`. Never fill these from inference; leave them for step 2:

- objective, audience, what to keep private
- which roles, teams or problems they are a good fit for
- seniority or level, if the site doesn't state it
- any number that isn't written on the site

If the portfolio has little content, skip to the full interview in step 2.

### 2. Confirm and fill the gaps (interview)

Show the draft persona and ask the person to correct it. Then ask only what's missing, a few questions at a time:

1. **Objective**: What should this site do for you? (new role, freelance clients, speaking, collaborators, credibility for a launch)
2. **Audience**: Who should find you? Be specific (e.g. "hiring managers for senior product design roles", "founders who need a data engineer", "conference organizers").
3. **Questions people will ask an AI about you**: e.g. "Who is <name>?", "Is <name> a fit for <company/role>?", "What has <name> built?", "Does <name> know <skill>?". Collect 3-6.
4. **Good fit for**: The roles, teams, problems or environments you are strongest in, and the evidence for each.
5. **Signal style**: Say openly that you're available, or show it through your work?
6. **Proof points**: Outcomes with numbers you're comfortable publishing.
7. **Keep private**: Employers, numbers, contact details or topics that must NOT appear.
8. **Profiles**: Exact URLs (reject bare home pages like `https://linkedin.com`).
9. **Voice**: How you want to sound, and words to avoid.

Save the confirmed result as `user-persona.md` in the project. Remove the source notes and `[guess]` marks only once the person has confirmed each item. This file is the single source of truth for every word you write later.

### 3. Audit

- Identify the framework or platform and how the site is built and deployed (`references/frameworks.md`).
- If the site is live, run the verifier:
  ```
  python3 scripts/verify_seo.py https://their-site.example --json seo-report.json
  ```
- If there's a local build folder, run it before deploying too:
  ```
  python3 scripts/verify_seo.py --dir <build-folder> --base-url https://their-site.example
  ```
- Read the source for page titles, meta tags, how pages link to each other (real `<a href>` vs click handlers), and whether pages are prerendered or only rendered in the browser.
- **Answer check**: for each question from step 2, find where the site answers it in plain text. Note questions with no answer.
- **Consistency check**: compare name, headline and links across the site, LinkedIn and GitHub (as far as the person tells you or you can see). AI assistants cross-check sources; mismatches weaken answers.

If you can't run the script, use `references/checklist.md` and check each item by hand.

### 4. Plan (wait for approval)

Present a short plan, one line per change:

- **Must fix** (verifier FAILs): content not in HTML, missing robots.txt / sitemap.xml / llms.txt, missing JSON-LD Person, blocked crawlers, broken pages.
- **Should fix** (WARNs): duplicate titles, missing descriptions or link previews, placeholder links, pages reachable only through click handlers, name mismatches.
- **Answer gaps**: questions from step 2 the site can't answer yet, and what content would answer them.
- **Content**: quote the exact "who is" paragraph, "Good fit for" section, headline, description and llms.txt summary you will add, so the person can edit them.
- **Keep out of search**: pages the person doesn't want found. Leave them out of the sitemap and llms.txt. Don't list them in robots.txt (anyone can read it, so it points to them).

Flag anything from the persona's "keep private" list that is already on the site. Then ask for approval. Do not edit files before you have it.

### 5. Apply

Make the approved changes, using `assets/templates/` and `references/frameworks.md`.

Answer-ready content (all from the confirmed persona):

- **"Who is" paragraph**: near the top of the homepage and in llms.txt. Name, role, focus, and one standout proof point, in 2-3 sentences that make sense on their own when quoted.
- **"Good fit for" section**: on the homepage or About page, and in llms.txt. Each item is a role, problem type or environment plus the evidence for it. This is what lets an assistant answer fit questions.
- **Proof points as standalone facts**: one outcome per line, with the number and context ("Cut checkout load time by 40% for a 2M-user app"), not buried in paragraphs.

Technical files and markup:

- **Prerendering**: every page's main text must be in the HTML the server sends. This is the biggest win for single-page apps.
- **robots.txt**: allow all crawlers and point to the sitemap. Only block AI crawlers if the person asks.
- **sitemap.xml**: every public page the person wants found, including each article or project page.
- **llms.txt**: plain Markdown for AI agents: `# Name`, a `>` "who is" summary, then sections such as Good fit for, Selected impact, Skills, Writing/Projects, Links.
- **Titles and descriptions**: unique for every page; articles and projects use their own title and summary.
- **Open Graph tags**: `og:title`, `og:description`, `og:url`, `og:image` on the homepage.
- **JSON-LD Person**: on the homepage, with `name`, `url`, `jobTitle`, `description`, `knowsAbout`, and `sameAs` with exact profile URLs. Add `alumniOf`, `worksFor` only if the person wants them public.
- **Real links**: lists of articles or projects use `<a href>` (or the framework's link component), not only click handlers.
- **Canonical**: per page only. A single canonical in a shared template tells search engines every page is the homepage; remove it if you can't make it per page.

Write in the person's voice, as recorded in the persona file.

### 6. Verify and hand off

- Run the verifier against the local build, then against the live site after the person deploys. Static hosts can take a few minutes to update.
- Re-run the answer check: every question from step 2 should now have a plain-text answer on the site.
- Report results in plain words: what passed, what's left, why it matters.
- Tell the person what only they can do:
  - Submit the sitemap in Google Search Console and Bing Webmaster Tools.
  - Make LinkedIn and GitHub headlines match the site.
  - Link to the site from their profiles and anywhere they publish.
  - After a few weeks, ask Claude, Gemini or ChatGPT their own questions to see what comes back. Indexing takes time and each assistant has its own sources.
  - Re-run the verifier after content changes, or add the GitHub Action from the repo's `examples/` folder.

## Rules

- Plan first, then act. Never change files before the person approves the plan.
- Every published claim must come from the person or their own site, and be confirmed. If a number is missing, ask; never estimate.
- Never state seniority, fit or comparisons with other people unless the person wrote or confirmed them.
- Respect "keep private". Never add email, phone or address unless asked.
- Don't promise rankings or that a specific assistant will mention them or reach a particular conclusion. This makes them findable and quotable, not guaranteed.
- Prefer small, reviewable changes over rewriting the site.

## Files

- `scripts/verify_seo.py`: the verifier (Python 3.9+, no dependencies).
- `references/checklist.md`: what each check means and how to fix it.
- `references/frameworks.md`: prerendering and head tags by framework or platform.
- `assets/persona-template.md`: the persona file to draft and confirm.
- `assets/templates/`: robots.txt, sitemap.xml, llms.txt and JSON-LD Person starters.
