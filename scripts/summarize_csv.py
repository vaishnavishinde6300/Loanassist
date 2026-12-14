import numpy as np, pandas as pd

rng = np.random.default_rng(2)
df = pd.DataFrame({
    "provider": ["groq"] * 15 + ["ollama"] * 15,
    "latency_s": np.r_[rng.gamma(4,0.12,15), rng.gamma(6, 0.9, 15)].round(2),
    "completion_tokens": np.r_[rng.integers(50, 120, 15), rng.integers(60, 160, 15)],
})

df["tok_per_s"] = df["completion_tokens"] / df["latency_s"]

summary = df.groupby("provider").agg(
    p50_s=("latency_s", "median"),
    p95_s=("latency_s", lambda s: s.quantile(0.95)),
    mean_tokens=("completion_tokens", "mean"),
    tok_per_s=("tok_per_s", "median"),
).round(2)

print(summary)

# when does self-hosting beat paying per token?
in_price, out_price = 0.50, 1.50
tokens_in, tokens_out = 400, 150
api_per_request = tokens_in / 1e6 * in_price + tokens_out / 1e6 * out_price

gpu_per_hour, ops_per_month = 1.20, 1500 # one always-on GPU + engineer time share
self_host_month = gpu_per_hour * 24 * 30 + ops_per_month

break_even = self_host_month / api_per_request
print(f"API: ${api_per_request * 1000:.3f} per 1,000 requests")
print(f"Self-host fixed cost: ${self_host_month:,.0f}/month")
print(f"Break-even: {break_even:,.0f} requests/month (~{break_even / 30:,.0f} per day)")
