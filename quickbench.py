#!/usr/bin/env python3
"""
quickbench — microbenchmark any shell command, show stats.

Usage:
  quickbench <command> [args...]          Run a command N times, show stats
  quickbench --runs 50 <command>          Custom run count (default: 10)
  quickbench --warmup 3 <command>         Warmup runs before benchmarking
  quickbench --json <command>             Output results as JSON
  quickbench --compare <cmd_a> -- <cmd_b> Compare two commands (Pro only)
  quickbench --pro                        Show pro upgrade wallet addresses
  quickbench --version                    Show version
  quickbench --help                       Show this help
"""

import argparse
import json
import os
import subprocess
import sys
import time

VERSION = "1.0.0"

PRO_WALLETS = {
    "ETH/Arbitrum": "0xCCB45f967133BfA2a15300dFB9f11b838c717Aa7",
    "SOL":          "5au1npXjnAJzAaUZPJjocmguvKfeQAqZDcj1L2uW8b1a",
}

PRO_PRICE = "$3-5 one-time"

RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
GREEN = "\033[92m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"


def show_pro():
    """Display pro upgrade information and wallet addresses."""
    print(f"{BOLD}{CYAN}╔══════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{CYAN}║      quickbench Pro Upgrade              ║{RESET}")
    print(f"{BOLD}{CYAN}╚══════════════════════════════════════════╝{RESET}")
    print()
    print(f"  {BOLD}Price:{RESET} {PRO_PRICE}")
    print()
    print(f"  {BOLD}Pro Features:{RESET}")
    print(f"  {GREEN}✦{RESET} Compare mode — benchmark two commands side-by-side")
    print(f"  {GREEN}✦{RESET} Percentile breakdowns (p50, p90, p95, p99)")
    print(f"  {GREEN}✦{RESET} CSV export for spreadsheet analysis")
    print(f"  {GREEN}✦{RESET} Memory usage tracking (peak RSS)")
    print(f"  {GREEN}✦{RESET} Statistical significance testing between runs")
    print(f"  {GREEN}✦{RESET} Warm-cache vs cold-cache comparison")
    print()
    print(f"  {BOLD}To upgrade, send {PRO_PRICE} to:{RESET}")
    print()
    for chain, addr in PRO_WALLETS.items():
        print(f"  {YELLOW}{chain:>14}{RESET}: {addr}")
    print()
    print(f"  {DIM}After payment, email tx hash to pro@quickbench.dev{RESET}")
    print(f"  {DIM}Include your ETH/SOL address for license key generation.{RESET}")
    print()


def format_time(seconds: float) -> str:
    """Format seconds in appropriate unit."""
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.1f} µs"
    elif seconds < 1:
        return f"{seconds * 1000:.1f} ms"
    else:
        return f"{seconds:.3f} s"


def run_benchmark(command: list, runs: int, warmup: int) -> dict:
    """Run a command multiple times and collect timing stats."""
    if warmup > 0:
        print(f"{DIM}Warming up ({warmup} runs)...{RESET}")
        for i in range(warmup):
            try:
                subprocess.run(command, capture_output=True, timeout=300)
            except (subprocess.TimeoutExpired, OSError):
                pass

    times = []
    failures = 0

    print(f"{DIM}Benchmarking ({runs} runs)...{RESET}")
    for i in range(runs):
        start = time.perf_counter()
        try:
            result = subprocess.run(command, capture_output=True, timeout=300)
            elapsed = time.perf_counter() - start
            if result.returncode == 0:
                times.append(elapsed)
            else:
                failures += 1
                print(f"{YELLOW}  Run {i+1}: non-zero exit ({result.returncode}){RESET}")
        except subprocess.TimeoutExpired:
            elapsed = time.perf_counter() - start
            failures += 1
            print(f"{YELLOW}  Run {i+1}: timed out after {elapsed:.1f}s{RESET}")
        except OSError as e:
            failures += 1
            print(f"{YELLOW}  Run {i+1}: error ({e}){RESET}")
        if (i + 1) % 10 == 0:
            print(f"\r{DIM}  {i+1}/{runs}...{RESET}", end="", flush=True)
    print()

    if not times:
        return {"error": "All runs failed", "failures": failures, "runs": runs}

    times.sort()
    total = sum(times)
    count = len(times)
    mean = total / count

    # Standard deviation
    variance = sum((t - mean) ** 2 for t in times) / count
    stddev = variance ** 0.5

    return {
        "runs": runs,
        "successful": count,
        "failures": failures,
        "total": total,
        "mean": mean,
        "stddev": stddev,
        "min": times[0],
        "max": times[-1],
        "median": times[count // 2],
        "p75": times[int(count * 0.75)],
        "p90": times[int(count * 0.90)],
        "p95": times[int(count * 0.95)],
        "all_times": times,
    }


def print_results(stats: dict, command_str: str):
    """Print formatted benchmark results."""
    if "error" in stats:
        print(f"{RED}Error: {stats['error']}{RESET}")
        return

    suc = stats["successful"]
    tot = stats["runs"]

    print(f"\n{BOLD}{CYAN}═══ Benchmark Results ═══{RESET}\n")
    print(f"  {BOLD}Command:{RESET} {command_str}")
    print(f"  {BOLD}Runs:{RESET} {suc}/{tot} successful ({stats['failures']} failed)")
    print()
    print(f"  {CYAN}{'Metric':<12} {'Time':>12}{RESET}")
    print(f"  {DIM}{'─'*24}{RESET}")
    print(f"  {'Mean':<12} {format_time(stats['mean']):>12}")
    print(f"  {'Median':<12} {format_time(stats['median']):>12}")
    print(f"  {'Min':<12} {format_time(stats['min']):>12}")
    print(f"  {'Max':<12} {format_time(stats['max']):>12}")
    print(f"  {'StdDev':<12} {format_time(stats['stddev']):>12}")
    print(f"  {'p75':<12} {format_time(stats['p75']):>12}")
    print(f"  {'p90':<12} {format_time(stats['p90']):>12}")
    print(f"  {'p95':<12} {format_time(stats['p95']):>12}")
    print()
    print(f"  {BOLD}Total:{RESET} {format_time(stats['total'])} ({suc} runs)")
    print()

    if stats["failures"] > 0:
        print(f"  {YELLOW}⚠ {stats['failures']} runs failed and were excluded{RESET}")
        print()


def pro_compare(cmd_a, cmd_b, runs, warmup):
    """Pro feature: compare two commands. Not available in free version."""
    print(f"{RED}{BOLD}Pro feature not available in free version.{RESET}")
    print(f"{DIM}The '--compare' mode requires quickbench Pro.{RESET}")
    print()
    show_pro()
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="quickbench — microbenchmark any shell command, show stats",
        add_help=False,
    )
    parser.add_argument("command", nargs="*", default=None,
                        help="Command to benchmark (use -- to separate compare commands)")
    parser.add_argument("--runs", type=int, default=10,
                        help="Number of runs (default: 10)")
    parser.add_argument("--warmup", type=int, default=0,
                        help="Number of warmup runs (default: 0)")
    parser.add_argument("--json", action="store_true",
                        help="Output results as JSON")
    parser.add_argument("--compare", action="store_true",
                        help="Compare two commands (use -- to separate)")
    parser.add_argument("--pro", action="store_true",
                        help="Show pro upgrade information")
    parser.add_argument("--version", action="store_true",
                        help="Show version")
    parser.add_argument("--help", action="store_true",
                        help="Show help")

    args = parser.parse_args()

    if args.help:
        print(__doc__)
        sys.exit(0)

    if args.version:
        print(f"quickbench v{VERSION}")
        sys.exit(0)

    if args.pro:
        show_pro()
        sys.exit(0)

    if not args.command:
        print(__doc__)
        sys.exit(0)

    if args.compare:
        pro_compare(None, None, args.runs, args.warmup)
        return

    command = args.command
    command_str = " ".join(command)

    print(f"{BOLD}quickbench v{VERSION}{RESET}\n")
    stats = run_benchmark(command, args.runs, args.warmup)

    if args.json:
        # Remove all_times from JSON output to keep it clean
        output = {k: v for k, v in stats.items() if k != "all_times"}
        print(json.dumps(output, indent=2))
    else:
        print_results(stats, command_str)


if __name__ == "__main__":
    main()
