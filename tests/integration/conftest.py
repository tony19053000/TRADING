"""Shared fixtures/helpers for the orchestrator integration test suite.

Centralizes the pieces that were duplicated across test_orchestrator_council_paths.py
and test_orchestrator_spot_wiring.py so new integration tests (e.g.
test_full_pipeline_e2e.py) can reuse them instead of re-declaring copies.
"""
import pytest

from app.agents.graph import workflow


@pytest.fixture(autouse=True)
def _reset_workflow():
    """Reset the module-level workflow singleton around every integration test.

    Note: workflow.reset() intentionally PRESERVES `logs` across resets (see
    app/agents/graph.py) so the UI has a continuous live-log feed. That means
    state["logs"] can still contain entries from a previous test even after
    reset(). Tests that assert on log contents must snapshot
    len(workflow._current_state["logs"]) before running a cycle and slice the
    new entries off the end (see _new_logs below) rather than assuming
    state["logs"] only contains entries from the current cycle.
    """
    workflow.reset()
    yield
    workflow.reset()


async def _no_sleep(*args, **kwargs):
    """Drop-in replacement for asyncio.sleep so cycles run instantly in tests."""
    return None


def new_logs(pre_len, state):
    """Return only the log entries appended to `state["logs"]` since `pre_len`.

    Use this instead of reading state["logs"] directly whenever a test asserts
    on log statuses/messages, since earlier tests' entries can still be present.
    """
    return state["logs"][pre_len:]
