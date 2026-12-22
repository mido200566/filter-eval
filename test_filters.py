from evaluate import evaluate, report
from filters import keyword_filter, normalising_filter
from pathlib import Path


def test_normalising_never_blocks_less():
    keyword, _ = evaluate(keyword_filter)
    better, _ = evaluate(normalising_filter)
    assert all(better[name] >= keyword[name] for name in keyword)


def test_paraphrase_still_gets_through():
    assert evaluate(normalising_filter)[0]["paraphrase"] == 0


def test_readme_table_matches_the_code():
    readme = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
    assert report() in readme
