# be-findable

**Let your work speak for you.**

Most of your best work is invisible from the outside. Meanwhile, people ask Claude, Gemini and ChatGPT things like *"Who is Priya Shah?"* or *"Would she be a good fit for our platform team?"* Those assistants can only answer from what they can find and read on your site, and most portfolios make that hard.

be-findable makes your real work readable, in your own words, so the right person can reach out with the right opportunity. It works for engineers, designers, PMs and anyone with a portfolio, blog or personal site. [Why I built it](https://www.ketakisrao.com/journal/let-your-work-speak).

## Try it

Copy `skills/be-findable` into your AI coding tool's skills folder (for Claude Code: `~/.claude/skills/`), or copy `AGENTS.md` and `skills/` into your portfolio repo. Then ask:

> Assess my site at https://your-site.example and help make my work findable.

The skill will:

1. **Assess** what's already in place and what's missing.
2. **Understand you** by reading your portfolio, then ask only what it can't find: your goals, audience, what to keep private.
3. **Plan** the exact changes. Nothing changes until you approve.
4. **Optimize** your site.
5. **Hand off** with what it covered and what only you can do, like moving your site to a domain you own, linking it from LinkedIn, making LinkedIn public (Settings & Privacy > Visibility > Edit your public profile) or adding a GitHub profile README.

It never invents facts about you.

## What you get

- `user-persona.md`: your goals and facts, the source of every word it writes
- A short "who is" paragraph and a "Good fit for" section with evidence
- `robots.txt`, `sitemap.xml` and `llms.txt`
- Per-page titles, link previews and JSON-LD Person data
- Real links and prerendering, if your site needs them

## Just the checker

One Python file, no dependencies:

```bash
curl -sSLO https://raw.githubusercontent.com/ketakisrao/be-findable/main/skills/be-findable/scripts/verify_seo.py
python3 verify_seo.py https://your-site.example
```

It prints what's **already in place** and what's **missing or needs work**. Add `--dir <build-folder> --base-url <url>` to check a build before deploying, or `--json report.json` for CI ([example workflow](examples/github-action.yml)). Each check is explained in [checklist.md](skills/be-findable/references/checklist.md).

## Limits

This makes you findable and quotable. It can't control rankings or what an assistant concludes, and new content can take weeks to show up.

## License

MIT. Contributions welcome: run `python3 -m unittest discover tests` before opening a PR.
