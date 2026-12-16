import pytest

from domain.rules import normalize_column_name, validate_company_name


def test_normalize_column_name():
    assert normalize_column_name("  cuenta__contable ") == "cuenta contable"


def test_validate_company_name():
    assert validate_company_name("  Empresa Demo  ") == "Empresa Demo"


def test_reject_short_company_name():
    with pytest.raises(ValueError):
        validate_company_name(" ")
