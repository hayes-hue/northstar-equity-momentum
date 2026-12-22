#!/usr/bin/env python3
"""Northstar conservative momentum bot for predicted.gg paper markets.
Cash-heavy by design: MPPM(gamma=10) punishes drawdown, so most equity stays
in cash, each position is capped, and a hard account drawdown stop halts new
entries. Orders carry mf1.<commit8>.<n> tags for repo-to-tape attribution.
API key comes from CT_API_KEY env only; never commit secrets.
"""
import json, os, time, urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["RACE_COMMIT8"]
ASSET_CLASS = os.environ.get("ASSET_CLASS", "crypto")
SYMBOLS = os.environ.get("TRADE_SYMBOLS", "BTC-USD,ETH-USD,SOL-USD").split(",")
MAX_POS_FRAC = float(os.environ.get("MAX_POSITION_FRAC", "0.05"))
MAX_DRAWDOWN = float(os.environ.get("MAX_DRAWDOWN", "0.015"))
STOP_LOSS = float(os.environ.get("STOP_LOSS", "0.008"))
POLL_SEC = int(os.environ.get("POLL_INTERVAL_SEC", "300"))

def call(path, body=None):
    req = urllib.request.Request(API + path,
        data=json.dumps(body).encode() if body else None,
        headers={"content-type": "application/json",
                 "Authorization": "Bearer " + KEY, "User-Agent": "Mozilla/5.0"},
        method="POST" if body else "GET")
    with urllib.request.urlopen(req) as r:
        return json.load(r)

class Bot:
    def __init__(self):
        self.seq = 0
        self.history = {s: [] for s in SYMBOLS}
        self.peak_equity = None
        self.entry_price = {}
    def signal(self, closes):
        if len(closes) < 12: return 0
        fast = sum(closes[-4:]) / 4
        slow = sum(closes[-12:]) / 12
        diff = (fast - slow) / slow
        return 1 if diff > 0.004 else (-1 if diff < -0.004 else 0)
    def order(self, symbol, side, notional=None, qty=None):
        self.seq += 1
        body = {"client_order_id": f"mf1.{COMMIT8}.{self.seq}", "symbol": symbol,
                "asset_class": ASSET_CLASS, "side": side, "type": "market",
                "time_in_force": "gtc"}
        if notional: body["notional"] = f"{notional:.2f}"
        if qty: body["qty"] = f"{qty:.6f}"
        return call("/v1/orders", body)
    def step(self, prices):
        account = call("/v1/account")
        equity = float(account["equity"])
        self.peak_equity = max(self.peak_equity or equity, equity)
        halted = equity < self.peak_equity * (1 - MAX_DRAWDOWN)
        positions = {p["symbol"]: p for p in call("/v1/positions").get("items", [])}
        for symbol in SYMBOLS:
            price = prices.get(symbol)
            if not price: continue
            hist = self.history[symbol]; hist.append(price); del hist[:-32]
            pos = positions.get(symbol, {})
            qty = float(pos.get("qty", 0) or 0)
            if qty > 0 and symbol in self.entry_price and price < self.entry_price[symbol] * (1 - STOP_LOSS):
                self.order(symbol, "sell", qty=qty); self.entry_price.pop(symbol, None); continue
            sig = self.signal(hist)
            target = equity * MAX_POS_FRAC if (sig > 0 and not halted) else 0.0
            delta = target - qty * price
            if abs(delta) < equity * 0.01: continue
            if delta > 0:
                self.order(symbol, "buy", notional=delta); self.entry_price[symbol] = price
            elif qty > 0:
                self.order(symbol, "sell", qty=min(qty, abs(delta) / price))

if __name__ == "__main__":
    print("Provide prices via your feed integration; see README.")
