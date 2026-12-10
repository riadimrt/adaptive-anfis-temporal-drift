from dataclasses import dataclass, asdict
from typing import List, Optional, Sequence


@dataclass
class ExperimentConfig:
    # --- data sintetik ---
    n_entities: int = 300
    n_periods: int = 12
    n_criteria: int = 5
    scenarios: List[str] = None
    repetitions: int = 3
    seed: int = 20260919
    # --- protokol rolling-origin ---
    warmup_periods: int = 3
    window_periods: int = 5
    top_k: int = 20
    # --- GA ---
    population_size: int = 24
    generations: int = 30
    crossover_rate: float = 0.8
    mutation_rate: float = 0.12
    ridge_lambda: float = 1e-3
    # --- v2: kebijakan adaptasi dan fitness (sesuai klaim naskah) ---
    # always_cold : GA dijalankan ulang tiap periode tanpa warm-start (perilaku v1)
    # always_warm : GA dijalankan ulang tiap periode dengan warm-start dari model sebelumnya
    # detector    : Ridge tiap periode; GA (warm-start) hanya bila Page-Hinkley memberi alarm
    adapt_policy: str = "detector"
    # legacy | error_only | error_rank | manuscript
    fitness_mode: str = "manuscript"
    fitness_weights: Sequence[float] = (0.40, 0.40, 0.10, 0.10)  # alpha, beta, gamma, delta
    warm_fraction: float = 0.5
    ph_delta: float = 0.05
    ph_lambda: float = 1.0
    ph_min_obs: int = 2
    saw_weights: Optional[Sequence[float]] = None  # None: bobot dasar simulasi / sama rata untuk data nyata
    # --- RecoveryTime ---
    recovery_tolerance: float = 0.10
    recovery_consecutive: int = 2

    def __post_init__(self):
        if self.scenarios is None:
            self.scenarios = ["stationary", "gradual_drift", "sudden_shift", "nonlinear_noise"]
        if self.adapt_policy not in ("always_cold", "always_warm", "detector"):
            raise ValueError("adapt_policy harus always_cold | always_warm | detector")
        if self.fitness_mode not in ("legacy", "error_only", "error_rank", "manuscript"):
            raise ValueError("fitness_mode tidak dikenal")

    def to_dict(self):
        d = asdict(self)
        d["fitness_weights"] = list(d["fitness_weights"])
        if d["saw_weights"] is not None:
            d["saw_weights"] = list(d["saw_weights"])
        return d
