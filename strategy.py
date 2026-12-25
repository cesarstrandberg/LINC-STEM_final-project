import polars as pl

import evaluation as ev

DATE = ev.DATE


# Turns the csv into one close-price column per asset, the format evaluation.py wants
def load_prices(path: str) -> pl.DataFrame:
    bars = pl.read_csv(path, try_parse_dates=True)
    prices = bars.pivot(on="asset", index="date", values="close").rename({"date": DATE})
    return prices.with_columns(pl.col(DATE).cast(pl.Date)).sort(DATE)


def my_strategy(prices: pl.DataFrame, windows: tuple = (10, 20, 50, 100, 200), vol_span: int = 100) -> pl.DataFrame:
    assets = [c for c in prices.columns if c != DATE]

    # Signal: each window votes +1 (price above its average) or -1 (below), then take the average
    signals = {
        a: pl.mean_horizontal(
            [pl.when(pl.col(a) > pl.col(a).rolling_mean(w)).then(1.0).otherwise(-1.0) for w in windows]
        )
        for a in assets
    }

    # Divide by volatility so calm and wild assets carry similar risk
    vol = {a: pl.col(a).diff().ewm_std(span=vol_span, min_samples=20) for a in assets}

    positions = [(signals[a] / vol[a]).alias(a) for a in assets]

    return prices.select(DATE, *positions)


if __name__ == "__main__":
    train = load_prices("train.csv")
    val = load_prices("open_validation.csv")
    full = pl.concat([train, val])  # train gives the long windows enough history when 2023 starts
    val_start = val[DATE][0]

    train_positions = my_strategy(train)
    val_positions = my_strategy(full).filter(pl.col(DATE) >= val_start)

    for label, positions, prices in (("Train", train_positions, train), ("Open validation", val_positions, full)):
        print(f"{label}:")
        for name, value in ev.calc_key_figures(positions, prices).items():
            print(f" {name:15} {value:6.2f}")