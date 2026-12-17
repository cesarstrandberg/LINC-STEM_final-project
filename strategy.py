"""Algo trading hackathon: strategy skeleton.

Put this file in the same folder as evaluation.py, train.csv and open_validation.csv, then run:

    pip install polars numpy matplotlib
    python strategy.py
"""

import polars as pl

import evaluation as ev

DATE = ev.DATE  # "AsOfDate"


def load_prices(path: str) -> pl.DataFrame:
    """Reads a long csv (date, asset, open, high, low, close, volume) and returns
    the format evaluation.py wants: AsOfDate + one close-price column per asset."""
    bars = pl.read_csv(path, try_parse_dates=True)
    prices = bars.pivot(on="asset", index="date", values="close").rename({"date": DATE})
    return prices.with_columns(pl.col(DATE).cast(pl.Date)).sort(DATE)


def my_strategy(prices: pl.DataFrame, windows: tuple = (10, 20, 50, 100, 200), vol_span: int = 100 ) -> pl.DataFrame:
    """Returns positions: AsOfDate + one column per asset, the number of units to hold each day.

    A position dated day t is traded on the close of day t+2, so only use data up to day t
    (rolling windows and shift(+n) are fine, shift(-n) looks into the future).
    """
    assets = [c for c in prices.columns if c != DATE]
    # TODO: compute your signals from prices
    signals = {
        a: pl.mean_horizontal(
            [pl.when(pl.col(a) > pl.col(a).rolling_mean(w)).then(1.0).otherwise(-1.0) for w in windows]
        )
        for a in assets
    }

    vol = {a: pl.col(a).diff().ewm_std(span=vol_span, min_samples=20) for a in assets}

    positions = [(signals[a] / vol[a]).alias(a) for a in assets]

    return prices.select(DATE, *positions)
    

if __name__ == "__main__":
   train = load_prices("train.csv")
   val = load_prices("open_validation.csv")
   full = pl.concat([train, val])
   val_start = val[DATE][0]

   train_positions = my_strategy(train)
   val_positions = my_strategy(full).filter(pl.col(DATE) >= val_start)

   for label, positions, prices in (("Train", train_positions, train), ("Open validation", val_positions, full)):
       print(f"{label}:")
       for name, value in ev.calc_key_figures(positions, prices).items():
            print(f" {name:15} {value:6.2f}")