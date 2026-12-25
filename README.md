# stats

Statistics for Foundation programs: descriptions of samples, tests and the distributions behind them.

- `New` and `Of` make a `Sample`. `Mean`, `Median`, `Quantile`, `Variance`, `Deviation`, `Min`, `Max`,
  `Skewness`, `Kurtosis`, `GeometricMean`, `HarmonicMean`, `MedianDistance` and `Histogram` describe it.
- `Covariance`, `Correlation`, `RankCorrelation` and `Line` compare pairs of numbers.
- `NewRunning` summarises a stream without keeping its numbers. `Merge` joins two such summaries.
- `MeanRange` tells how sure a mean is. `TestMean`, `TestSame`, `TestPairs` and `TestCounts` tell how
  likely a difference is by luck alone.
- `NormalBelow`, `StudentBelow`, `ChiBelow`, `FisherBelow`, `BinomialUpTo` and `PoissonUpTo` are the
  distributions. `NormalAt` and `StudentAt` turn two of them around.

Sums keep what rounding would lose. What the numbers cannot tell, such as the mean of none, is not a
number.

## Use

```
dependency stats ^0.1.0 registry foundation
dependency reals ^0.1.5 registry foundation
```

```foundation
import reals
import stats

fn report(times stats.Sample) String {
    const order = times.Sorted()
    "median " + reals.Fixed(order.QuantileOfSorted(0.5), 1) + " ms, 99 % " +
        reals.Fixed(order.QuantileOfSorted(0.99), 1) + " ms"
}

fn isFaster(before stats.Sample, after stats.Sample) bool {
    after.Mean() < before.Mean() && after.TestSame(before).Chance < 0.05
}
```

The tests compare with exact fractions and with distributions of 60 digits, which `gen/main.py`
computes from their series.

## License

MIT OR Apache-2.0.
