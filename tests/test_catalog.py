import json

import pytest

from api_error_taxonomy.catalog import CatalogError, Entry, check, load, render


def entry(**overrides):
    data = {
        "code": "NOT_FOUND",
        "http_status": 404,
        "title": "Not found",
        "description": "Missing.",
        "retryable": False,
    }
    data.update(overrides)
    return data


def write(tmp_path, data):
    path = tmp_path / "c.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_a_good_entry_has_no_problems():
    assert check([Entry("NOT_FOUND", 404, "Not found", "Missing.", False)]) == []


@pytest.mark.parametrize("code", ["not_snake", "Mixed_Case", "TRAILING_", "_LEADING"])
def test_codes_must_be_upper_snake_case(code):
    assert "code must be UPPER_SNAKE_CASE" in check([Entry(code, 404, "t", "d", False)])[0]


def test_status_must_be_an_error_status():
    assert "not a client or server error" in check([Entry("OK_THING", 200, "t", "d", False)])[0]


def test_retry_only_for_statuses_that_can_succeed_later():
    assert check([Entry("LIMIT", 429, "t", "d", True)]) == []
    assert "marked retryable" in check([Entry("GONE", 410, "t", "d", True)])[0]


def test_duplicate_codes_are_reported_with_both_positions():
    problems = check([Entry("NOT_FOUND", 404, "a", "b", False), Entry("NOT_FOUND", 404, "c", "d", False)])
    assert problems == ["NOT_FOUND: code is used twice (entries 0 and 1)"]


def test_load_refuses_a_missing_field_and_a_non_list(tmp_path):
    bad = dict(entry())
    del bad["title"]
    with pytest.raises(CatalogError, match="missing 'title'"):
        load(write(tmp_path, [bad]))
    with pytest.raises(CatalogError, match="JSON array"):
        load(write(tmp_path, {"code": "X"}))


def test_load_refuses_a_non_integer_status_and_a_non_boolean_retry(tmp_path):
    with pytest.raises(CatalogError, match="whole number"):
        load(write(tmp_path, [entry(http_status="404")]))
    with pytest.raises(CatalogError, match="true or false"):
        load(write(tmp_path, [entry(retryable="yes")]))


def test_render_sorts_by_code_and_marks_retry(examples):
    rows = render(load(examples / "catalog.json")).splitlines()
    codes = [r.split("`")[1] for r in rows if r.startswith("| `")]
    assert codes == sorted(codes)
    assert any(r.startswith("| `RATE_LIMITED` | 429 | yes |") for r in rows)
