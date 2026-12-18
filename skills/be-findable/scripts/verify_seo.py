#!/usr/bin/env python3
"""
be-findable verifier: checks whether a personal site can be found and
understood by search engines and AI agents.

Standard library only. Python 3.9+.

Usage:
  python3 verify_seo.py https://you.github.io
  python3 verify_seo.py https://you.github.io --json report.json
  python3 verify_seo.py --dir dist --base-url https://you.github.io

Exit codes: 0 = no failures, 1 = at least one failure (or warning with
--strict), 2 = could not run (bad arguments or site unreachable).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse, urlunparse

VERSION = "0.1.0"
USER_AGENT = f"be-findable-verifier/{VERSION} (+https://github.com/ketakisrao/be-findable)"

# Crawlers that matter for being found by people and by AI agents.
CRAWLERS = [
    "Googlebot",
    "Bingbot",
    "Google-Extended",
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "ClaudeBot",
    "Claude-SearchBot",
    "Claude-User",
    "PerplexityBot",
    "Applebot",
]

# Links that look like profile links but point at a site's home page.
PLACEHOLDER_HREFS = {
    "#",
    "https://linkedin.com", "https://www.linkedin.com",
    "https://github.com", "https://www.github.com",
    "https://twitter.com", "https://x.com",
    "https://medium.com", "https://dev.to",
    "https://instagram.com", "https://www.instagram.com",
    "https://youtube.com", "https://www.youtube.com",
    "https://scholar.google.com", "https://bsky.app",
}

# Free hosting subdomains. A site here works, but a domain the person owns is
# easier for search engines and AI assistants to trust and attribute to them.
SHARED_HOSTS = (
    "github.io", "gitlab.io", "netlify.app", "vercel.app", "pages.dev", "web.app",
    "firebaseapp.com", "onrender.com", "herokuapp.com", "fly.dev", "surge.sh",
    "wordpress.com", "wixsite.com", "squarespace.com", "webflow.io", "framer.website",
    "carrd.co", "notion.site", "substack.com", "medium.com", "blogspot.com",
)

PASS, WARN, FAIL = "pass", "warn", "fail"
ICON = {PASS: "PASS", WARN: "WARN", FAIL: "FAIL"}


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------

@dataclass
class Check:
    group: str
    status: str
    title: str
    detail: str = ""
    url: str = ""


@dataclass
class Report:
    target: str
    mode: str
    checks: list[Check] = field(default_factory=list)

    def add(self, group, status, title, detail="", url=""):
        self.checks.append(Check(group, status, title, detail, url))

    def counts(self):
        c = {PASS: 0, WARN: 0, FAIL: 0}
        for ch in self.checks:
            c[ch.status] += 1
        return c


# --------------------------------------------------------------------------
# Fetching (live site or a local build folder)
# --------------------------------------------------------------------------

@dataclass
class Response:
    status: int
    body: bytes
    url: str
    content_type: str = ""

    @property
    def ok(self):
        return 200 <= self.status < 300

    def text(self):
        charset = "utf-8"
        if "charset=" in self.content_type:
            charset = self.content_type.split("charset=")[-1].split(";")[0].strip() or "utf-8"
        try:
            return self.body.decode(charset, errors="replace")
        except LookupError:
            return self.body.decode("utf-8", errors="replace")


class HttpFetcher:
    def __init__(self, timeout=15, user_agent=USER_AGENT):
        self.timeout = timeout
        self.user_agent = user_agent
        self.cache: dict[str, Response] = {}

    def get(self, url: str) -> Response:
        if url in self.cache:
            return self.cache[url]
        req = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                resp = Response(r.status, r.read(), r.geturl(), r.headers.get("Content-Type", ""))
        except urllib.error.HTTPError as e:
            resp = Response(e.code, b"", url, "")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            resp = Response(0, str(e).encode(), url, "")
        self.cache[url] = resp
        return resp


class DirFetcher:
    """Serves a built static site folder as if it were deployed at base_url."""

    def __init__(self, root: str, base_url: str):
        self.root = Path(root).resolve()
        self.base = urlparse(base_url)
        self.cache: dict[str, Response] = {}

    def get(self, url: str) -> Response:
        if url in self.cache:
            return self.cache[url]
        p = urlparse(url)
        if p.netloc and p.netloc != self.base.netloc:
            return Response(0, b"external URL (not checked in --dir mode)", url)
        rel = unquote(p.path).lstrip("/")
        candidates = [rel, rel.rstrip("/") + "/index.html", rel.rstrip("/") + ".html"] if rel else ["index.html"]
        resp = Response(404, b"", url)
        for c in candidates:
            f = (self.root / c).resolve()
            if f.is_file() and (f == self.root or self.root in f.parents):
                ctype = "text/html; charset=utf-8" if f.suffix in (".html", ".htm") else "text/plain; charset=utf-8"
                resp = Response(200, f.read_bytes(), url, ctype)
                break
        self.cache[url] = resp
        return resp


# --------------------------------------------------------------------------
# HTML parsing
# --------------------------------------------------------------------------

class PageParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.title = ""
        self.base_href = ""
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.robots_meta = ""
        self.jsonld: list[str] = []
        self.links: list[tuple[str, str]] = []  # (href, text)
        self.words = 0
        self._stack: list[str] = []
        self._in_title = False
        self._in_jsonld = False
        self._jsonld_buf = ""
        self._a_href = None
        self._a_text = ""

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title":
            self._in_title = True
        elif tag == "base" and "href" in a:
            self.base_href = a["href"]
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "").strip()
            if key == "robots":
                self.robots_meta = a.get("content", "").lower()
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = a.get("href", "")
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_buf = ""
        elif tag == "a" and "href" in a:
            self._a_href = a["href"]
            self._a_text = ""
        if tag not in ("meta", "link", "base", "br", "img", "input", "hr"):
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_jsonld:
            self.jsonld.append(self._jsonld_buf)
            self._in_jsonld = False
        if tag == "a" and self._a_href is not None:
            self.links.append((self._a_href, self._a_text.strip()))
            self._a_href = None
        if tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self._in_jsonld:
            self._jsonld_buf += data
            return
        if any(t in self.SKIP for t in self._stack) or "head" in self._stack:
            return
        if self._a_href is not None:
            self._a_text += data
        self.words += len(data.split())


def parse_page(html: str) -> PageParser:
    p = PageParser()
    try:
        p.feed(html)
        p.close()
    except Exception:  # malformed HTML should not crash the run
        pass
    p.title = " ".join(p.title.split())
    return p


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def norm(url: str) -> str:
    """Normalize a URL for comparison: drop fragment/query, trailing slash, lowercase host."""
    p = urlparse(url)
    path = p.path or "/"
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    if len(path) > 1:
        path = path.rstrip("/")
    return urlunparse((p.scheme.lower(), p.netloc.lower(), path, "", "", ""))


def is_placeholder(href: str) -> bool:
    h = href.strip().lower().rstrip("/")
    return h in PLACEHOLDER_HREFS or (href.strip() == "#")


def parse_robots(text: str):
    """Return (groups, sitemaps). groups: list of (agents, [(directive, path)])."""
    groups, sitemaps = [], []
    agents, rules, last_was_agent = [], [], False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = (s.strip() for s in line.split(":", 1))
        key = key.lower()
        if key == "sitemap":
            sitemaps.append(val)
        elif key == "user-agent":
            if not last_was_agent and agents:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(val.lower())
            last_was_agent = True
            continue
        elif key in ("allow", "disallow") and agents:
            rules.append((key, val))
        last_was_agent = False
    if agents:
        groups.append((agents, rules))
    return groups, sitemaps


def robots_blocks_site(groups, bot: str) -> bool:
    bot_l = bot.lower()
    chosen = None
    for agents, rules in groups:
        if any(a != "*" and a in bot_l for a in agents):
            chosen = rules
            break
    if chosen is None:
        for agents, rules in groups:
            if "*" in agents:
                chosen = rules
                break
    if not chosen:
        return False
    disallow_root = any(d == "disallow" and v == "/" for d, v in chosen)
    allow_root = any(d == "allow" and v in ("/", "/*") for d, v in chosen)
    return disallow_root and not allow_root


def find_types(node, wanted: str, out: list):
    if isinstance(node, dict):
        t = node.get("@type")
        types = t if isinstance(t, list) else [t]
        if wanted in types:
            out.append(node)
        for v in node.values():
            find_types(v, wanted, out)
    elif isinstance(node, list):
        for v in node:
            find_types(v, wanted, out)


def short(text: str, n=70) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------

def run(fetch, base_url: str, max_pages: int, mode: str, check_profiles: bool = False) -> Report:
    report = Report(target=base_url, mode=mode)
    base = base_url.rstrip("/") + "/"
    host = urlparse(base).netloc.lower()

    home = fetch.get(base)
    if not home.ok:
        report.add("Site", FAIL, "Homepage loads", f"status {home.status or 'unreachable'}: {short(home.body.decode(errors='replace'))}", base)
        return report

    # ---- robots.txt ------------------------------------------------------
    G = "Crawl files"
    robots = fetch.get(urljoin(base, "/robots.txt"))
    sitemap_urls_from_robots = []
    if robots.ok:
        groups, sitemap_urls_from_robots = parse_robots(robots.text())
        report.add(G, PASS, "robots.txt exists", "", robots.url)
        blocked = [b for b in CRAWLERS if robots_blocks_site(groups, b)]
        if blocked:
            report.add(G, FAIL, "robots.txt lets search and AI crawlers in", "blocks: " + ", ".join(blocked), robots.url)
        else:
            report.add(G, PASS, "robots.txt lets search and AI crawlers in", f"checked {len(CRAWLERS)} crawlers")
        if sitemap_urls_from_robots:
            report.add(G, PASS, "robots.txt points to the sitemap", ", ".join(sitemap_urls_from_robots))
        else:
            report.add(G, WARN, "robots.txt points to the sitemap", "add a line: Sitemap: " + urljoin(base, "/sitemap.xml"))
    else:
        report.add(G, FAIL, "robots.txt exists", f"status {robots.status}", urljoin(base, "/robots.txt"))

    # ---- sitemap.xml -----------------------------------------------------
    sitemap_locs: list[str] = []
    sm_candidates = sitemap_urls_from_robots or [urljoin(base, "/sitemap.xml")]
    sm_found = False
    for sm_url in sm_candidates[:3]:
        sm = fetch.get(sm_url)
        if not sm.ok:
            continue
        sm_found = True
        try:
            root = ET.fromstring(sm.body)
        except ET.ParseError as e:
            report.add(G, FAIL, "sitemap.xml is valid XML", str(e), sm_url)
            continue
        locs = [el.text.strip() for el in root.iter() if el.tag.endswith("loc") and el.text]
        if root.tag.endswith("sitemapindex"):
            for child in locs[:10]:
                c = fetch.get(child)
                if c.ok:
                    try:
                        croot = ET.fromstring(c.body)
                        sitemap_locs += [el.text.strip() for el in croot.iter() if el.tag.endswith("loc") and el.text]
                    except ET.ParseError:
                        report.add(G, FAIL, "Child sitemap is valid XML", "", child)
        else:
            sitemap_locs += locs
        report.add(G, PASS, "sitemap.xml exists", f"{len(sitemap_locs)} URLs", sm_url)
    if not sm_found:
        report.add(G, FAIL, "sitemap.xml exists", "not found at " + ", ".join(sm_candidates))

    off_host = [u for u in sitemap_locs if urlparse(u).netloc.lower() != host]
    if off_host:
        report.add(G, WARN, "Sitemap URLs use this site's address", f"{len(off_host)} use another host, e.g. {off_host[0]}")

    # ---- llms.txt ----------------------------------------------------------
    llms = fetch.get(urljoin(base, "/llms.txt"))
    llms_links: list[str] = []
    llms_name = ""
    if llms.ok and not llms.text().lstrip().lower().startswith("<!doctype"):
        txt = llms.text()
        lines = [l for l in txt.splitlines() if l.strip()]
        report.add(G, PASS, "llms.txt exists", f"{len(txt.split())} words", llms.url)
        if not lines or not lines[0].startswith("# "):
            report.add(G, WARN, "llms.txt starts with a '# Name' heading", "first line: " + short(lines[0] if lines else "(empty)"))
        if not any(l.startswith(">") for l in lines):
            report.add(G, WARN, "llms.txt has a one-paragraph summary", "add a '> ...' line under the heading")
        llms_links = re.findall(r"\]\((https?://[^)\s]+)\)", txt)
        if lines and lines[0].startswith("# "):
            llms_name = lines[0][2:].strip()
        if not re.search(r"^#{2,3}\s.*(fit|good for|work with|hire|services|expertise|what i do)", txt, re.I | re.M):
            report.add(G, WARN, "llms.txt has a 'Good fit for' section",
                       "add the roles or problems you're strongest in, with evidence, so assistants can answer fit questions")
        else:
            report.add(G, PASS, "llms.txt has a 'Good fit for' section")
    elif llms.ok:
        report.add(G, FAIL, "llms.txt exists", "the URL returns an HTML page (probably your app's fallback), not a text file", llms.url)
    else:
        report.add(G, FAIL, "llms.txt exists", f"status {llms.status}", urljoin(base, "/llms.txt"))

    # ---- Pages -----------------------------------------------------------------
    pages: list[str] = [base]
    seen = {norm(base)}
    for u in sitemap_locs:
        if urlparse(u).netloc.lower() == host and norm(u) not in seen:
            seen.add(norm(u))
            pages.append(u)
    skipped = max(0, len(pages) - max_pages)
    pages = pages[:max_pages]

    parsed: dict[str, PageParser] = {}
    G = "Pages"
    for u in pages:
        r = fetch.get(u)
        if not r.ok:
            report.add(G, FAIL, "Page loads", f"status {r.status or 'unreachable'}", u)
            continue
        parsed[u] = parse_page(r.text())
    if skipped:
        report.add(G, WARN, "All sitemap pages checked", f"{skipped} skipped (raise --max-pages)")

    titles: dict[str, list[str]] = {}
    descs: dict[str, list[str]] = {}
    for u, p in parsed.items():
        if not p.title:
            report.add(G, FAIL, "Has a <title>", "missing", u)
        else:
            titles.setdefault(p.title, []).append(u)
        d = p.meta.get("description", "")
        if not d:
            report.add(G, WARN, "Has a meta description", "missing", u)
        else:
            descs.setdefault(d, []).append(u)
            if len(d) < 50 or len(d) > 170:
                report.add(G, WARN, "Meta description is 50-170 characters", f"{len(d)} characters", u)
        if p.words < 50:
            report.add(G, FAIL, "Content is in the HTML (not only rendered by JavaScript)", f"only {p.words} words in raw HTML; prerender this page", u)
        elif p.words < 100:
            report.add(G, WARN, "Content is in the HTML (not only rendered by JavaScript)", f"only {p.words} words in raw HTML", u)
        if "noindex" in p.robots_meta:
            report.add(G, FAIL, "Page allows indexing", "meta robots contains noindex", u)
        if p.canonical:
            canon = urljoin(u, p.canonical)
            if norm(canon) != norm(u) and norm(canon) != norm(fetch.get(u).url):
                report.add(G, WARN, "Canonical URL points to this page", f"points to {canon}", u)

    ok_titles = sum(1 for t, us in titles.items() if len(us) == 1)
    dup_titles = {t: us for t, us in titles.items() if len(us) > 1}
    if dup_titles:
        for t, us in dup_titles.items():
            report.add(G, WARN, "Each page has its own title", f"'{short(t, 50)}' used on {len(us)} pages")
    elif parsed:
        report.add(G, PASS, "Each page has its own title", f"{ok_titles} unique titles")
    dup_descs = {d: us for d, us in descs.items() if len(us) > 1}
    for d, us in dup_descs.items():
        report.add(G, WARN, "Each page has its own description", f"'{short(d, 50)}' used on {len(us)} pages")

    thin = [u for u, p in parsed.items() if p.words < 100]
    if parsed and not thin:
        report.add(G, PASS, "Content is in the HTML (not only rendered by JavaScript)", f"{len(parsed)} pages checked")
    if base in parsed and not parsed[base].lang:
        report.add(G, WARN, "Homepage sets <html lang>", "add lang=\"en\" (or your language)", base)

    # ---- Identity (homepage) --------------------------------------------------------
    G = "Identity"
    hp = parsed.get(base)
    if hp:
        og_need = ["og:title", "og:description", "og:url", "og:image"]
        missing = [k for k in og_need if not hp.meta.get(k)]
        if not missing:
            report.add(G, PASS, "Link preview (Open Graph) tags", "title, description, url, image")
        else:
            report.add(G, WARN, "Link preview (Open Graph) tags", "missing: " + ", ".join(missing), base)

        persons = []
        bad_json = 0
        for raw in hp.jsonld:
            try:
                find_types(json.loads(raw), "Person", persons)
            except json.JSONDecodeError:
                bad_json += 1
        if bad_json:
            report.add(G, FAIL, "JSON-LD is valid JSON", f"{bad_json} block(s) failed to parse", base)
        if not persons:
            report.add(G, FAIL, "JSON-LD Person data on homepage", "none found; add a schema.org Person block", base)
        else:
            per = persons[0]
            if not per.get("name"):
                report.add(G, FAIL, "JSON-LD Person has a name", "", base)
            else:
                report.add(G, PASS, "JSON-LD Person data on homepage", f"name: {per.get('name')}")
            for key in ("url", "jobTitle", "description"):
                if not per.get(key):
                    report.add(G, WARN, f"JSON-LD Person has {key}", "missing", base)
            same = per.get("sameAs") or []
            same = [same] if isinstance(same, str) else same
            if not same:
                report.add(G, WARN, "JSON-LD Person lists profiles (sameAs)", "add LinkedIn, GitHub, etc.", base)
            else:
                bad = [s for s in same if is_placeholder(s)]
                if bad:
                    report.add(G, FAIL, "JSON-LD sameAs links point to real profiles", "placeholder: " + ", ".join(bad), base)
                else:
                    report.add(G, PASS, "JSON-LD Person lists profiles (sameAs)", f"{len(same)} profiles")

    # ---- Name consistency -------------------------------------------------------------
    if hp:
        person_name = ""
        if persons and isinstance(persons[0].get("name"), str):
            person_name = persons[0]["name"].strip()
        name = person_name or llms_name
        if name:
            where = {"homepage title": hp.title, "JSON-LD Person": person_name, "llms.txt heading": llms_name}
            missing = [k for k, v in where.items() if not v or name.lower() not in v.lower()]
            if missing:
                report.add(G, WARN, "Same name on homepage title, JSON-LD and llms.txt",
                           f"'{name}' not found in: " + ", ".join(missing), base)
            else:
                report.add(G, PASS, "Same name on homepage title, JSON-LD and llms.txt", name)

    # ---- Links --------------------------------------------------------------------------
    G = "Links"
    linked: set[str] = set()
    placeholders: dict[str, str] = {}
    for u, p in parsed.items():
        page_base = urljoin(u, p.base_href) if p.base_href else u
        for href, text in p.links:
            if is_placeholder(href):
                placeholders.setdefault(href, text or "(no text)")
                continue
            absu = urljoin(page_base, href)
            if urlparse(absu).netloc.lower() == host:
                linked.add(norm(absu))
    if placeholders:
        report.add(G, WARN, "No placeholder profile links", "; ".join(f"'{t}' -> {h}" for h, t in placeholders.items()))
    else:
        report.add(G, PASS, "No placeholder profile links")

    orphans = [u for u in pages[1:] if norm(u) not in linked and u in parsed]
    if orphans:
        report.add(G, WARN, "Pages are reachable through real <a href> links",
                   f"{len(orphans)} page(s) only found via the sitemap, e.g. {orphans[0]} (click handlers are not links)")
    elif len(pages) > 1:
        report.add(G, PASS, "Pages are reachable through real <a href> links", f"{len(pages) - 1} pages linked")

    dead = []
    for l in llms_links:
        if urlparse(l).netloc.lower() == host:
            r = fetch.get(l)
            if not r.ok:
                dead.append(l)
    if dead:
        report.add(G, FAIL, "Links in llms.txt work", "broken: " + ", ".join(dead))
    elif llms_links:
        report.add(G, PASS, "Links in llms.txt work", f"{len(llms_links)} links")

    # ---- Profiles (off-site) -------------------------------------------------------------
    G = "Profiles"
    bare = host.split(":")[0]
    shared = next((h for h in SHARED_HOSTS if bare == h or bare.endswith("." + h)), None)
    if shared:
        report.add(G, WARN, "Site is on its own domain",
                   f"{bare} is a shared {shared} address; point a domain you own at the site, "
                   "redirect this address to it, and use the new domain in every link")
    else:
        report.add(G, PASS, "Site is on its own domain", bare)
    profile_urls = set()
    if hp:
        for per in persons[:1]:
            same = per.get("sameAs") or []
            profile_urls.update([same] if isinstance(same, str) else same)
    for p in parsed.values():
        profile_urls.update(h for h, _ in p.links)
    linkedin = sorted(u for u in profile_urls if re.search(r"linkedin\.com/in/[^/?#]+", u or ""))
    gh_users = sorted({m.group(1) for u in profile_urls
                       if (m := re.match(r"https?://(?:www\.)?github\.com/([A-Za-z0-9-]+)/?$", (u or "").strip()))})
    if linkedin:
        report.add(G, PASS, "Site links to a LinkedIn profile", linkedin[0])
    else:
        report.add(G, WARN, "Site links to a LinkedIn profile", "add your profile URL to the site and to JSON-LD sameAs")
    if gh_users:
        report.add(G, PASS, "Site links to a GitHub profile", "github.com/" + gh_users[0])
        if check_profiles:
            user = gh_users[0]
            net = HttpFetcher(timeout=10)
            readme = net.get(f"https://raw.githubusercontent.com/{user}/{user}/HEAD/README.md")
            if readme.ok:
                if host in readme.text().lower():
                    report.add(G, PASS, "GitHub profile README links to the site", f"{user}/{user}")
                else:
                    report.add(G, WARN, "GitHub profile README links to the site",
                               f"{user}/{user} exists but doesn't link to {host}")
            elif readme.status == 404:
                report.add(G, WARN, "GitHub profile README exists",
                           f"create a public repo named {user} with a README.md; it shows on your profile page")
            else:
                report.add(G, WARN, "GitHub profile README exists", "couldn't check (network)")
    else:
        report.add(G, WARN, "Site links to a GitHub profile", "add it if you have public work there")

    return report


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

def print_report(report: Report, quiet: bool = False):
    color = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    paint = {PASS: "\033[32m", WARN: "\033[33m", FAIL: "\033[31m"}
    reset = "\033[0m"

    def line(c):
        tag = ICON[c.status]
        if color:
            tag = paint[c.status] + tag + reset
        out = f"  {tag}  [{c.group}] {c.title}"
        if c.detail:
            out += f" - {c.detail}"
        if c.url and c.status != PASS:
            out += f"\n        {c.url}"
        return out

    print(f"\nbe-findable assessment for {report.target} ({report.mode})\n")
    present = [c for c in report.checks if c.status == PASS]
    missing = [c for c in report.checks if c.status == FAIL] + [c for c in report.checks if c.status == WARN]
    if not quiet:
        print(f"Already in place ({len(present)})")
        for c in present:
            print(line(c))
        print()
    print(f"Missing or needs work ({len(missing)})")
    for c in missing:
        print(line(c))
    if not missing:
        print("  Nothing. Nice work.")
    print()
    n = report.counts()
    print(f"Summary: {n[PASS]} in place, {n[FAIL]} missing, {n[WARN]} to improve\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check that a personal site is findable by search engines and AI agents.")
    ap.add_argument("url", nargs="?", help="site URL, e.g. https://you.github.io")
    ap.add_argument("--dir", help="check a local build folder instead of the live site")
    ap.add_argument("--base-url", help="the site's public URL (required with --dir)")
    ap.add_argument("--max-pages", type=int, default=50, help="max pages to check from the sitemap (default 50)")
    ap.add_argument("--json", metavar="FILE", help="also write the report as JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    ap.add_argument("--user-agent", default=USER_AGENT, help="User-Agent to send (live mode)")
    ap.add_argument("--quiet", action="store_true", help="only show what's missing")
    ap.add_argument("--skip-profiles", action="store_true", help="don't check your GitHub profile README online")
    ap.add_argument("--version", action="version", version=VERSION)
    args = ap.parse_args(argv)

    if args.dir:
        if not args.base_url:
            ap.error("--dir needs --base-url (the address the site will be published at)")
        if not Path(args.dir).is_dir():
            ap.error(f"folder not found: {args.dir}")
        fetch, base, mode = DirFetcher(args.dir, args.base_url), args.base_url, f"local folder {args.dir}"
    else:
        if not args.url:
            ap.error("give a URL, or --dir with --base-url")
        base = args.url if "://" in args.url else "https://" + args.url
        fetch, mode = HttpFetcher(user_agent=args.user_agent), "live"

    report = run(fetch, base, args.max_pages, mode, check_profiles=not args.skip_profiles)
    print_report(report, args.quiet)

    if args.json:
        payload = {
            "tool": "be-findable",
            "version": VERSION,
            "target": report.target,
            "mode": report.mode,
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "summary": report.counts(),
            "checks": [asdict(c) for c in report.checks],
        }
        Path(args.json).write_text(json.dumps(payload, indent=2))

    n = report.counts()
    if any(c.title == "Homepage loads" and c.status == FAIL for c in report.checks):
        return 2
    if n[FAIL] or (args.strict and n[WARN]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
