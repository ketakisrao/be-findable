# be-findable

**Make your personal site findable by search engines and AI assistants, in your own words.**

People now ask Claude, Gemini, ChatGPT and Perplexity things like *"Who is Priya Shah?"* or *"Is Sam Okafor a good fit for a senior data engineering role?"* An assistant can only answer well if it can find and read your site. Most portfolios make that hard: content rendered only by JavaScript, no sitemap, no structured data, achievements buried in paragraphs, placeholder profile links.

be-findable fixes that for any portfolio repo or personal site, and checks the result.

- **An agent skill** that any AI coding tool can follow. It drafts your persona from the portfolio you already have, asks only about what it can't find (your goals, your audience, what to keep private, the questions people will ask about you), shows you a plan, and only then makes changes.
- **A verifier**: one Python file with no dependencies. It checks a live site or a local build and reports pass, warn or fail.

## How the skill works

1. **Drafts your persona from your portfolio.** It reads your pages, About section, projects, writing and resume, and notes where each fact came from. Anything it inferred is marked as a guess.
2. **Asks about the gaps.** Your objective and audience, the 3-6 questions people will ask an AI about you, what you're a good fit for and the evidence, what to keep private, and how you want to sound. Everything is saved as `user-persona.md`.
3. **Audits your site** with the verifier, and checks whether the site answers each of your questions in plain text.
4. **Shows you a plan** with the exact wording it will add. Nothing changes until you approve.
5. **Applies the changes:**
   - A short, quotable "who is" paragraph.
   - A "Good fit for" section, with evidence for each item.
   - Proof points written as standalone facts.
   - robots.txt, sitemap.xml and llms.txt.
   - Per-page titles, link previews, JSON-LD Person data and real links.
   - Prerendering, if your site needs it.
6. **Verifies** the build and the live site, and lists what only you can do (like submitting your sitemap to Google Search Console).

It never invents facts, numbers, seniority or fit.

## Install the skill

The skill uses the open [Agent Skills](https://agentskills.io) format (`SKILL.md` plus scripts and references), and the repo has an `AGENTS.md` for tools that read that instead.

- **Claude Code**: copy `skills/be-findable` into `~/.claude/skills/` (all projects) or `.claude/skills/` (one project).
- **Other tools that support Agent Skills**: copy `skills/be-findable` into that tool's skills folder.
- **Tools that read AGENTS.md**: copy `AGENTS.md` and `skills/` into your portfolio repo.

Then, in your portfolio repo, ask: *"Help me make my portfolio findable by recruiters and AI assistants."*

## Use the verifier on its own

```bash
curl -sSLO https://raw.githubusercontent.com/ketakisrao/be-findable/main/skills/be-findable/scripts/verify_seo.py
python3 verify_seo.py https://your-site.example
```

Check a build before you deploy:

```bash
python3 verify_seo.py --dir <build-folder> --base-url https://your-site.example
```

Example output:

```
Crawl files
  PASS  robots.txt lets search and AI crawlers in - checked 11 crawlers
  PASS  sitemap.xml exists - 12 URLs
  PASS  llms.txt exists - 310 words
  WARN  llms.txt has a 'Good fit for' section - add the roles or problems you're strongest in...

Pages
  FAIL  Content is in the HTML (not only rendered by JavaScript) - only 3 words in raw HTML; prerender this page
        https://your-site.example/projects

Identity
  PASS  JSON-LD Person data on homepage - name: Priya Shah
  WARN  Same name on homepage title, JSON-LD and llms.txt - 'Priya Shah' not found in: homepage title

Links
  WARN  No placeholder profile links - 'GitHub' -> https://github.com

Summary: 14 passed, 3 warnings, 1 failed
```

Options: `--json report.json` for CI, `--strict` to fail on warnings, `--quiet` to show only problems, `--max-pages N`.

## What the verifier checks

| Area | Checks |
|---|---|
| Crawl files | robots.txt exists and allows Google, Bing, GPTBot, ClaudeBot, PerplexityBot and others; sitemap.xml exists and every URL loads; llms.txt exists, isn't your app's fallback page, and has a "who is" summary and a "Good fit for" section |
| Pages | Unique title and description per page; main text is in the raw HTML; no `noindex`; canonical points to the right page |
| Identity | JSON-LD Person data with name, title and real profile links; Open Graph link-preview tags; the same name in your homepage title, JSON-LD and llms.txt |
| Links | Pages reachable through real `<a href>` links; no placeholder profile links; links in llms.txt work |

[`checklist.md`](skills/be-findable/references/checklist.md) explains each check and how to fix it. [`frameworks.md`](skills/be-findable/references/frameworks.md) covers static site generators, Next.js, React, Vue, SvelteKit, Angular, WordPress, Squarespace, Wix and Webflow.

## Run it in CI

[`examples/github-action.yml`](examples/github-action.yml) checks your build on pull requests, then checks your live site after each GitHub Pages deploy and weekly.

## Limits

AI assistants answer from their own search indexes and training data, and each one is different. This makes you findable and quotable. It can't guarantee rankings, that a particular assistant mentions you, or what it concludes about fit. New content can take weeks to show up.

## Development

```bash
python3 -m unittest discover tests
```

The verifier must stay standard-library only.

## License

MIT
