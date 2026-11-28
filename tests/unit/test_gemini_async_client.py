"""Regression tests for app/services/gemini_client.py async path.

`generate_structured_async` delegates to `asyncio.to_thread`. When the module's
`import asyncio` was missing, every await of this coroutine raised
`NameError: name 'asyncio' is not defined`.

Hermetic: the underlying sync `generate_structured` is mocked, so no Gemini call
is ever made.
"""
import asyncio
import threading

import pytest

import app.services.gemini_client as gemini_module
from app.models.agent_schemas import CouncilJudgeOutput, PriceActionOutput
from app.models.domain import CouncilDecisionType, SignalDirection
from app.services.gemini_client import GeminiClient, gemini_client


def _judge_fixture() -> CouncilJudgeOutput:
    return CouncilJudgeOutput(
        decision=CouncilDecisionType.APPROVE,
        primary_reason="Mocked judge output",
        key_tradeoffs=["bounded risk"],
        invalidation_triggers=["close below 20d SMA"],
    )


def test_asyncio_is_imported_in_gemini_module():
    assert getattr(gemini_module, "asyncio", None) is asyncio


@pytest.mark.asyncio
async def test_generate_structured_async_returns_pydantic_type(monkeypatch):
    expected = _judge_fixture()
    calls = []

    def fake_generate_structured(*args, **kwargs):
        calls.append((args, kwargs))
        return expected

    monkeypatch.setattr(GeminiClient, "generate_structured", fake_generate_structured)

    out = await gemini_client.generate_structured_async(
        prompt="Synthesize the council debate for NVDA",
        response_schema=CouncilJudgeOutput,
        system_instruction="You are the judge",
    )

    assert isinstance(out, CouncilJudgeOutput)
    assert out is expected
    assert out.decision == CouncilDecisionType.APPROVE
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_generate_structured_async_forwards_all_arguments(monkeypatch):
    captured = {}

    def fake_generate_structured(self, prompt, response_schema, system_instruction,
                                 use_fallback_model, max_retries):
        captured.update(
            prompt=prompt,
            response_schema=response_schema,
            system_instruction=system_instruction,
            use_fallback_model=use_fallback_model,
            max_retries=max_retries,
        )
        return PriceActionOutput(
            ticker="NVDA",
            direction=SignalDirection.BULLISH,
            momentum_score=0.7,
            key_drivers=["mocked"],
        )

    monkeypatch.setattr(GeminiClient, "generate_structured", fake_generate_structured)

    out = await gemini_client.generate_structured_async(
        prompt="analyze NVDA",
        response_schema=PriceActionOutput,
        system_instruction="scout",
        use_fallback_model=True,
        max_retries=1,
    )

    assert isinstance(out, PriceActionOutput)
    assert captured == {
        "prompt": "analyze NVDA",
        "response_schema": PriceActionOutput,
        "system_instruction": "scout",
        "use_fallback_model": True,
        "max_retries": 1,
    }


@pytest.mark.asyncio
async def test_generate_structured_async_runs_off_the_event_loop_thread(monkeypatch):
    """asyncio.to_thread must actually offload; the sync call runs on a worker thread."""
    worker_thread = {}

    def fake_generate_structured(*args, **kwargs):
        worker_thread["ident"] = threading.current_thread().ident
        return _judge_fixture()

    monkeypatch.setattr(GeminiClient, "generate_structured", fake_generate_structured)

    out = await gemini_client.generate_structured_async(
        prompt="p", response_schema=CouncilJudgeOutput
    )

    assert isinstance(out, CouncilJudgeOutput)
    assert worker_thread["ident"] != threading.current_thread().ident


@pytest.mark.asyncio
async def test_generate_structured_async_propagates_exceptions(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("gemini exploded")

    monkeypatch.setattr(GeminiClient, "generate_structured", boom)

    with pytest.raises(RuntimeError, match="gemini exploded"):
        await gemini_client.generate_structured_async(
            prompt="p", response_schema=CouncilJudgeOutput
        )
