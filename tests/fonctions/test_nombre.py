import pytest

from tresora.classeur import nombre


@pytest.mark.parametrize("v, attendu", [(None, 0.0), ("", 0.0), (3, 3.0), ("12,5", 12.5), ("1 200,25", 1200.25), ("1\u202f200,25\u00a0€", 1200.25), ("abc", 0.0)])
def test_nombre(v, attendu):
    assert nombre(v) == attendu
