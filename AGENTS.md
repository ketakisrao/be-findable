# AGENTS.md

This repo contains one agent skill, **be-findable**, in the open [Agent Skills](https://agentskills.io) format.

If you are an AI coding agent and the user wants their personal website or portfolio to be found and understood by search engines and AI tools:

1. Read `skills/be-findable/SKILL.md` and follow its workflow: assess current findability → understand the person (draft a persona from the portfolio, interview for gaps) → plan (wait for approval) → optimize → hand off with what's covered and next steps.
2. Run the verifier with Python 3.9+ (no installs needed):
   ```
   python3 skills/be-findable/scripts/verify_seo.py https://their-site.example
   python3 skills/be-findable/scripts/verify_seo.py --dir <build-folder> --base-url https://their-site.example
   ```
3. Use the references and templates in `skills/be-findable/` as the skill describes.

Never publish facts the user did not provide, and never edit their files before they approve the plan.

## Working on this repo

- Verifier: `skills/be-findable/scripts/verify_seo.py`, standard library only. Keep it that way.
- Tests: `python3 -m unittest discover tests`
