import pytest
from search import allowed_files, post_filter, pre_filter

@pytest.mark.parametrize("name, expected", [
    ("priya", {"witness_statement", "valuation_report"}),
    ("tom", set()),
    ("dr_okafor", {"valuation_report"}),
    ("stranger", set()),
])
def test_access(name, expected):
    assert set(allowed_files(name)) == expected
    for search in (pre_filter, post_filter):
        assert set(search(name, "land value")) == expected
