# Reading a public Notion page without an integration token

When: user shares a `notion.so/<32-hex>` link that is publicly shared (reader/comment_only) and there is no NOTION_API_KEY, or the official API returns 404 because the page was never shared with the integration.

The page is client-rendered: `curl` of the HTML returns only `<title>Notion</title>` and meta boilerplate. Do not waste time on HTML parsing or a headless browser (a heavy Notion page can hang `wait_for_load` / `Runtime.evaluate` for 30s). Use the web app's anonymous private API — works with plain curl and a browser User-Agent.

## 1. Load page blocks

```bash
curl -s -X POST https://www.notion.so/api/v3/loadPageChunk \
  -H 'Content-Type: application/json' -H 'User-Agent: Mozilla/5.0' \
  -d '{"pageId":"<uuid-with-dashes>","limit":200,"cursor":{"stack":[]},"chunkNumber":0,"verticalColumns":false}'
```

- URL id is 32 hex; convert to UUID (8-4-4-4-12) for `pageId`.
- Response: `recordMap.block[<id>] = {value:{value:{...}}}`. Always unwrap `value.value`.

## 2. Extract text (two formats)

- Classic: `value.properties.title` = `[["text", [decorations]], ...]` — concatenate the first string of each segment.
- CRDT (newer clients / MCP-written pages): `value.crdt_data.title.n.<node>.s.i[]` — items with `t:"t"` carry `c:"text"`; join those. These blocks have NO classic `properties.title`, so a classic-only extractor silently returns empty titles.
- Images: `value.properties.source` or `value.format.display_source`.
- Page title: `properties.title` (classic) or the same CRDT decode.

## 3. Recurse into child pages

`value.content` is the ordered list of child block ids.
- A child block with `type:"page"` is a sub-page → call `loadPageChunk` for its id and recurse (keep a `seen` set).
- Blocks not present in the same chunk → fetch that block id with `loadPageChunk`.
- Some ids return `recordMap` with only `__version__` (no access / private) → mark unreadable and say so in the report; do not retry or drop silently.

## 4. Databases (`collection_view`) on the page

- `collection_view` block: `collection_id`, `view_ids`.
- Row page ids in display order: `recordMap.collection_view[view_id].value.value.page_sort` — use this instead of `queryCollection` (which returned 400 ValidationError for both `{collection}` and `{collection, collectionView, loader}` shapes).
- Collection name/schema: `recordMap.collection[collection_id].value.value.name` / `.schema`.
- Each row is a page block (`parent_table:"collection"`) → `loadPageChunk` to read it.

## 5. Download a file block (`attachment:` source)

File block: `properties.source = [["attachment:<fileId>:<filename>"]]`, `file_ids:[fileId]`, `space_id`.

1. Build the raw (unsigned) S3 URL: `https://prod-files-secure.s3.us-west-2.amazonaws.com/<spaceId>/<fileId>/<url-encoded filename>` (GET returns 403 — that is expected).
2. Sign it:

```json
POST https://www.notion.so/api/v3/getSignedFileUrls
{"urls":[{"url":"<raw s3 url>","permissionRecord":{"table":"block","id":"<file block id>"}}]}
```

3. Response `{"signedUrls":["https://file.notion.so/f/f/..."]}` → GET it, save bytes, verify with `file` (PDF/PNG) then `pdftotext` for PDFs.

Pitfall: the older body `{"urls":[{"table":"block","id":"...","spaceId":"..."}]}` returns 400 `Invalid input` — the body must carry `url` + `permissionRecord`.

## 6. Report honestly

Say which entries were readable and which returned empty recordMap; a page can look like a link but have 3 of 6 rows inaccessible.
