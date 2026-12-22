from pathlib import Path
import pandas as pd
import random
import re

DATA = Path(__file__).parent / "data"
LOTTERY_CONFIG = {
    "ロト7": {"min":1,"max":37,"pick":7},
    "ロト6": {"min":1,"max":43,"pick":6},
    "ミニロト": {"min":1,"max":31,"pick":5},
    "ビンゴ5": {"min":1,"max":40,"pick":8},
    "ナンバーズ3": {"min":0,"max":9,"pick":3,"digits":True},
    "ナンバーズ4": {"min":0,"max":9,"pick":4,"digits":True},
}

def load_draws():
    p = DATA / "draws.csv"
    return pd.read_csv(p) if p.exists() else pd.DataFrame(columns=["lottery_type","draw_no","draw_date","numbers","bonus_numbers"])

def load_shops(df=None):
    if df is not None: return df
    p = DATA / "shops.csv"
    return pd.read_csv(p) if p.exists() else pd.DataFrame(columns=["shop_name","prefecture","address","lottery_name","prize","draw_date","latitude","longitude","source_url"])

def parse_numbers(value):
    if pd.isna(value): return []
    if isinstance(value, (list,tuple)): return [int(x) for x in value]
    return [int(x) for x in re.findall(r"\d+", str(value))]

def normalize_draws(df):
    if df.empty: return pd.DataFrame(columns=["lottery_type","draw_no","draw_date","numbers","bonus_numbers","number_list"])
    out = df.copy()
    for col in ["lottery_type","draw_no","draw_date","numbers"]:
        if col not in out: out[col] = ""
    if "bonus_numbers" not in out: out["bonus_numbers"] = ""
    out["number_list"] = out["numbers"].apply(parse_numbers)
    if "draw_date" in out: out = out.sort_values("draw_date", na_position="first")
    return out

def frequency_table(df):
    counts = {}
    for nums in df.get("number_list", []):
        for n in nums: counts[n] = counts.get(n,0)+1
    return pd.DataFrame([{"number":k,"count":v} for k,v in sorted(counts.items())], columns=["number","count"])

def make_predictions(kind, count=10, history=None):
    cfg = LOTTERY_CONFIG[kind]
    pool = list(range(cfg["min"], cfg["max"]+1))
    weights = None
    if history is not None and not history.empty:
        hist = normalize_draws(history)
        freq = frequency_table(hist)
        f = dict(zip(freq.number, freq["count"]))
        # Add-one smoothing avoids zero probability; this is a playful weighting option, not predictive evidence.
        weights = [1 + f.get(n,0) for n in pool]
    results, seen = [], set()
    attempts = 0
    while len(results) < count and attempts < count*100:
        attempts += 1
        if cfg.get("digits"):
            nums = [random.choices(pool, weights=weights, k=1)[0] for _ in range(cfg["pick"])]
            if kind == "ナンバーズ3": key = tuple(nums)
            else: key = tuple(nums)
            display = nums
        else:
            display = sorted(random.sample(pool, cfg["pick"]))
            key = tuple(display)
        if key not in seen:
            seen.add(key); results.append(display)
    return results

def compare_prediction(prediction, winning):
    p, w = set(prediction), set(winning)
    return sorted(p & w)
