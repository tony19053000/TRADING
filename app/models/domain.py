from datetime import datetime
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class SignalDirection(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"


class CouncilDecisionType(str, Enum):
    APPROVE = "APPROVE"
    WAIT = "WAIT"
    REJECT = "REJECT"


class StrategyType(str, Enum):
    BULL_CALL_SPREAD = "BULL_CALL_SPREAD"
    BEAR_PUT_SPREAD = "BEAR_PUT_SPREAD"


class ExecutionSpecialistType(str, Enum):
    AGGRESSIVE = "AGGRESSIVE"
    PATIENT = "PATIENT"
    ADAPTIVE = "ADAPTIVE"
    ALTERNATIVE_CONTRACT = "ALTERNATIVE_CONTRACT"


class GuardianActionType(str, Enum):
    WAIT = "WAIT"
    REPRICE = "REPRICE"
    CANCEL = "CANCEL"
    HOLD = "HOLD"
    REDUCE = "REDUCE"
    TAKE_PROFIT = "TAKE_PROFIT"
    CUT_LOSS = "CUT_LOSS"
    EXIT = "EXIT"


class OptionContract(BaseModel):
    symbol: str
    underlying_symbol: str
    expiration_date: str
    strike_price: float
    option_type: str  # "call" or "put"
    bid: float
    ask: float
    mid: float
    volume: int = 0
    open_interest: int = 0
    delta: Optional[float] = None
    gamma: Optional[float] = None
    theta: Optional[float] = None
    vega: Optional[float] = None
    implied_volatility: Optional[float] = None


class OptionSpread(BaseModel):
    strategy_type: StrategyType
    underlying_symbol: str
    expiration_date: str
    long_contract: OptionContract
    short_contract: OptionContract
    spread_width: float
    net_debit: float
    max_loss_per_contract: float
    max_profit_per_contract: float
    break_even: float
    reward_to_risk_ratio: float


class OpportunityCandidate(BaseModel):
    id: str
    ticker: str
    direction: SignalDirection
    confidence_score: float  # 0.0 to 1.0
    opportunity_strength: str  # "STRONG", "MODERATE", "WEAK"
    market_regime: str
    price_evidence: List[str] = Field(default_factory=list)
    news_evidence: List[str] = Field(default_factory=list)
    timestamp: str


class OpportunityDebate(BaseModel):
    opportunity_id: str
    bull_case: str
    bull_confidence: float
    critic_case: str
    critic_risk_level: str
    judge_decision: CouncilDecisionType
    judge_reasoning: str
    invalidation_conditions: List[str] = Field(default_factory=list)


class ExecutionProposal(BaseModel):
    specialist_type: ExecutionSpecialistType
    strategy_name: str
    initial_limit_price: float
    max_acceptable_price: float
    repricing_logic: str
    waiting_interval_sec: int
    cancellation_condition: str
    expected_fill_probability: float
    expected_execution_friction: float
    rationale: str


class SimulationSummary(BaseModel):
    total_scenarios: int = 1000
    fill_rate_percent: float
    avg_entry_price: float
    missed_trade_rate_percent: float
    avg_execution_friction: float
    downside_var_95: float
    robustness_score: float


class DigitalTwinComparison(BaseModel):
    edgekeeper_fill_price: float
    naive_baseline_fill_price: float
    edge_preserved_dollars: float
    execution_alpha_bps: float
    slippage_reduction_percent: float
    summary_verdict: str

