import pandas as pd


class SHAPExplainer:
    """SHAP katkılarını LightGBM'in kendi TreeSHAP hesabıyla üretir."""

    def __init__(self, booster):
        self.booster = booster

    def explain(self, X: pd.DataFrame, top_k: int = 5):

        # Son sütun taban değerdir, özelliklere ait değildir.
        values = self.booster.predict(X, pred_contrib=True)[0][:-1]

        pairs = sorted(
            zip(X.columns, values),
            key=lambda x: abs(x[1]),
            reverse=True
        )

        return [
            f"{feat}: impact {round(float(val), 4)}"
            for feat, val in pairs[:top_k]
        ]
