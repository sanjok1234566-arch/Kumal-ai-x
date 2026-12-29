from app.engine import PaperEngine

def test_starts_with_500_euros():
    e=PaperEngine(); assert e.snapshot()["cash"] == 500

def test_risk_stop_blocks_execution():
    e=PaperEngine(); e.stop(); before=e.cash
    e.tick(105)
    assert e.cash == before

def test_invalid_price_rejected():
    e=PaperEngine()
    try: e.tick(0)
    except ValueError: pass
    else: assert False, "expected ValueError"

def test_backtest_reports_warning():
    result=PaperEngine().backtest([100,101,99,102,103,104])
    assert "warning" in result and result["trades"] >= 0
