# be-findable

**Let your work speak for you. Make your day-to-day work findable by the people, and the AI assistants, who are looking for someone like you.**

Hiring often judges engineers, designers and PMs on how they do in one interview, not on years of real work. Meanwhile, hiring managers increasingly ask Claude, Gemini or ChatGPT things like *"Who is Priya Shah?"* or *"Is Sam Okafor a good fit for our data platform team?"* Those assistants can only answer from what they can find and read. Most portfolios make that hard: content rendered only by JavaScript, no sitemap, no structured data, achievements buried in paragraphs, placeholder profile links.

be-findable helps anyone make their work readable, in their own words, so the right person can reach out with the right opportunity.

- **An agent skill** that any AI coding tool can follow.
- **A verifier**: one Python file with no dependencies that assesses any site.

## How the skill works

Give it your website, portfolio repo or blog:

1. **Assess.** It checks your current findability and gives you two lists: what's already in place, and what's missing and why it matters.
2. **Understand you.** It drafts your persona from your existing portfolio, noting where each fact came from. It only asks what it can't find: your goals, who you want to reach, what to keep private, the questions people will ask an AI about you, and what you're a good fit for. It saves the result as `user-persona.md`.
3. **Plan.** It shows the exact changes and wording. Nothing changes until you approve.
4. **Optimize.** It adds:
   - A short, quotable "who is" paragraph.
   - A "Good fit for" section, with evidence for each item.
   - Proof points written as standalone facts.
   - robots.txt, sitemap.xml and llms.txt.
   - Per-page titles, link previews, JSON-LD Person data and real links.
   - Prerendering, if your site needs it.
5. **Hand off.** It lists what it covered and the steps only you can take: making your LinkedIn profile public, adding a GitHub profile README, matching your headlines, submitting your sitemap.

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
be-findable assessment for https://your-site.example (live)

Already in place (12)
  PASS  [Crawl files] robots.txt lets search and AI crawlers in - checked 11 crawlers
  PASS  [Crawl files] sitemap.xml exists - 12 URLs
  PASS  [Pages] Content is in the HTML (not only rendered by JavaScript) - 12 pages checked
  PASS  [Identity] JSON-LD Person data on homepage - name: Priya Shah
  ...

Missing or needs work (4)
  FAIL  [Crawl files] llms.txt exists - status 404
  WARN  [Identity] Same name on homepage title, JSON-LD and llms.txt - 'Priya Shah' not found in: homepage title
  WARN  [Links] No placeholder profile links - 'GitHub' -> https://github.com
  WARN  [Profiles] GitHub profile README exists - create a public repo named priyashah with a README.md

Summary: 12 in place, 1 missing, 3 to improve
```

Options: `--json report.json` for CI, `--quiet` to show only what's missing, `--strict` to fail on warnings, `--skip-profiles` to skip the online GitHub check, `--max-pages N`.

## What the verifier checks

| Area | Checks |
|---|---|
| Crawl files | robots.txt exists and allows Google, Bing, GPTBot, ClaudeBot, PerplexityBot and others; sitemap.xml exists and every URL loads; llms.txt exists, isn't your app's fallback page, and has a "who is" summary and a "Good fit for" section |
| Pages | Unique title and description per page; main text is in the raw HTML; no `noindex`; canonical points to the right page |
| Identity | JSON-LD Person data with name, title and real profile links; Open Graph link-preview tags; the same name in your homepage title, JSON-LD and llms.txt |
| Links | Pages reachable through real `<a href>` links; no placeholder profile links; links in llms.txt work |
| Profiles | Site links to a LinkedIn profile and a GitHub profile; GitHub profile README exists and links back to the site |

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
