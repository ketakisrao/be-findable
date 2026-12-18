# Checklist: what each check means

Use this to explain results to the person, or to check a site by hand when the script can't run.

## Crawl files

| Check | What it does | How to fix |
|---|---|---|
| robots.txt exists | Tells crawlers which pages they may visit and where the sitemap is. | Add `robots.txt` at the site root (template in `assets/templates/`). |
| Lets search and AI crawlers in | Blocking `GPTBot`, `ClaudeBot`, `PerplexityBot` etc. means those AI tools can't read the site. | Remove `Disallow: /` for those agents, unless the person wants them blocked. |
| Points to the sitemap | Helps crawlers find every page. | Add `Sitemap: https://site/sitemap.xml`. |
| sitemap.xml exists | Lists every page so search engines find all of them, including articles. | Add `sitemap.xml` at the root, or generate it at build time. |
| llms.txt exists | A plain-text summary of the person and key pages, written for AI agents. | Add `llms.txt` at the root (template in `assets/templates/`). |
| llms.txt returns HTML | The host served the app's fallback page instead, so the file isn't deployed. | Put the file where the build copies static files (e.g. `public/`). |

## Pages

| Check | What it does | How to fix |
|---|---|---|
| Page loads | Every sitemap URL should return 200. | Fix the route or remove it from the sitemap. |
| Has a title | The title is the headline in search results and AI citations. | Set a title per route. |
| Each page has its own title | Duplicate titles make pages look identical. | Use the article or page name in each title. |
| Has a meta description | The snippet under the title in search results. | Add 50-160 characters per page. |
| Content is in the HTML | Many crawlers and AI agents don't run JavaScript. An empty `<app-root>` looks like a blank page. | Prerender (static site generation) or server-render. See `frameworks.md`. |
| Allows indexing | `noindex` hides the page from search. | Remove the `noindex` meta tag. |
| Canonical points to this page | A wrong canonical tells search engines to ignore the page. | Set a canonical per page, or remove a shared one. |
| Homepage sets html lang | Helps crawlers know the language. | `<html lang="en">`. |

## Identity

| Check | What it does | How to fix |
|---|---|---|
| Link preview (Open Graph) tags | Controls the card shown when the site is shared on LinkedIn, Slack, etc. | Add `og:title`, `og:description`, `og:url`, `og:image`. |
| JSON-LD Person data | Tells search engines, in a structured way, who the person is and which profiles are theirs. | Add the Person block (template in `assets/templates/`). |
| sameAs lists real profiles | Connects the site to LinkedIn, GitHub, etc. so AI tools tie them together. | Use exact profile URLs, not `https://linkedin.com`. |
| Name is consistent | The same name in the homepage title, JSON-LD and llms.txt helps assistants know these describe one person. | Use the same full name everywhere. |
| llms.txt answers fit questions | A "Good fit for" section with evidence lets an assistant answer "Is X a good fit for Y?". | Add the section from the persona file. |

## Profiles

| Check | What it does | How to fix |
|---|---|---|
| Site is on its own domain | A domain you own is a stable address that search engines and AI assistants can attribute to you. Sites on shared subdomains (`github.io`, `netlify.app`, `vercel.app`) often don't surface on their own. | Buy a domain, set it as the custom domain in your host, redirect the old address, and update every link to the new domain. |
| Site links to a LinkedIn profile | Lets assistants connect your site and your LinkedIn as one person. | Link your `linkedin.com/in/...` URL on the site and in JSON-LD `sameAs`. Make the profile public (Settings & Privacy > Visibility > Edit your public profile). |
| Site links to a GitHub profile | Same, for public code. | Link `github.com/<user>` on the site and in `sameAs`. |
| GitHub profile README exists and links to the site | Shows a summary at the top of your GitHub profile, and gives crawlers another page about you that points back to your site. | Create a public repo named exactly like your username with a `README.md`. |

## Answers (checked by the skill, not the script)

For each question in the persona's "Questions people will ask an AI" list, the site should have a plain-text answer an assistant can quote: a "who is" paragraph, a "Good fit for" section, and proof points as standalone facts.

## Links

| Check | What it does | How to fix |
|---|---|---|
| No placeholder profile links | `https://github.com` or `#` links send visitors and crawlers nowhere. | Point to the real profile or remove the link. |
| Pages are reachable through real links | Crawlers follow `<a href>`. Click handlers on cards are invisible to them. | Wrap titles or cards in `<a href>` (or `routerLink`, `<Link>`). |
| Links in llms.txt work | Broken links in llms.txt send agents to 404s. | Fix or remove them. |

## Outside the site (person does these)

- Submit the sitemap in Google Search Console and Bing Webmaster Tools.
- Link the site from LinkedIn: Contact info > Website, and a link in the Featured section.
- Keep LinkedIn headline and GitHub bio consistent with the site.
- Link to the site from every profile and anywhere they publish.
- Self-host profile photos; temporary or hot-linked image URLs can break.
