# Framework and platform notes

How to get page text into the HTML (prerendering), set per-page head tags, and where static files like `robots.txt`, `sitemap.xml` and `llms.txt` go. Check the project's actual version first; APIs change.

First question for any site: **is the main text in the HTML the server sends?** View the page source (not the browser inspector). If the body is an empty `<div id="root">` or `<app-root>`, the site is client-rendered and needs prerendering.

## Static site generators (already prerendered)

| Tool | Static files folder | Head tags | Sitemap |
|---|---|---|---|
| Plain HTML | site root | edit each page's `<head>` | write `sitemap.xml` by hand |
| Hugo | `static/` | layout partials, front matter | built in |
| Jekyll | site root | `jekyll-seo-tag` plugin | `jekyll-sitemap` plugin |
| Eleventy | passthrough copy | layout + front matter | template or plugin |
| Astro | `public/` | layout props | `@astrojs/sitemap` |
| Docusaurus / MkDocs | `static/` / `docs/` | config + front matter | built in or plugin |

## JavaScript frameworks

### Next.js
- Static files: `public/`.
- Prerender: App Router pages are static by default; `output: 'export'` for fully static hosting; `generateStaticParams` for dynamic routes.
- Head tags: `export const metadata` or `generateMetadata` per page.
- `app/sitemap.ts` and `app/robots.ts` can generate those files.

### React (Vite or Create React App)
- Static files: `public/`.
- A plain single-page app ships an empty `<div id="root">`. Prerender with a framework that supports static output (Next.js, Astro, React Router framework mode with `prerender`) or a prerender plugin.
- Head tags: React 19 supports `<title>` and `<meta>` in components; otherwise `react-helmet-async`.
- Links: use `<Link>` / `<a href>`, not `onClick` + `navigate()`.

### Vue / Nuxt
- Plain Vue SPA: same issue as React; use Nuxt or a prerender plugin.
- Nuxt: `nuxi generate` for static output; `useSeoMeta` / `useHead` per page; `public/` for static files.

### SvelteKit
- `adapter-static` and `export const prerender = true`; `<svelte:head>` per page; `static/` for files.

### Angular (v17+)
- Static files: `public/` (older: `src/assets/` plus an `assets` entry in `angular.json`).
- Prerender: `ng add @angular/ssr`, then `"outputMode": "static"` (v19+) or `"prerender": true`. Routes with parameters need `getPrerenderParams` in `app.routes.server.ts`. Routes set to `RenderMode.Client` are not prerendered; on static hosts they return the 404 page.
- Head tags: route `title`, plus `Title` and `Meta` services per page.
- Links: `routerLink` on an `<a>`, not `(click)="router.navigate(...)"`.

## Hosted site builders

These server-render pages and usually generate a sitemap, so focus on content, titles, descriptions and profile links.

- **WordPress**: an SEO plugin (Yoast, Rank Math) handles sitemap, titles and schema. Upload `llms.txt` to the web root, or use a plugin that serves it.
- **Squarespace / Wix / Webflow**: sitemap is automatic; titles and descriptions are in page SEO settings; custom code injection allows JSON-LD. They may not allow arbitrary files at the root. If `llms.txt` isn't possible, put the "who is" and "Good fit for" content on a page instead.
- **Notion-based sites, Carrd, Linktree**: limited control. Recommend moving key content to a page the person controls, or at least making the "who is" text the first thing on the page.

## Hosting notes

- **GitHub Pages**: missing files return `404.html` with status 404. Some SPA setups copy `index.html` to `404.html`, so pages can look fine in a browser while crawlers see 404s. Project sites (not `user.github.io`) live under `/<repo>/`, so base paths and sitemap URLs need it.
- **Netlify / Vercel / Cloudflare Pages**: SPA rewrites (`/* → /index.html`) can serve HTML for `/llms.txt`. Make sure static files are served before the rewrite. The verifier detects this.
