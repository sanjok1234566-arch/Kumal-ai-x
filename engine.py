from dataclasses import asdict
from .agents.core import MarketState, Vote, TrendAgent, MomentumAgent, MeanReversionAgent, VolatilityAgent, RiskAgent

class PaperEngine:
    """Deterministic, synthetic research simulator. Never routes real orders."""
    def __init__(self, capital=500.0, fee_bps=10, slippage_bps=5):
        self.initial = float(capital); self.cash = float(capital); self.units = 0.0
        self.fee_bps = fee_bps; self.slippage_bps = slippage_bps
        self.prices = [100.0, 100.4, 100.1, 100.8, 101.0, 100.7]
        self.trades = []; self.stopped = False
        self.agents = [TrendAgent(), MomentumAgent(), MeanReversionAgent(), VolatilityAgent(), RiskAgent()]
    @property
    def price(self): return self.prices[-1]
    @property
    def equity(self): return self.cash + self.units*self.price
    def state(self):
        returns = [(b-a)/a for a,b in zip(self.prices, self.prices[1:])]
        return MarketState("DEMO", self.price, returns, self.cash, self.equity)
    def evaluate(self): return [a.evaluate(self.state()) for a in self.agents]
    def tick(self, next_price=None):
        if next_price is None: next_price = self.price * 1.001
        if next_price <= 0: raise ValueError("price must be positive")
        self.prices.append(float(next_price)); votes = self.evaluate()
        blocked = any(v.action == "BLOCK" for v in votes)
        buys = sum(v.action == "BUY" for v in votes)
        if not self.stopped and not blocked and buys >= 2 and self.cash >= 10:
            allocation = min(self.cash, self.equity * .05)
            fill = self.price * (1 + self.slippage_bps/10000)
            fee = allocation * self.fee_bps/10000
            units = max(0, (allocation-fee)/fill)
            self.cash -= allocation; self.units += units
            self.trades.append({"side":"BUY", "symbol":"DEMO", "notional":round(allocation,4), "fill":round(fill,6), "fee":round(fee,4), "votes":buys})
        return self.snapshot()
    def snapshot(self):
        return {"mode":"PAPER_ONLY", "initial_capital":self.initial, "cash":round(self.cash,4), "units":round(self.units,8), "price":round(self.price,6), "equity":round(self.equity,4), "stopped":self.stopped, "votes":[asdict(v) for v in self.evaluate()], "trades":self.trades[-100:]}
    def stop(self): self.stopped=True; return self.snapshot()
    def resume(self): self.stopped=False; return self.snapshot()
    def backtest(self, prices):
        if not prices or any(p <= 0 for p in prices): raise ValueError("provide positive prices")
        sim = PaperEngine(self.initial, self.fee_bps, self.slippage_bps)
        sim.prices = [float(prices[0])]
        for p in prices[1:]: sim.tick(float(p))
        return {"start_equity":self.initial, "end_equity":sim.equity, "return_pct":(sim.equity/self.initial-1)*100, "trades":len(sim.trades), "warning":"Historical simulation is not a forecast."}
