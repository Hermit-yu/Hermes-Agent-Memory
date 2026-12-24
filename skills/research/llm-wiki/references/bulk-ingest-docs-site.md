# Bulk Ingest: a whole documentation site

Single-article ingest (Ingest ① in SKILL.md) uses `web_extract` per URL. That is the wrong tool
for a 200+-page documentation site — hundreds of per-page fetches are slow, rate-limited, and
lose the section hierarchy. Documentation sites are bulk-ingested instead.

## Route the source by size

1. **One page** → `web_extract` the URL, save to `raw/articles/`. Done.
2. **A whole docs site** → find the site's bulk text export BEFORE fetching pages individually:

   ```bash
   curl -sL https://example.com/docs/llms-full.txt -o site-full.txt
   curl -sL https://example.com/docs/llms.txt   -o site-index.txt
   ```

   Many modern doc frameworks (and anything following Karpathy's LLM-wiki convention) emit:
   - `llms.txt` — a short index: every page as `- [Title](url): one-line description`.
   - `llms-full.txt` — the entire site concatenated, usually with a per-page source marker.

   One `llms-full.txt` replaces hundreds of page fetches. Check for it in the first minute;
   a site that has one makes the whole job a single download plus a local split.

3. If neither file exists, fall back to the sitemap (`/sitemap.xml`) for the URL list, then
   `web_extract` in batches — and expect the per-page route to be the slow path.

## Splitting `llms-full.txt`

Concatenated exports delimit pages with a source marker. Split on it, not on Markdown headings —
a heading (`# Foo`) repeats inside a single page for sub-sections and gives false boundaries.

```python
import re
text = open("site-full.txt").read()
# The delimiter is the site's own provenance comment; confirm the exact form first.
parts = re.split(r'<!-- source: (.+?) -->', text)   # [head, path, body, path, body, ...]
docs = [(parts[i].strip(), parts[i+1]) for i in range(1, len(parts), 2)]
```

For each doc derive:
- `title` — first `# ` line of the body.
- `url` — map the source path back to the public URL (strip `apps/docs/content/en/`-style prefixes).
- `section` — first path component, to group pages by the site's own navigation.

## Layered landing (fits the three-layer wiki)

- **All pages → `raw/docs/`**, one file per page, filename = path with `/`→`__`. Immutable, each
  with `source_url` + `source_path` + `sha256` of the body (the raw-frontmatter rule in SKILL.md).
  This is the greppable full-text layer.
- **Index pages → `entities/`**, one per section, listing every page as `- **[Title](url)** — description`.
  Take descriptions from `llms.txt` when present; for index/overview pages the export omits, lift
  the first prose paragraph of the body.
- **`index.md`** gains one entry per section index page, with page counts.
- **`log.md`** gets a single `ingest` entry covering the batch.

## Verify before reporting done

- Recompute `sha256` over the body (frontmatter stripped, exactly as authored) for every landed
  raw file and assert the count matches the split. `N/N verified` is the done condition.
- Confirm inbound/outbound links: every section index links back to the overview, the overview
  links to every section.
- Run `scripts/lint_wiki.py` before calling it complete.

## Pitfalls

- **Check for `llms-full.txt` before per-page fetching** — it turns a multi-hundred-fetch crawl
  into one download; skipping it wastes the bulk of the effort on the slow path.
- **Split on the site's source marker, not on `#` headings** — sub-section headings repeat within
  a page and split one page into fragments.
- **Normalize trailing slashes when matching URLs to the index** — `llms.txt` may list `.../index/`
  while the export path has no slash; an exact string compare silently drops those pages from
  description coverage.
- **Stub pages are real but near-empty** — a few dozen characters means a placeholder, not a
  fetch failure. Land it, but note it in the log so a later session doesn't re-chase it.