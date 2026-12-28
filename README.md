# Research Brief Generator

**Turn a topic into a source-linked research brief from Wikipedia, arXiv,
OpenAlex, and Crossref.** It runs as a small Python CLI, needs no paid API
keys, and saves an auditable Markdown report with citations and publication
metadata.

## Try it in Codespaces

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/schechtereddie/Research-pumpkin?quickstart=1)

1. Click **Open in GitHub Codespaces** and create a Codespace on `main`.
2. Wait for the devcontainer to install the pinned dependencies.
3. In the terminal, run:

   ```bash
   python app.py "quantum error correction" --limit 6 --outfile report.md
   ```

4. Open `report.md` and use the Markdown preview (`Ctrl/Cmd+Shift+V`).

No secrets, environment variables, or local setup are required.

## Run locally

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py "graph neural networks" --limit 5 --outfile report.md
```

`--limit` accepts 1–50 items per paper source. If a provider is temporarily
unavailable, the other sources still run; the report records the failed source.

## Sources and output

| Source | Retrieved information |
|---|---|
| Wikipedia | Overview summary with a source link |
| arXiv | Recent papers, authors, abstracts, and publication dates |
| OpenAlex | Research works, venue, year, citations, and a valid landing-page link |
| Crossref | Recent publications, authors, venue, year, and DOI |

The report includes generation time, source links, and a reminder to verify
claims before relying on them. Results are best-effort: this tool gathers
sources but does not assess evidence quality or replace a literature review.

## Project map

```text
app.py              CLI, argument validation, and partial-source failure handling
research_sources.py HTTP clients and source-specific result normalization
render.py           Citation-rich Markdown report renderer
tests/              Offline tests for source parsing and report output
```

Run the test suite with:

```bash
python -m unittest discover -s tests -v
```
