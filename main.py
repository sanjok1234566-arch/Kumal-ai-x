from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .engine import PaperEngine

app = FastAPI(title="KUMAL AI X Research API", version="1.0.0", description="Paper-only multi-agent research simulator; no exchange execution.")
engine = PaperEngine(500)
class TickRequest(BaseModel): price: float | None = Field(default=None, gt=0)
class BacktestRequest(BaseModel): prices: list[float] = Field(min_length=2, max_length=10000)
@app.get("/health")
def health(): return {"status":"ok", "mode":"PAPER_ONLY"}
@app.get("/portfolio")
def portfolio(): return engine.snapshot()
@app.get("/agents")
def agents(): return {"votes":engine.snapshot()["votes"], "description":"Explainable rule-based agents; not trained AI."}
@app.post("/tick")
def tick(req: TickRequest):
    try: return engine.tick(req.price)
    except ValueError as e: raise HTTPException(400, str(e))
@app.post("/stop")
def stop(): return engine.stop()
@app.post("/resume")
def resume(): return engine.resume()
@app.get("/trades")
def trades(): return {"trades":engine.trades}
@app.post("/backtest")
def backtest(req: BacktestRequest):
    try: return engine.backtest(req.prices)
    except ValueError as e: raise HTTPException(400, str(e))
