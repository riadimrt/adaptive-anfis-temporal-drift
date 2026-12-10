from __future__ import annotations
from itertools import product
import time
import numpy as np
from scipy.stats import rankdata
from .metrics import ndcg_at_k

DEFAULT_WEIGHTS = np.array([0.30, 0.20, 0.20, 0.15, 0.15])
SIGMA_MIN, SIGMA_MAX = 0.03, 1.5


def val_split_size(n: int) -> int:
    """Jumlah baris validasi (20% terakhir dari jendela latih, urut waktu)."""
    return max(1, int(n * 0.20))


class SAWModel:
    name = "SAW"

    def __init__(self, weights=None, n_features=5):
        w = np.asarray(weights if weights is not None else (DEFAULT_WEIGHTS if n_features == 5 else np.ones(n_features)), float)
        self.weights = w / w.sum()

    def fit(self, X, y=None, **kw): return self
    def predict(self, X): return np.clip(np.asarray(X) @ self.weights, 0, 1)


class WPModel:
    name = "WP"

    def __init__(self, weights=None, n_features=5):
        w = np.asarray(weights if weights is not None else (DEFAULT_WEIGHTS if n_features == 5 else np.ones(n_features)), float)
        self.weights = w / w.sum()

    def fit(self, X, y=None, **kw): return self

    def predict(self, X):
        X = np.clip(np.asarray(X), 1e-6, 1.0)
        return np.clip(np.exp(np.log(X) @ self.weights), 0, 1)


class RidgeLinear:
    """Baseline linier adaptif: regresi ridge pada jendela terbaru."""
    name = "Ridge-Linear (adaptive)"

    def __init__(self, ridge_lambda=1e-3):
        self.ridge_lambda = ridge_lambda
        self.coef_ = None

    def fit(self, X, y, **kw):
        A = np.column_stack([np.ones(len(X)), np.asarray(X)])
        self.coef_ = np.linalg.solve(A.T @ A + self.ridge_lambda * np.eye(A.shape[1]), A.T @ np.asarray(y))
        return self

    def predict(self, X):
        A = np.column_stack([np.ones(len(X)), np.asarray(X)])
        return np.clip(A @ self.coef_, 0, 1)


class ANFISCore:
    """Sugeno orde-1, partisi grid penuh. Konsekuen: ridge least squares."""

    def __init__(self, n_features=5, mfs=2, ridge_lambda=1e-3):
        self.n_features, self.mfs, self.ridge_lambda = n_features, mfs, ridge_lambda
        self.rules = np.array(list(product(range(mfs), repeat=n_features)), dtype=int)
        self.n_rules = len(self.rules)
        self.genome_dim = n_features * mfs * 2
        self.genes_ = None
        self.consequents_ = None

    def _decode(self, genes):
        g = np.asarray(genes).reshape(self.n_features, self.mfs, 2)
        centers = 1 / (1 + np.exp(-g[:, :, 0]))
        sigmas = np.clip(np.exp(g[:, :, 1]), SIGMA_MIN, SIGMA_MAX)
        return centers, sigmas

    def _membership(self, X, genes):
        centers, sigmas = self._decode(genes)
        # mu: (n, J, M)
        mu = np.exp(-0.5 * ((X[:, :, None] - centers[None]) / sigmas[None]) ** 2)
        fire = np.prod(mu[:, np.arange(self.n_features)[None, :], self.rules], axis=2)  # (n, R)
        return fire / (fire.sum(axis=1, keepdims=True) + 1e-10)

    def _design(self, X, genes):
        nf = self._membership(X, genes)
        aug = np.column_stack([np.ones(len(X)), X])
        return (nf[:, :, None] * aug[:, None, :]).reshape(len(X), -1)

    def fit_consequents(self, X, y, genes):
        A = self._design(np.asarray(X), genes)
        reg = self.ridge_lambda * np.eye(A.shape[1])
        self.consequents_ = np.linalg.solve(A.T @ A + reg, A.T @ np.asarray(y))
        self.genes_ = np.asarray(genes).copy()
        return self

    def predict(self, X):
        if self.genes_ is None or self.consequents_ is None:
            raise RuntimeError("Model belum dilatih")
        return self._design(np.asarray(X), self.genes_) @ self.consequents_


class StandardANFIS:
    """ANFIS dengan MF Gaussian berinisialisasi kuantil (tanpa GA)."""
    name = "ANFIS-standard"

    def __init__(self, n_features=5, ridge_lambda=1e-3):
        self.n_features = n_features
        self.core = ANFISCore(n_features=n_features, mfs=2, ridge_lambda=ridge_lambda)

    def fit(self, X, y=None, **kw):
        X = np.asarray(X); y = np.asarray(y)
        J = self.n_features
        centers = np.zeros((J, 2)); sigmas = np.zeros((J, 2))
        for j in range(J):
            centers[j] = np.quantile(X[:, j], [0.25, 0.75])
            sigmas[j] = max(np.std(X[:, j]) * 0.8, 0.08)
        centers = np.clip(centers, 0.02, 0.98)  # v2: hindari log(0) pada fitur yang bernilai 0 massal
        genes = np.zeros(self.core.genome_dim)
        genes.reshape(J, 2, 2)[:, :, 0] = np.log(centers / (1 - centers))
        genes.reshape(J, 2, 2)[:, :, 1] = np.log(sigmas)
        self.core.fit_consequents(X, y, genes)
        return self

    def predict(self, X): return np.clip(self.core.predict(X), 0, 1)


def resolve_weights(mode, weights):
    if mode == "legacy":
        return None
    if mode == "error_only":
        return (1.0, 0.0, 0.0, 0.0)
    if mode == "error_rank":
        return (0.5, 0.5, 0.0, 0.0)
    return tuple(float(w) for w in weights)


class GAANFIS:
    """GA untuk parameter antecedent (pusat via sigmoid, lebar via exp).

    Fitness (mode 'manuscript') = a*NRMSE + b*(1-NDCG@k) + g*CP + d*IP
      CP = rerata(SIGMA_MIN / sigma)  : penalti partisi sempit (struktur aturan tetap)
      IP = (1 - Spearman(prediksi baru, prediksi model sebelumnya pada data validasi)) / 2
    Mode 'legacy' mereproduksi v1: 0.60*NRMSE + 0.40*(1-NDCG) + 0.001*rerata sigma.
    """
    name = "GA-ANFIS"

    def __init__(self, n_features=5, population_size=24, generations=30, crossover_rate=0.8,
                 mutation_rate=0.12, ridge_lambda=1e-3, seed=1, fitness_mode="manuscript",
                 fitness_weights=(0.40, 0.40, 0.10, 0.10), warm_fraction=0.5):
        self.n_features = n_features
        self.core = ANFISCore(n_features=n_features, mfs=2, ridge_lambda=ridge_lambda)
        self.population_size, self.generations = population_size, generations
        self.crossover_rate, self.mutation_rate, self.seed = crossover_rate, mutation_rate, seed
        self.fitness_mode = fitness_mode
        self.weights = resolve_weights(fitness_mode, fitness_weights)
        self.warm_fraction = warm_fraction
        self.best_fitness_ = None
        self.best_genes_ = None
        self.history_ = []
        self.fit_seconds_ = None

    def _initial_population(self, rng, init_genes=None):
        J = self.n_features
        pop = rng.normal(0, 1, size=(self.population_size, self.core.genome_dim))
        base = np.log(np.array([[0.15, 0.85]] * J) / (1 - np.array([[0.15, 0.85]] * J)))
        for p in range(self.population_size):
            g = pop[p].reshape(J, 2, 2)
            g[:, :, 0] = base + rng.normal(0, 0.35, (J, 2))
            g[:, :, 1] = np.log(0.10) + rng.normal(0, 0.25, (J, 2))
        if init_genes is not None:
            n_warm = max(1, int(round(self.warm_fraction * self.population_size)))
            pop[0] = np.asarray(init_genes)
            for p in range(1, n_warm):
                pop[p] = np.asarray(init_genes) + rng.normal(0, 0.10, self.core.genome_dim)
        return pop

    def _fitness(self, genes, X_fit, y_fit, X_val, y_val, top_k, prev_val_pred):
        try:
            core = ANFISCore(n_features=self.n_features, mfs=2, ridge_lambda=self.core.ridge_lambda)
            core.fit_consequents(X_fit, y_fit, genes)
            pred = np.clip(core.predict(X_val), 0, 1)
            nrmse = np.sqrt(np.mean((pred - y_val) ** 2)) / max(np.ptp(y_val), 1e-8)
            ndcg_loss = 1.0 - ndcg_at_k(y_val, pred, top_k)
            _, sigmas = core._decode(genes)
            if self.weights is None:  # legacy v1
                return float(0.60 * nrmse + 0.40 * ndcg_loss + 0.001 * np.mean(sigmas))
            a, b, g, d = self.weights
            cp = float(np.mean(SIGMA_MIN / sigmas)) if g else 0.0
            ip = 0.0
            if d and prev_val_pred is not None:
                ra, rb = rankdata(pred), rankdata(prev_val_pred)
                rho = 0.0 if (ra.std() == 0 or rb.std() == 0) else float(np.corrcoef(ra, rb)[0, 1])
                ip = (1.0 - rho) / 2.0
            return float(a * nrmse + b * ndcg_loss + g * cp + d * ip)
        except np.linalg.LinAlgError:
            return 1e9

    def fit(self, X, y, top_k=20, init_genes=None, prev_val_pred=None, **kw):
        start = time.perf_counter()
        X, y = np.asarray(X), np.asarray(y)
        rng = np.random.default_rng(self.seed)
        val_n = val_split_size(len(X))
        split = max(1, len(X) - val_n)
        X_fit, y_fit, X_val, y_val = X[:split], y[:split], X[split:], y[split:]
        if prev_val_pred is not None and len(prev_val_pred) != len(X_val):
            raise ValueError("prev_val_pred harus sepanjang baris validasi")
        pop = self._initial_population(rng, init_genes)
        best, best_score = None, 1e9
        self.history_ = []
        for _ in range(self.generations):
            scores = np.array([self._fitness(g, X_fit, y_fit, X_val, y_val, top_k, prev_val_pred) for g in pop])
            order = np.argsort(scores)
            pop, scores = pop[order], scores[order]
            if scores[0] < best_score:
                best_score, best = float(scores[0]), pop[0].copy()
            self.history_.append(best_score)
            next_pop = [pop[0].copy(), pop[1].copy()]
            while len(next_pop) < self.population_size:
                def tournament():
                    idx = rng.integers(0, self.population_size, size=3)
                    return pop[idx[np.argmin(scores[idx])]].copy()
                p1, p2 = tournament(), tournament()
                child = p1.copy()
                if rng.random() < self.crossover_rate:
                    mask = rng.random(self.core.genome_dim) < 0.5
                    child[mask] = p2[mask]
                mut = rng.random(self.core.genome_dim) < self.mutation_rate
                child[mut] += rng.normal(0, 0.20, size=mut.sum())
                next_pop.append(child)
            pop = np.asarray(next_pop)
        self.core.fit_consequents(X, y, best)
        self.best_genes_, self.best_fitness_ = best, best_score
        self.fit_seconds_ = time.perf_counter() - start
        return self

    def refit_consequents(self, X, y):
        """Pembaruan Ridge saja dengan antecedent yang sudah ada."""
        self.core.fit_consequents(X, y, self.best_genes_)
        return self

    def predict(self, X): return np.clip(self.core.predict(X), 0, 1)
