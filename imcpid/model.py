"""Processo de primeira ordem com tempo morto (FOPDT).

    G(s) = K · e^(-θs) / (τs + 1)

Discretizado com segurador de ordem zero (exato para entrada constante em cada passo).
O tempo morto é um atraso puro na entrada, implementado com uma fila de amostras.
"""
from collections import deque
import math


class FOPDT:
    def __init__(self, K: float, tau: float, theta: float, dt: float, y0: float = 0.0):
        if tau <= 0 or theta < 0 or dt <= 0:
            raise ValueError("tau e dt devem ser positivos e theta não pode ser negativo")
        self.K, self.tau, self.theta, self.dt = K, tau, theta, dt
        self.a = math.exp(-dt / tau)            # polo discreto
        self.n_delay = int(round(theta / dt))   # atraso em amostras
        self.reset(y0)

    def reset(self, y0: float = 0.0):
        self.y = y0
        u0 = y0 / self.K if self.K else 0.0     # entrada de equilíbrio para y0
        self.queue = deque([u0] * self.n_delay)

    def step(self, u: float, d: float = 0.0) -> float:
        """Avança um passo. d é uma perturbação de carga somada à entrada do processo."""
        self.queue.append(u + d)
        u_delayed = self.queue.popleft() if self.n_delay > 0 else self.queue.pop()
        self.y = self.a * self.y + self.K * (1.0 - self.a) * u_delayed
        return self.y
