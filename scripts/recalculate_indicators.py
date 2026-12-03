"""Reproduce this research run's indicators from a saved OHLCV snapshot."""
import argparse
import json
from datetime import date
from pathlib import Path


def calculate(snapshot):
    rows = snapshot['rows']
    cutoff = date.fromisoformat(snapshot['cutoff'])
    dates = [date.fromisoformat(row['date']) for row in rows]
    if len(rows) < 120 or dates != sorted(set(dates)) or dates[-1] > cutoff:
        raise ValueError('Need >=120 sorted unique daily rows, all at/before cutoff')
    closes = [row['close'] for row in rows]

    def ema(values, period):
        result = [values[0]]  # Explicit seed: first available close / MACD value.
        for value in values[1:]:
            result.append(result[-1] + 2 / (period + 1) * (value - result[-1]))
        return result

    fast, slow = ema(closes, 12), ema(closes, 26)
    macd = [a - b for a, b in zip(fast, slow)]
    signal = ema(macd, 9)
    changes = [b - a for a, b in zip(closes, closes[1:])]
    gains, losses = [max(d, 0) for d in changes], [max(-d, 0) for d in changes]
    gain, loss = sum(gains[:14]) / 14, sum(losses[:14]) / 14
    for g, l in zip(gains[14:], losses[14:]):
        gain, loss = (gain * 13 + g) / 14, (loss * 13 + l) / 14
    rsi = 100 - 100 / (1 + gain / loss) if loss else (100 if gain else 50)
    return {'rows': len(rows), 'last': rows[-1],
            'ma': {str(n): sum(closes[-n:]) / n for n in [5, 20, 60, 120]},
            'rsi14': rsi, 'macd': macd[-1], 'signal': signal[-1],
            'histogram': macd[-1] - signal[-1]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    args = parser.parse_args()
    print(json.dumps(calculate(json.loads(args.snapshot.read_text())), indent=2))
