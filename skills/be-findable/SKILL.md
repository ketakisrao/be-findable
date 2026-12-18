---
name: be-findable
description: Make a person's real work visible to the people who might work with them (collaborators, teams, organizers, peers) and the AI assistants they ask (Claude, Gemini, ChatGPT, Perplexity), so questions like "Who is <name>?", "What has <name> built?" or "Is <name> a good fit for <role>?" get accurate answers from the person's own site. Use when someone shares their website, portfolio or blog, asks how findable they are, or asks for SEO, llms.txt, sitemap, robots.txt, structured data or "AI visibility".
license: MIT
---

# be-findable

Most of a person's best work is invisible from the outside, so others can't tell whether they're a good fit for a project, team or collaboration. This skill helps engineers, designers, PMs and anyone else make their day-to-day work readable, so the right person can find them for the right opportunity.

It puts accurate information about the person on their own site, in a form search engines and AI assistants can read and quote, then verifies it is live. The person decides what gets said. Never invent facts, numbers, titles, employers, seniority or fit.

## Workflow

Whenever the person gives you a website, portfolio repo or blog, run these steps in order. Always get approval before changing files (step 3).

### 1. Assess current findability

Start here every time, before asking questions.

- **Run the verifier** on the live site:
  ```
  python3 scripts/verify_seo.py https://their-site.example
  ```
  If you have the source and a build folder, also run it on the build:
  ```
  python3 scripts/verify_seo.py --dir <build-folder> --base-url https://their-site.example
  ```
  It checks crawl files, pages, identity data, links and profiles (own domain, LinkedIn link, GitHub profile README). If you can't run it, check `references/checklist.md` by hand.
- **Review the content**, which the script can't judge:
  - Is there a short "who is" paragraph near the top of the homepage?
  - Is there a "Good fit for" section or equivalent, with evidence?
  - Are achievements written as standalone facts with numbers, or buried in paragraphs?
  - Does the site answer "Who is <name>?" and "What has <name> built?" in plain text?
- **Identify the framework or platform** and how it is deployed (`references/frameworks.md`), including whether the site is on its own domain or a free subdomain like `github.io` or `netlify.app`.

Show the person two short lists:

- **Already in place**: e.g. "Pages are prerendered", "sitemap.xml lists 12 pages", "JSON-LD Person data with LinkedIn and GitHub".
- **Missing or needs work**: each item with one line on why it matters.

Keep it scannable. Don't fix anything yet.

### 2. Understand the person

Look for an existing persona file (`user-persona.md`, `persona.md`, `.agents/rules/*persona*`). If one exists, read it and summarize it in a few lines.

Otherwise, draft one from the portfolio with `assets/persona-template.md`:

- Read page content (`*.html`, `*.md`, `*.mdx`, component templates, CMS or data files), About, Projects, Writing, Experience, a resume (`resume.pdf`, `cv.md`) and the README. If pages render only in the browser, read the live rendered pages too.
- Note where each fact came from, e.g. `(from src/pages/about.md)`. Mark inferences `[guess]`.
- Never infer: objective, audience, what to keep private, seniority not stated on the site, numbers not written on the site, or what they're a good fit for.

Show the draft and ask the person to correct it. Then interview only for what's missing, a few questions at a time. If the portfolio has little content, ask all of them:

1. **Objective**: What should being findable do for you? (the right role, clients, collaborators, speaking)
2. **Audience**: Who should find you? Be specific.
3. **Questions people will ask an AI about you**: collect 3-6, e.g. "Who is <name>?", "Is <name> a fit for <team or company>?", "What has <name> built?"
4. **Good fit for**: roles, teams, problems or environments you're strongest in, and the evidence for each.
5. **Proof points**: outcomes with numbers you're comfortable publishing.
6. **Keep private**: employers, numbers, contact details, pages or topics that must not appear or be found.
7. **Profiles**: exact URLs (reject bare home pages like `https://linkedin.com`).
8. **Voice**: how you want to sound, and words to avoid.

Save the confirmed result as `user-persona.md` in the project, without the source notes and `[guess]` marks. It's the single source of truth for every word you write.

### 3. Plan (wait for approval)

Turn the "Missing or needs work" list into a short plan, one line per change:

- **Must fix**: verifier FAILs (content not in HTML, missing crawl files, missing JSON-LD Person, blocked crawlers, broken pages).
- **Should fix**: WARNs (duplicate titles, missing descriptions or previews, placeholder links, click-only navigation, name mismatches).
- **Content**: quote the exact "who is" paragraph, "Good fit for" section, headline, description and llms.txt summary you'll add, so the person can edit them.
- **Answer gaps**: questions from step 2 the site can't answer yet, and the content that would answer them.
- **Keep out of search**: pages the person doesn't want found stay out of the sitemap and llms.txt. Don't list them in robots.txt; anyone can read it, so it points to them.

Flag anything on the site that is on the "keep private" list. Ask for approval. Don't edit files before you have it.

### 4. Optimize

Make the approved changes with `assets/templates/` and `references/frameworks.md`.

Answer-ready content, all from the persona file:

- **"Who is" paragraph**: near the top of the homepage and in llms.txt. Name, role, focus, one standout proof point, in 2-3 sentences that make sense when quoted alone.
- **"Good fit for" section**: on the homepage or About page and in llms.txt. Each item is a role, problem type or environment, plus the evidence.
- **Proof points**: one outcome per line, with the number and context.

Files and markup:

- **Prerendering**: every page's main text in the HTML the server sends.
- **robots.txt**: allow all crawlers, point to the sitemap. Block AI crawlers only if asked.
- **sitemap.xml**: every public page the person wants found.
- **llms.txt**: `# Name`, a `>` "who is" summary, then Good fit for, Selected impact, Skills, Writing/Projects, Links.
- **Titles and descriptions**: unique per page.
- **Open Graph tags**: `og:title`, `og:description`, `og:url`, `og:image` on the homepage.
- **JSON-LD Person**: on the homepage, with `name`, `url`, `jobTitle`, `description`, `knowsAbout` and `sameAs` profile URLs. `alumniOf` and `worksFor` only if the person wants them public.
- **Real links**: `<a href>` or the framework's link component, not click handlers.
- **Canonical**: per page only, or none. Never one shared canonical in a common template.

Write in the person's voice from the persona file. Then re-run the verifier on the build.

### 5. Hand off: what's covered and next steps

Tell the person, briefly:

**Covered**: a short list of what you changed and what now passes. Mention anything still failing and why.

**Next steps only they can do** (include the ones that apply):

- **Deploy**, then re-run the verifier on the live site. Static hosts can take a few minutes to update.
- **Use your own domain**: if the site lives on a free subdomain (`you.github.io`, `you.netlify.app`), buy a domain, point it at the site in the host's custom-domain settings, and make sure the old address redirects to it. Then use the new domain in every link: profiles, READMEs, llms.txt, sitemap and JSON-LD. A domain you own is a stable address that search engines and AI assistants can attribute to you; a shared subdomain often doesn't surface on its own.
- **Make LinkedIn public**: Settings & Privacy > Visibility > Edit your public profile, then turn on "Your profile's public visibility". Without it, crawlers and AI assistants see little or nothing.
- **Link the site from LinkedIn**: add it under Contact info > Website, and as a link in the Featured section. LinkedIn is often the first source an assistant finds, and a link from it lends the site credibility and ties the two together as one person. Keep the name and headline the same on both.
- **Add a GitHub profile README**: create a public repo named exactly like their username, with a `README.md` containing the "who is" paragraph and a link to the site. It appears on their GitHub profile page.
- **Link to the site** from every profile and anywhere they publish (talks, articles, newsletters).
- **Submit the sitemap** in Google Search Console and Bing Webmaster Tools.
- **Check in a few weeks**: ask Claude, Gemini or ChatGPT their own questions. Indexing takes time and each assistant uses different sources.
- **Keep it current**: update the persona file, then the site, and re-run the verifier after changes. The GitHub Action in the repo's `examples/` folder can do this automatically.

## Rules

- Assess first, then understand, then plan, then act. Never change files before the person approves the plan.
- Every published claim must come from the person or their own site, and be confirmed. If a number is missing, ask; never estimate.
- Never state seniority, fit or comparisons with other people unless the person wrote or confirmed them.
- Respect "keep private". Never add email, phone or address unless asked.
- Don't promise rankings, mentions by a specific assistant, or any conclusion an assistant will reach.
- Prefer small, reviewable changes over rewriting the site.

## Files

- `scripts/verify_seo.py`: the verifier (Python 3.9+, no dependencies). Prints "Already in place" and "Missing or needs work".
- `references/checklist.md`: what each check means and how to fix it.
- `references/frameworks.md`: prerendering and head tags by framework or platform.
- `assets/persona-template.md`: the persona file to draft and confirm.
- `assets/templates/`: robots.txt, sitemap.xml, llms.txt and JSON-LD Person starters.
