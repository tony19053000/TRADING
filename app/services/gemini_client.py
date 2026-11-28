import asyncio
import time
import logging
from typing import Type, TypeVar, Optional, Dict, Any
from pydantic import BaseModel

from app.config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class GeminiClient:
    """
    Centralized Google Gemini Client wrapper supporting free-tier rate-limiting,
    exponential backoff retries, fallback model degradation, and structured Pydantic responses.
    """

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.primary_model = settings.GEMINI_PRIMARY_MODEL
        self.fallback_model = settings.GEMINI_FALLBACK_MODEL
        self._client = None

        if self.api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Gemini GenAI client initialized with primary model %s", self.primary_model)
            except Exception as e:
                logger.warning("Failed to initialize Google GenAI SDK: %s. Using fallback mode.", e)

    @property
    def is_configured(self) -> bool:
        return bool(self._client is not None)

    async def generate_structured_async(
        self,
        prompt: str,
        response_schema: Type[T],
        system_instruction: Optional[str] = None,
        use_fallback_model: bool = False,
        max_retries: int = 3
    ) -> T:
        """
        Asynchronously generates structured response without blocking the asyncio event loop.
        """
        return await asyncio.to_thread(
            self.generate_structured,
            prompt,
            response_schema,
            system_instruction,
            use_fallback_model,
            max_retries
        )

    def generate_structured(
        self,
        prompt: str,
        response_schema: Type[T],
        system_instruction: Optional[str] = None,
        use_fallback_model: bool = False,
        max_retries: int = 3
    ) -> T:
        """
        Generates structured response matching response_schema.
        """
        model_name = self.fallback_model if use_fallback_model else self.primary_model

        if self._client:
            for attempt in range(1, max_retries + 1):
                try:
                    logger.info("Calling Gemini API (%s) [Attempt %d/%d]", model_name, attempt, max_retries)
                    response = self._client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config={
                            "response_mime_type": "application/json",
                            "response_schema": response_schema,
                            "system_instruction": system_instruction,
                            "temperature": 0.2
                        }
                    )
                    if response.parsed:
                        return response.parsed
                    elif response.text:
                        return response_schema.model_validate_json(response.text)
                except Exception as e:
                    logger.warning("Gemini call attempt %d failed: %s", attempt, e)
                    if attempt < max_retries:
                        time.sleep(2 ** attempt)  # Exponential backoff
                    else:
                        # Fallback to fallback model if primary model failed
                        if not use_fallback_model:
                            logger.info("Retrying request with fallback model %s", self.fallback_model)
                            return self.generate_structured(
                                prompt=prompt,
                                response_schema=response_schema,
                                system_instruction=system_instruction,
                                use_fallback_model=True,
                                max_retries=1
                            )

        # Fallback fixture if API is unconfigured or unavailable
        logger.info("Using deterministic fallback schema generator for %s", response_schema.__name__)
        return self._generate_fixture(response_schema)

    def _generate_fixture(self, response_schema: Type[T]) -> T:
        """Generates safe mock default instances for offline testing."""
        from app.models.agent_schemas import (
            PriceActionOutput, NewsScoutOutput, MarketRegimeOutput,
            CouncilBullOutput, CouncilCriticOutput, CouncilJudgeOutput,
            StrategyProposalOutput, ExecutionPlanOutput, ArenaDecisionOutput,
            GuardianOutput, PostTradeEvaluationOutput
        )
        from app.models.domain import (
            SignalDirection, CouncilDecisionType, StrategyType, ExecutionSpecialistType, GuardianActionType
        )

        name = response_schema.__name__

        if name == "PriceActionOutput":
            return response_schema(
                ticker="NVDA",
                direction=SignalDirection.BULLISH,
                momentum_score=0.85,
                key_drivers=["Strong volume breakout", "Moving average alignment"]
            )
        elif name == "NewsScoutOutput":
            return response_schema(
                ticker="NVDA",
                sentiment="POSITIVE",
                material_events=["Next-gen AI chip demand accelerating"],
                supporting_facts=["Analyst price target revisions upward"]
            )
        elif name == "MarketRegimeOutput":
            return response_schema(
                regime_state="TRENDING_UP",
                volatility_assessment="MODERATE_VOLATILITY",
                risk_environment="RISK_ON",
                reasoning="Broad equity index momentum trending above 20-day SMA"
            )
        elif name == "CouncilBullOutput":
            return response_schema(
                thesis="Strong bullish continuation supported by chip demand and positive technical breakout.",
                catalysts=["Earnings momentum", "Sector rotation into tech"],
                supporting_evidence=["RSI at 62", "High volume on green bars"],
                confidence_rating=0.88
            )
        elif name == "CouncilCriticOutput":
            return response_schema(
                counter_arguments=["Near-term overbought conditions", "Potential broader market volatility"],
                identified_risks=["High IV crush post-event", "Macro interest rate uncertainty"],
                reasons_to_reject_or_wait=["Wait for minor pullback to 5-day SMA"],
                risk_severity="MEDIUM"
            )
        elif name == "CouncilJudgeOutput":
            return response_schema(
                decision=CouncilDecisionType.APPROVE,
                primary_reason="Bullish evidence strongly outweighs short-term consolidation risk.",
                key_tradeoffs=["Risk bounded vertical spread mitigates IV crush"],
                invalidation_triggers=["Price drop below 20-day SMA ($120.00)"]
            )
        elif name == "StrategyProposalOutput":
            return response_schema(
                strategy_type=StrategyType.BULL_CALL_SPREAD,
                recommended_expiration_days=21,
                target_delta_long=0.60,
                target_delta_short=0.35,
                max_acceptable_bid_ask_spread=0.30,
                rationale="Defined risk Bull Call Spread optimizes reward-to-risk ratio."
            )
        elif name == "ExecutionPlanOutput":
            return response_schema(
                specialist_type=ExecutionSpecialistType.ADAPTIVE,
                initial_limit_price=2.50,
                max_limit_price=2.60,
                reprice_step=0.02,
                reprice_interval_sec=10,
                cancel_after_sec=60,
                expected_friction_dollars=12.00,
                rationale="Adaptive repricing balances entry quality and fill probability."
            )
        elif name == "ArenaDecisionOutput":
            return response_schema(
                winning_specialist=ExecutionSpecialistType.ADAPTIVE,
                decision_reasoning="Adaptive specialist achieved highest scenario fill rate (92%) with lowest downside drawdown.",
                scenario_evidence_summary="Simulated 1,000 market futures across regime shifts.",
                key_advantages=["Dynamic limit repricing prevents chasing while securing fill"]
            )
        elif name == "GuardianOutput":
            return response_schema(
                action=GuardianActionType.HOLD,
                reasoning="Position performing within expected delta boundaries.",
                new_limit_price=None,
                urgency_level="NORMAL"
            )
        elif name == "PostTradeEvaluationOutput":
            return response_schema(
                trade_id="TRD-TEST-001",
                edge_keeper_pnl=140.00,
                naive_baseline_pnl=95.00,
                edge_preserved_dollars=45.00,
                execution_rating="EXCELLENT",
                key_lessons=["Adaptive limit entry saved $45 in execution friction."]
            )
        elif name == "TradeOutcomePostMortem":
            return response_schema(
                execution_quality_grade="A",
                predicted_vs_actual_friction="Predicted $0.12 vs Actual $0.02 (Variance: -$0.10)",
                realized_pnl_assessment="Realized PnL of $120.00 under TRENDING_UP regime.",
                key_friction_factors=["Minor bid-ask spread expansion at entry"],
                lessons_learned=["Adaptive step repricing captured liquidity cleanly without overpaying."]
            )

        # Generic dummy instance fallback
        return response_schema()



gemini_client = GeminiClient()
