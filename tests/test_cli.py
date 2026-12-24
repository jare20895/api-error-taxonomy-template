from api_error_taxonomy.cli import main


def test_the_good_catalog_checks_clean(examples, monkeypatch, capsys):
    monkeypatch.chdir(examples.parent)
    assert main(["check", "examples/catalog.json"]) == 0
    assert capsys.readouterr().out == (examples / "expected-check.txt").read_text(encoding="utf-8")


def test_the_bad_catalog_lists_every_problem_and_exits_one(examples, monkeypatch, capsys):
    monkeypatch.chdir(examples.parent)
    assert main(["check", "examples/bad-catalog.json"]) == 1
    assert capsys.readouterr().out == (examples / "expected-bad-check.txt").read_text(encoding="utf-8")


def test_render_matches_the_reference_page(examples, monkeypatch, capsys):
    monkeypatch.chdir(examples.parent)
    assert main(["render", "examples/catalog.json"]) == 0
    assert capsys.readouterr().out == (examples / "expected-reference.md").read_text(encoding="utf-8")


def test_a_missing_file_exits_two(tmp_path, capsys):
    assert main(["check", str(tmp_path / "none.json")]) == 2
    assert "cannot read" in capsys.readouterr().err
