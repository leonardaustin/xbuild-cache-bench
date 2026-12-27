import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from scipy.signal import periodogram
from sklearn.ensemble import RandomForestRegressor
from statsmodels.tsa.stattools import acf

app = FastAPI()
revision = "base"


class Series(BaseModel):
    samples: list[float] = Field(min_length=64)


@app.post("/analyse")
def analyse(series: Series):
    values = pd.Series(series.samples, dtype="float64[pyarrow]")
    freq, power = periodogram(values.to_numpy())
    lags = pd.concat([values.shift(i) for i in range(1, 9)], axis=1)
    model = RandomForestRegressor(n_estimators=160, max_depth=8, random_state=42)
    train = lags.iloc[8:].to_numpy(dtype=float)
    target = values.iloc[8:].to_numpy()
    model.fit(train, target)
    return {
        "revision": revision,
        "frequency": float(freq[np.argmax(power)]),
        "lag_one": float(acf(target, nlags=1)[1]),
        "score": model.score(train, target),
    }

# PR baseline
