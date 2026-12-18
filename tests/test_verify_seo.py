import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "be-findable" / "scripts"))

import verify_seo as v  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"
BASE = "https://ada.example"


def run(name):
    return v.run(v.DirFetcher(str(FIX / name), BASE), BASE, 50, "test")


def statuses(report, title):
    return [c.status for c in report.checks if c.title == title]


class GoodSite(unittest.TestCase):
    def setUp(self):
        self.r = run("good")

    def test_no_failures(self):
        fails = [c for c in self.r.checks if c.status == v.FAIL]
        self.assertEqual(fails, [], fails)

    def test_finds_person(self):
        self.assertIn(v.PASS, statuses(self.r, "JSON-LD Person data on homepage"))

    def test_name_consistent_and_fit(self):
        self.assertIn(v.PASS, statuses(self.r, "Same name on homepage title, JSON-LD and llms.txt"))
        self.assertIn(v.PASS, statuses(self.r, "llms.txt has a 'Good fit for' section"))

    def test_pages_linked(self):
        self.assertIn(v.PASS, statuses(self.r, "Pages are reachable through real <a href> links"))


class BadSite(unittest.TestCase):
    def setUp(self):
        self.r = run("bad")

    def test_blocked_crawler(self):
        c = [c for c in self.r.checks if c.title == "robots.txt lets search and AI crawlers in"][0]
        self.assertEqual(c.status, v.FAIL)
        self.assertIn("GPTBot", c.detail)

    def test_missing_llms(self):
        self.assertIn(v.FAIL, statuses(self.r, "llms.txt exists"))

    def test_empty_shell(self):
        self.assertIn(v.FAIL, statuses(self.r, "Content is in the HTML (not only rendered by JavaScript)"))

    def test_missing_person(self):
        self.assertIn(v.FAIL, statuses(self.r, "JSON-LD Person data on homepage"))

    def test_placeholder_and_orphans(self):
        self.assertIn(v.WARN, statuses(self.r, "No placeholder profile links"))
        self.assertIn(v.WARN, statuses(self.r, "Pages are reachable through real <a href> links"))

    def test_shared_canonical_and_titles(self):
        self.assertIn(v.WARN, statuses(self.r, "Canonical URL points to this page"))
        self.assertIn(v.WARN, statuses(self.r, "Each page has its own title"))


class NameMismatch(unittest.TestCase):
    def test_mismatch_warns(self):
        import shutil, tempfile
        d = Path(tempfile.mkdtemp())
        shutil.copytree(FIX / "good", d / "site")
        (d / "site" / "llms.txt").write_text("# A. King\n\n> Someone.\n")
        r = v.run(v.DirFetcher(str(d / "site"), BASE), BASE, 50, "test")
        self.assertIn(v.WARN, statuses(r, "Same name on homepage title, JSON-LD and llms.txt"))
        self.assertIn(v.WARN, statuses(r, "llms.txt has a 'Good fit for' section"))
        shutil.rmtree(d)


class OwnDomain(unittest.TestCase):
    def test_own_domain_passes(self):
        self.assertIn(v.PASS, statuses(run("good"), "Site is on its own domain"))

    def test_shared_host_warns(self):
        base = "https://ada.github.io"
        r = v.run(v.DirFetcher(str(FIX / "good"), base), base, 50, "test")
        self.assertIn(v.WARN, statuses(r, "Site is on its own domain"))


class Robots(unittest.TestCase):
    def test_specific_group_wins(self):
        groups, sm = v.parse_robots("User-agent: *\nDisallow: /\n\nUser-agent: ClaudeBot\nAllow: /\nSitemap: https://x/s.xml")
        self.assertTrue(v.robots_blocks_site(groups, "GPTBot"))
        self.assertFalse(v.robots_blocks_site(groups, "ClaudeBot"))
        self.assertEqual(sm, ["https://x/s.xml"])

    def test_shared_group(self):
        groups, _ = v.parse_robots("User-agent: GPTBot\nUser-agent: CCBot\nDisallow: /\n")
        self.assertTrue(v.robots_blocks_site(groups, "GPTBot"))
        self.assertFalse(v.robots_blocks_site(groups, "Googlebot"))


if __name__ == "__main__":
    unittest.main()
