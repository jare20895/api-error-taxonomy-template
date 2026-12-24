# api-error-taxonomy-template

`api-error-taxonomy` is a template for the error codes your API returns, with a checker and a Markdown reference page. Each error has a stable code, an HTTP status, a title, a description, and whether a retry can help. The checker catches duplicate codes, codes that are not UPPER_SNAKE_CASE, statuses that are not errors, and retry flags on errors that a retry will not fix.

## Safe Public Boundary

Reads one local JSON catalog and prints problems or a Markdown page. It sends nothing. Keep real internal details out of descriptions that are published.

## Install

```bash
pip install .
# or, for development
pip install -e ".[dev]"
```

Requires Python 3.11 or later. No runtime dependencies.

## Use the template

1. Copy `examples/catalog.json` and replace the entries with your own codes.
2. Run the checker in CI: `api-error-taxonomy check catalog.json`.
3. Publish the reference page: `api-error-taxonomy render catalog.json > docs/errors.md`.

Demo, from the project folder:

```bash
api-error-taxonomy check examples/catalog.json           # examples/expected-check.txt
api-error-taxonomy check examples/bad-catalog.json       # examples/expected-bad-check.txt
api-error-taxonomy render examples/catalog.json          # examples/expected-reference.md
```

## Rules (the template's defaults)

- Codes are UPPER_SNAKE_CASE and unique within the catalog.
- `http_status` is 400 to 599.
- `retryable: true` is allowed only for statuses that can succeed later: 408, 425, 429, 500, 502, 503, and 504.
- Title and description must not be empty.
- Required fields: `code`, `http_status`, `title`, `description`, `retryable`.

Change the rules in `catalog.py` if your conventions differ, and record the change in review.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | No problems (`check`), or the page printed (`render`). |
| 1 | Problems found (each listed). |
| 2 | The catalog cannot be read, or an entry is missing a field or has a wrong type. |

## Non-goals

- Generating server code or error classes.
- Deciding which errors your API needs. The template gives the structure.

## Development

```bash
pip install -e ".[dev]"
pytest -q
ruff check src tests
```

See [validation.md](validation.md) for the executed evidence, [issues.md](issues.md) for known defects, and [backlog.md](backlog.md) for planned work.
