"""
pipeline_classes.py

Shared class definitions used by BOTH train_model.py and app.py.

Why this file exists:
joblib/pickle does not save the actual class code inside the .joblib file —
it only saves a reference like "ILSIExtractor lives in module X". When you
load the file later (e.g. inside app.py), Python needs to import that exact
class from that exact module path, or you get:
    AttributeError: Can't get attribute 'ILSIExtractor' on <module '__main__'>

By defining ILSIExtractor here ONCE, and importing it from this file in both
train_model.py and app.py, the pickled object can always find its class.
"""

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

GEO_COLS = ['distance_epicenter', 'peak_ground_acceleration',
            'soil_liquefaction_index', 'seismic_wave_frequency']


class ILSIExtractor(BaseEstimator, TransformerMixin):
    """
    Stage 1 of the hybrid pipeline.

    Computes the Local Seismic Impact Index (ILSI): a distance-weighted
    average of (peak_ground_acceleration + soil_liquefaction_index) across
    the K nearest neighbors in geological feature space.

    UNSUPERVISED: fit() never receives or uses the target (damage_grade).
    It only learns the geometry of the geological feature space, then
    scores any point based on how seismically intense its neighborhood is.
    """

    def __init__(self, k=10):
        self.k = k

    def fit(self, X, y=None):
        geo = X[GEO_COLS].values
        self.scaler_ = StandardScaler().fit(geo)
        geo_scaled = self.scaler_.transform(geo)

        # Severity signal used for the index — physical fields ONLY.
        self.severity_ = (X['peak_ground_acceleration'].values
                           + X['soil_liquefaction_index'].values)

        self.nn_ = NearestNeighbors(n_neighbors=self.k).fit(geo_scaled)
        return self

    def transform(self, X):
        geo = X[GEO_COLS].values
        geo_scaled = self.scaler_.transform(geo)

        distances, indices = self.nn_.kneighbors(geo_scaled)
        weights = 1.0 / (distances + 1e-6)
        weights /= weights.sum(axis=1, keepdims=True)

        neighbor_severity = self.severity_[indices]
        ilsi = np.sum(neighbor_severity * weights, axis=1)
        return ilsi.reshape(-1, 1)

    def fit_transform(self, X, y=None):
        self.fit(X, y)
        return self.transform(X)