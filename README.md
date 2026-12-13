# be-findable

**Make your personal site findable and correctly understood by search engines and AI agents, in your own words.**

Recruiters and hiring managers now ask ChatGPT, Claude, Perplexity and Google about people. Most personal sites give those tools very little to work with: pages rendered only in JavaScript, no sitemap, no structured data, placeholder profile links. be-findable fixes that and checks the result.

It has two parts:

- **A skill** that any AI coding tool can follow. It interviews you about your goals and what you want broadcast, writes it down in a persona file, audits your site, shows you a plan, and only then makes changes.
- **A verifier**: one Python file, no dependencies, that checks a live site or a local build and reports pass, warn or fail.

## Quick start: verify your site

```bash
curl -sSLO https://raw.githubusercontent.com/ketakisrao/be-findable/main/skills/be-findable/scripts/verify_seo.py
python3 verify_seo.py https://you.github.io
```

Check a build before you deploy:

```bash
python3 verify_seo.py --dir dist --base-url https://you.github.io
```

Example output:

```
Crawl files
  PASS  robots.txt exists
  PASS  robots.txt lets search and AI crawlers in - checked 11 crawlers
  PASS  sitemap.xml exists - 9 URLs
  FAIL  llms.txt exists - status 404

Pages
  PASS  Each page has its own title - 9 unique titles
  PASS  Content is in the HTML (not only rendered by JavaScript) - 9 pages checked

Identity
  WARN  Link preview (Open Graph) tags - missing: og:image
  PASS  JSON-LD Person data on homepage - name: Ada Lovelace

Links
  WARN  No placeholder profile links - 'GitHub' -> https://github.com

Summary: 14 passed, 2 warnings, 1 failed
```

Options: `--json report.json` for CI, `--strict` to fail on warnings, `--max-pages N`.

## What it checks

| Area | Checks |
|---|---|
| Crawl files | robots.txt exists and allows Google, Bing, GPTBot, ClaudeBot, PerplexityBot and others; sitemap.xml exists and every URL loads; llms.txt exists and isn't your app's fallback page |
| Pages | Unique title and description per page; main text is in the raw HTML, not only rendered by JavaScript; no `noindex`; canonical points to the right page |
| Identity | JSON-LD Person data with name, title and real `sameAs` profile links; Open Graph link-preview tags |
| Links | Pages reachable through real `<a href>` links; no placeholder profile links like `https://linkedin.com`; links in llms.txt work |

[`references/checklist.md`](skills/be-findable/references/checklist.md) explains each check in one line and how to fix it.

## Use the skill

The skill follows the open [Agent Skills](https://agentskills.io) format (`SKILL.md` plus scripts and references), and the repo has an `AGENTS.md` for tools that read that instead.

- **Claude Code**: copy `skills/be-findable` into `~/.claude/skills/` (all projects) or `.claude/skills/` (one project).
- **Other tools that support Agent Skills**: copy `skills/be-findable` into that tool's skills folder.
- **Tools that read AGENTS.md**: clone this repo next to your site, or copy `AGENTS.md` and `skills/` into it.

Then ask: *"Help me make my portfolio findable by recruiters and AI tools."*

The skill will:

1. **Interview you**: your objective, audience, what to broadcast, what to keep private, your profile links and voice. It saves this as `user-persona.md`.
2. **Audit** your site with the verifier and by reading your source.
3. **Show you a plan** with the exact headline, description and summary it will use. Nothing changes until you approve.
4. **Apply** the changes: prerendering, robots.txt, sitemap.xml, llms.txt, per-page titles, link previews, JSON-LD Person and real links.
5. **Verify** the build and the live site, and list the steps only you can do (like submitting your sitemap to Google Search Console).

It never invents facts or numbers about you.

## Run it in CI

[`examples/github-action.yml`](examples/github-action.yml) checks your build on pull requests and your live site after each GitHub Pages deploy and weekly.

## Worked example

This came out of making [ketakisrao.github.io](https://ketakisrao.github.io), an Angular site on GitHub Pages, findable. The persona file set the audience (engineering directors and VPs) and the goal (show Staff+ thinking without saying "I'm job hunting"). Every word on the site and in `llms.txt` came from that file. The fixes were:

- Article cards opened on click only. Crawlers couldn't follow them, so the titles became real links.
- Every article had the same title. Each now gets its own title and description.
- Added robots.txt, sitemap.xml, llms.txt and JSON-LD Person data.
- Footer profile links pointed to `https://linkedin.com` and `https://github.com`. Fixed to the real profiles.
- Changed the homepage title from a tagline to a clear role.

## Limits

This makes you findable and readable. It can't guarantee rankings or that a particular AI will mention you. Those depend on links, time and each tool's own index.

## Development

```bash
python3 -m unittest discover tests
```

The verifier must stay standard-library only.

## License

MIT
