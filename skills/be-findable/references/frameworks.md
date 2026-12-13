# Framework notes

How to get page text into the HTML (prerendering) and set per-page head tags. Check the project's framework version before applying; APIs change.

Static files (`robots.txt`, `sitemap.xml`, `llms.txt`) go in the folder the build copies as-is, shown below.

## Angular (v17+)

- **Static files**: `public/` (older projects: `src/assets/` plus an `assets` entry in `angular.json`).
- **Prerender**: `ng add @angular/ssr`, then in `angular.json` build options set `"outputMode": "static"` (v19+) or `"prerender": true`. Routes with parameters need `getPrerenderParams` in `app.routes.server.ts`:
  ```ts
  { path: 'blog/:slug', renderMode: RenderMode.Prerender,
    async getPrerenderParams() { return POSTS.map(p => ({ slug: p.slug })); } }
  ```
- **Head tags**: route `title`, plus `Title` and `Meta` services from `@angular/platform-browser` for per-page descriptions.
- **Links**: use `routerLink` on an `<a>`, not `(click)="router.navigate(...)"` on a div or article.
- **GitHub Pages**: deploy `dist/<project>/browser`. Set `--base-href /<repo>/` unless it's a `user.github.io` repo.

## React with Vite (single-page app)

- **Static files**: `public/`.
- **Prerender**: move to a framework with static export (Next.js, Astro, React Router framework mode with `prerender`), or use a prerender plugin. A plain Vite SPA ships an empty `<div id="root">`.
- **Head tags**: React 19 supports `<title>` and `<meta>` inside components; otherwise use `react-helmet-async`.

## Next.js

- **Static files**: `public/`.
- **Prerender**: App Router pages are static by default; for full static hosting set `output: 'export'` in `next.config.js`. Use `generateStaticParams` for dynamic routes.
- **Head tags**: `export const metadata` or `generateMetadata` per page.
- **Sitemap/robots**: `app/sitemap.ts` and `app/robots.ts` can generate them.

## Astro

- **Static files**: `public/`.
- **Prerender**: static by default.
- **Head tags**: put them in a layout and pass `title`/`description` as props.
- **Sitemap**: `@astrojs/sitemap` integration.

## Vue / Nuxt

- **Vue SPA**: same issue as a React SPA; use Nuxt or a prerender plugin.
- **Nuxt**: `nuxi generate` for static output; `useHead` / `useSeoMeta` per page; `public/` for static files.

## Hugo, Jekyll, Eleventy, plain HTML

- Already static, so content is in the HTML.
- **Static files**: Hugo `static/`, Jekyll site root, Eleventy passthrough copy, plain HTML the root folder.
- Jekyll: `jekyll-seo-tag` and `jekyll-sitemap` plugins help.

## Hosting notes

- **GitHub Pages**: a missing file returns `404.html`. Some SPA setups copy `index.html` to `404.html`, so `/llms.txt` may "load" but return HTML. The verifier detects this.
- **Netlify / Vercel / Cloudflare Pages**: SPA rewrites (`/* → /index.html`) can do the same. Make sure static files are served before the rewrite.
