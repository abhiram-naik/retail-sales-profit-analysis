import pytest

from retail_analysis.report import money


@pytest.mark.parametrize("value, expected", [
    (1_234_567, "$1.23M"),
    (-990_700, "-$990.7K"),
    (580.77, "$580.77"),
])
def test_money(value, expected):
    assert money(value) == expected
