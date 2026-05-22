# quickbench

**Microbenchmark any shell command, show stats.** Single-file Python, zero dependencies. Measures wall-clock time with mean, median, min, max, standard deviation, and percentile breakdowns.

## Install

```bash
curl -O https://raw.githubusercontent.com/milishiajay/quickbench/main/quickbench.py
chmod +x quickbench.py
sudo mv quickbench.py /usr/local/bin/quickbench
```

Or clone and run directly:

```bash
git clone https://github.com/milishiajay/quickbench.git
cd quickbench
python3 quickbench.py --help
```

## Quick Start

```bash
# Benchmark a command 10 times (default)
quickbench curl -s https://example.com

# 50 runs with 3 warmup runs
quickbench --runs 50 --warmup 3 python3 -c "sum(range(10000))"

# Output as JSON
quickbench --json sleep 0.1
```

## Pro Upgrade — $3-5 one-time

Unlock compare mode (side-by-side benchmarking), p50/p90/p95/p99 percentiles, CSV export, memory usage tracking, statistical significance testing, and warm-cache vs cold-cache comparison.

Send $3-5 to one of these addresses, then email the transaction hash to `pro@quickbench.dev`:

- **ETH / Arbitrum:** `0xCCB45f967133BfA2a15300dFB9f11b838c717Aa7`
- **SOL:** `5au1npXjnAJzAaUZPJjocmguvKfeQAqZDcj1L2uW8b1a`

Include your wallet address for license key generation.

Run `quickbench --pro` anytime to see these addresses.

## Requirements

- Python 3.8+
- No pip dependencies (stdlib only)
