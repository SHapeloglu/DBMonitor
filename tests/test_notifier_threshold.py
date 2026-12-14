"""Notifier threshold ifadesi: eval yerine güvenli ayrıştırıcı."""
from types import SimpleNamespace

import pytest

from core.notifier import Notifier


def _m(severity=1, kategori="kalite", sonuc="OK", db_type="postgresql"):
    return SimpleNamespace(severity=severity, kategori=kategori, sonuc=sonuc, db_type=db_type)


def _filtre(metrics, threshold):
    return Notifier._filter(object.__new__(Notifier), metrics, threshold)


def test_severity_karsilastirma():
    ms = [_m(severity=1), _m(severity=3)]
    assert _filtre(ms, "severity >= 3") == [ms[1]]


def test_and_ve_string_karsilastirma():
    a = _m(severity=3, kategori="guvenlik")
    b = _m(severity=3, kategori="kalite")
    assert _filtre([a, b], "severity == 3 and kategori == 'guvenlik'") == [a]


def test_or_ve_not():
    a = _m(sonuc="ERROR")
    b = _m(sonuc="OK", severity=1)
    assert _filtre([a, b], "sonuc == 'ERROR' or severity == 1") == [a, b]
    assert _filtre([a, b], "not (sonuc == 'ERROR')") == [b]


def test_zincirleme_karsilastirma():
    assert _filtre([_m(severity=2)], "1 <= severity < 3") != []
    assert _filtre([_m(severity=3)], "1 <= severity < 3") == []


@pytest.mark.parametrize("ifade", [
    "__import__('os').system('id')",
    "().__class__",
    "open('/etc/passwd')",
    "severity.__class__",
    "[1,2]",
    "lambda: 1",
    "bilinmeyen == 1",
])
def test_izinsiz_ifade_reddedilir(ifade):
    assert _filtre([_m()], ifade) == []


def test_sozdizimi_hatasi_bos_doner():
    assert _filtre([_m()], "severity >=") == []
