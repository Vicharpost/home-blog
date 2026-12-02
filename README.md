# Small-space home blog

An affiliate blog run by a weekly AI agent. Plain-English summary:

- `content/` holds the articles (simple text files).
- `python build.py` turns them into the website in `docs/`.
- `python qa.py` is the quality check every article must pass.
- GitHub Pages serves the `docs/` folder as the live site.
- `AGENTS.md` is the rulebook the weekly agent follows.
- `REPORT.md` is where the agent leaves its weekly report.

Setup: install the three Python packages in `requirements.txt`, fill in `site.yml`, then run `python build.py`.
