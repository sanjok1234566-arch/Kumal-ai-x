from dataclasses import dataclass
from typing import Protocol

@dataclass
class MarketState:
    symbol: str
    price: float
    returns: list[float]
    cash: float
    equity: float

@dataclass
class Vote:
    agent: str
    action: str
    confidence: float
    rationale: str

class Agent(Protocol):
    name: str
    def evaluate(self, state: MarketState) -> Vote: ...

class TrendAgent:
    name = "trend"
    def evaluate(self, s):
        avg = sum(s.returns[-5:]) / max(1, len(s.returns[-5:]))
        return Vote(self.name, "BUY" if avg > 0.001 else "HOLD", min(.9, abs(avg)*100), f"5-sample mean return={avg:.5f}")

class MomentumAgent:
    name = "momentum"
    def evaluate(self, s):
        r = s.returns[-1] if s.returns else 0
        return Vote(self.name, "BUY" if r > .002 else "SELL" if r < -.004 else "HOLD", min(.95, abs(r)*80), f"Latest return={r:.5f}")

class MeanReversionAgent:
    name = "mean_reversion"
    def evaluate(self, s):
        if len(s.returns) < 5: return Vote(self.name, "HOLD", 0, "Insufficient observations")
        mean = sum(s.returns[-5:])/5
        return Vote(self.name, "BUY" if mean < -.003 else "HOLD", min(.8, abs(mean)*50), f"Recent mean={mean:.5f}; simplistic contrarian test")

class VolatilityAgent:
    name = "volatility"
    def evaluate(self, s):
        vals = s.returns[-10:]
        vol = (sum(x*x for x in vals)/len(vals))**.5 if vals else 0
        return Vote(self.name, "BLOCK" if vol > .025 else "ALLOW", min(1, vol*20), f"RMS return volatility={vol:.5f}")

class RiskAgent:
    name = "risk"
    def evaluate(self, s):
        drawdown = max(0, (500-s.equity)/500)
        action = "BLOCK" if s.cash < 10 or drawdown >= .10 else "ALLOW"
        return Vote(self.name, action, drawdown, f"Cash={s.cash:.2f}; drawdown from reference={drawdown:.1%}; 10% circuit breaker")
