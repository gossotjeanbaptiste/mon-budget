from datetime import date
import pytest

from tresora import banques


@pytest.mark.parametrize("s, attendu", [("18/12/2026", date(2026, 12, 18)), ("2026-12-18T10:00", date(2026, 12, 18)),
                                         ("18/12/26", date(2026, 12, 18)), ("18-12-2026", date(2026, 12, 18)),
                                         ("18.12.2026", date(2026, 12, 18)), ("20261218", date(2026, 12, 18)), ("demain", None)])
def test_date(s, attendu):
    assert banques._date(s) == attendu
