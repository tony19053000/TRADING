"""Regression tests for app/models/agent_schemas.py normalization validators.

Covers the CouncilCriticOutput.risk_severity `normalize_severity` validator.
Before the fix, a lowercase severity from Gemini flowed straight through and a
non-string value raised a ValidationError.

Hermetic: pure Pydantic construction, no network.
"""
import pytest

from app.models.agent_schemas import CouncilCriticOutput

BASE_CRITIC_FIELDS = {
    "counter_arguments": ["Overbought RSI"],
    "identified_risks": ["IV crush after earnings"],
    "reasons_to_reject_or_wait": ["Wait for pullback"],
}


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("high", "HIGH"),
        ("medium", "MEDIUM"),
        ("low", "LOW"),
        ("HiGh", "HIGH"),
        ("HIGH", "HIGH"),
        ("MEDIUM", "MEDIUM"),
        ("LOW", "LOW"),
    ],
)
def test_risk_severity_is_normalized_to_uppercase(raw, expected):
    out = CouncilCriticOutput(risk_severity=raw, **BASE_CRITIC_FIELDS)
    assert out.risk_severity == expected


@pytest.mark.parametrize("bad", [None, 3, 7.5, True, {"level": "high"}, ["HIGH"]])
def test_non_string_risk_severity_falls_back_to_medium(bad):
    """A non-string severity must degrade to MEDIUM, not raise."""
    out = CouncilCriticOutput(risk_severity=bad, **BASE_CRITIC_FIELDS)
    assert out.risk_severity == "MEDIUM"


def test_normalized_severity_survives_round_trip_serialization():
    out = CouncilCriticOutput(risk_severity="low", **BASE_CRITIC_FIELDS)
    assert out.model_dump()["risk_severity"] == "LOW"
    reparsed = CouncilCriticOutput.model_validate_json(out.model_dump_json())
    assert reparsed.risk_severity == "LOW"


def test_validator_is_registered_in_before_mode():
    """The validator must run BEFORE type coercion so non-strings are rescued."""
    decorators = CouncilCriticOutput.__pydantic_decorators__.field_validators
    assert "normalize_severity" in decorators
    info = decorators["normalize_severity"].info
    assert info.mode == "before"
    assert "risk_severity" in decorators["normalize_severity"].info.fields
