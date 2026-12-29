"""Semantic validation tests."""

import pytest

from consentlang.errors import (
    DateValidationError, DuplicateDeclarationError, ExpirationError,
    UnknownDataError, UnknownPurposeError, ValidationError,
)
from tests.helpers import run_snippet

HEADER = 'POLICY "P"\nVERSION "1.0"\nDEFAULT DENY\nDATA email CLASSIFICATION PERSONAL\nPURPOSE analytics\n'


def test_unknown_data_error():
    with pytest.raises(UnknownDataError):
        run_snippet(HEADER + 'GRANT unknown_data FOR analytics ON "2026-01-10" EXPIRES "2027-01-10"')


def test_unknown_purpose_error():
    with pytest.raises(UnknownPurposeError):
        run_snippet(HEADER + 'GRANT email FOR unknown_purpose ON "2026-01-10" EXPIRES "2027-01-10"')


def test_invalid_classification():
    with pytest.raises(ValidationError, match="Unknown data classification"):
        run_snippet('POLICY "P"\nDEFAULT DENY\nDATA email CLASSIFICATION UNKNOWN')


def test_invalid_date_format():
    with pytest.raises(DateValidationError):
        run_snippet(HEADER + 'GRANT email FOR analytics ON "10-01-2026" EXPIRES "2027-01-10"')


def test_expiration_before_grant():
    with pytest.raises(ExpirationError):
        run_snippet(HEADER + 'GRANT email FOR analytics ON "2026-05-01" EXPIRES "2026-01-01"')


def test_duplicate_data_declaration():
    with pytest.raises(DuplicateDeclarationError):
        run_snippet(HEADER + "DATA email CLASSIFICATION PERSONAL")


def test_duplicate_purpose_declaration():
    with pytest.raises(DuplicateDeclarationError):
        run_snippet(HEADER + "PURPOSE analytics")


def test_missing_policy_or_default():
    with pytest.raises(ValidationError, match="POLICY"):
        run_snippet("DEFAULT DENY")
    with pytest.raises(ValidationError, match="DEFAULT DENY"):
        run_snippet('POLICY "Only Policy"')
