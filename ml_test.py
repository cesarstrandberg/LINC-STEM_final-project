
import polars as pl
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import evaluation as ev
from strategy import DATE, load_prices

WINDOWS = (10, 20, 50, 100, 200)
VOL_SPAN = 100
HORIZON = 5  # days ahead the models try to predict
FEATURES = [f"w{w}" for w in WINDOWS]


def features_and_target(prices: pl.DataFrame, a: str) -> pl.DataFrame:
    """Predictors (the 5 trend signals), target (future move) and vol for one asset."""
    vol = pl.col(a).diff().ewm_std(span=VOL_SPAN, min_samples=20)
    signals = [
        pl.when(pl.col(a) > pl.col(a).rolling_mean(w)).then(1.0).otherwise(-1.0).alias(f"w{w}")
        for w in WINDOWS
    ]
    # shift(-n) looks into the future: only OK for the target we train on, never for positions
    future_move = pl.col(a).shift(-2 - HORIZON) - pl.col(a).shift(-2)
    return prices.select(DATE, *signals, (future_move / vol).alias("target"), vol.alias("vol"))


def stacked_data(prices: pl.DataFrame) -> pl.DataFrame:
    """All 15 assets stacked into one table, without the warm-up rows and rows missing a target."""
    assets = [c for c in prices.columns if c != DATE]
    return pl.concat([features_and_target(prices, a)[max(WINDOWS):] for a in assets]).drop_nulls()


def ml_strategy(prices: pl.DataFrame, model) -> pl.DataFrame:
    """Same as my_strategy, but the model decides how much each window counts."""
    assets = [c for c in prices.columns if c != DATE]
    positions = {}
    for a in assets:
        data = features_and_target(prices, a)
        prediction = model.predict(data.select(FEATURES).to_numpy())
        positions[a] = prediction / data["vol"].to_numpy()
    return prices.select(DATE).with_columns(
        [pl.Series(a, positions[a]).fill_nan(None) for a in assets]
    )


if __name__ == "__main__":
    train = load_prices("train.csv")
    val = load_prices("open_validation.csv")
    full = pl.concat([train, val])
    val_start = val[DATE][0]

    train_data = stacked_data(train)
    val_data = stacked_data(full).filter(pl.col(DATE) >= val_start)

    X_train = train_data.select(FEATURES).to_numpy()
    y_train = train_data["target"].to_numpy()
    X_val = val_data.select(FEATURES).to_numpy()
    y_val = val_data["target"].to_numpy()

    lr = LinearRegression(fit_intercept=False)
    lr.fit(X_train, y_train)  # learns ONLY from train

    y_pred_train = lr.predict(X_train)
    y_pred_val = lr.predict(X_val)

    # R2: how well the model predicts the future move (1 = perfect, 0 = no better than guessing the mean)
    r2_train = r2_score(y_train, y_pred_train)
    r2_val = r2_score(y_val, y_pred_val)

    # Sharpe: turn the predictions into positions and score them with evaluation.py, like strategy.py does
    train_positions = ml_strategy(train, lr)
    val_positions = ml_strategy(full, lr).filter(pl.col(DATE) >= val_start)
    sharpe_train = ev.calc_key_figures(train_positions, train)["sharpe"]
    sharpe_val = ev.calc_key_figures(val_positions, full)["sharpe"]

    print(f"R2 train: {r2_train:.4f}, R2 val: {r2_val:.4f}")
    print(f"Sharpe train: {sharpe_train:.2f}, Sharpe val: {sharpe_val:.2f}")
