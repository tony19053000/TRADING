from typing import List, Optional, Any
from pydantic import BaseModel, Field, field_validator
from app.models.domain import SignalDirection, CouncilDecisionType, StrategyType, ExecutionSpecialistType, GuardianActionType


class PriceActionOutput(BaseModel):
    ticker: str
    direction: SignalDirection
    momentum_score: float = Field(ge=0.0, le=1.0)
    key_drivers: List[str]


class NewsScoutOutput(BaseModel):
    ticker: str
    sentiment: str  # "POSITIVE", "NEGATIVE", "NEUTRAL"
    material_events: List[str]
    supporting_facts: List[str]


class MarketRegimeOutput(BaseModel):
    regime_state: str  # "TRENDING_UP", "HIGH_VOLATILITY", etc.
    volatility_assessment: str
    risk_environment: str  # "RISK_ON", "RISK_OFF"
    reasoning: str


class CouncilBullOutput(BaseModel):
    thesis: str
    catalysts: List[str]
    supporting_evidence: List[str]
    confidence_rating: float = Field(ge=0.0, le=1.0)


class CouncilCriticOutput(BaseModel):
    counter_arguments: List[str]
    identified_risks: List[str]
    reasons_to_reject_or_wait: List[str]
    risk_severity: str  # "HIGH", "MEDIUM", "LOW"

    @field_validator("risk_severity", mode="before")
    @classmethod
    def normalize_severity(cls, v: Any) -> str:
        if isinstance(v, str):
            return v.upper()
        return "MEDIUM"



class CouncilJudgeOutput(BaseModel):
    decision: CouncilDecisionType
    primary_reason: str
    key_tradeoffs: List[str]
    invalidation_triggers: List[str]


class StrategyProposalOutput(BaseModel):
    strategy_type: StrategyType
    recommended_expiration_days: int
    target_delta_long: float
    target_delta_short: float
    max_acceptable_bid_ask_spread: float
    rationale: str


class ExecutionPlanOutput(BaseModel):
    specialist_type: ExecutionSpecialistType
    initial_limit_price: float
    max_limit_price: float
    reprice_step: float
    reprice_interval_sec: int
    cancel_after_sec: int
    expected_friction_dollars: float
    rationale: str


class ArenaDecisionOutput(BaseModel):
    winning_specialist: ExecutionSpecialistType
    decision_reasoning: str
    scenario_evidence_summary: str
    key_advantages: List[str]


class GuardianOutput(BaseModel):
    action: GuardianActionType
    reasoning: str
    new_limit_price: Optional[float] = None
    urgency_level: str  # "IMMEDIATE", "NORMAL", "LOW"


class PostTradeEvaluationOutput(BaseModel):
    trade_id: str
    edge_keeper_pnl: float
    naive_baseline_pnl: float
    edge_preserved_dollars: float
    execution_rating: str  # "EXCELLENT", "ACCEPTABLE", "POOR"
    key_lessons: List[str]


class TradeOutcomePostMortem(BaseModel):
    execution_quality_grade: str  # "A+", "A", "B", "C", "F"
    predicted_vs_actual_friction: str
    realized_pnl_assessment: str
    key_friction_factors: List[str]
    lessons_learned: List[str]

