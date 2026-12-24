# Validation

Run from the project folder on Linux with Python 3.12, pytest 8, and ruff 0.5 (in a virtualenv). A fresh virtualenv ran the non-editable `pip install .` check of the installed `api-error-taxonomy` command, with both goldens.

## Commands Run

```bash
pytest -q
ruff check src tests
api-error-taxonomy check examples/catalog.json           # saved to examples/expected-check.txt
api-error-taxonomy check examples/bad-catalog.json       # saved to examples/expected-bad-check.txt
api-error-taxonomy render examples/catalog.json          # saved to examples/expected-reference.md
api-error-taxonomy check examples/catalog.json           # installed; diffed against the golden
```

## Output Produced

- `pytest -q`: `15 passed`. Covers a good entry; codes that are not UPPER_SNAKE_CASE (four cases); an error status requirement; the retry rule (429 allowed, 410 refused); a duplicate code with both positions; a missing field and a non-list catalog; a non-integer status and a non-boolean retry; the sorted reference page with its retry marks; the committed check, bad-check, and reference outputs; and a missing file exiting 2.
- `ruff check src tests`: `All checks passed!`
- The good catalog: `ok: 5 error codes`.
- The bad catalog lists five problems: `not_snake` (code format, status 200, empty title), `NOT_FOUND` (retryable on 404), and `NOT_FOUND` used twice (entries 1 and 2).
- The installed command matched both golden outputs.

## Bugs found during validation

- **The console script had the wrong name.** `pp.sh` names the script after the directory, `api-error-taxonomy-template`, but the documentation says `api-error-taxonomy`. The installed command did not exist until `pyproject.toml` was corrected. The fresh-install check is what showed it.
- **The bad example did not test the duplicate rule.** The first version of the bad catalog had each code once. A second `NOT_FOUND` entry was added so the duplicate rule runs.
- **A test asserted a full row.** The rendered row continues past the retry column, so the assertion was changed to a prefix match.

## Why the output is correct

- `not_snake`: lower case fails the code rule, status 200 is not an error status, and the title is empty. Each is reported once.
- `NOT_FOUND` (entry 1): 404 is not in the retryable set but the entry says retryable, so that is reported.
- `NOT_FOUND` (entry 2): the code appears at entry 1 and again at entry 2, so the duplicate is reported with both positions.
- The good catalog has five unique codes, each with a valid status, a retry flag consistent with its status, and non-empty text.

## Not Verified

- The retry set against your own service's behaviour.
- YAML catalogs (not supported in this version).
