from __future__ import annotations


class PageHinkley:
    """Page-Hinkley untuk kenaikan galat, dalam bentuk bebas-skala.

    Deviasi dan ambang dinyatakan relatif terhadap rerata berjalan galat sejak reset,
    sehingga parameter yang sama berlaku untuk data bersimpangan NRMSE 0,01 maupun 0,2.
        m_t   = sum_i (e_i - mean_i - delta * mean_i)
        alarm : m_t - min(m) > lam * mean_t, setelah min_obs observasi
    """

    def __init__(self, delta: float = 0.05, lam: float = 1.0, min_obs: int = 2):
        self.delta, self.lam, self.min_obs = delta, lam, min_obs
        self.reset()

    def reset(self):
        self.n = 0
        self.mean = 0.0
        self.cum = 0.0
        self.cum_min = 0.0

    def update(self, x: float) -> bool:
        self.n += 1
        self.mean += (x - self.mean) / self.n
        self.cum += x - self.mean - self.delta * self.mean
        self.cum_min = min(self.cum_min, self.cum)
        return bool(self.n >= self.min_obs and self.mean > 0
                    and (self.cum - self.cum_min) > self.lam * self.mean)
