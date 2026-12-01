"""Regras de sintonia para FOPDT, na forma ideal (ISA) do PID:

    u = Kc · [ e + (1/Ti)∫e dt + Td · de/dt ]
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Tuning:
    Kc: float
    Ti: float
    Td: float
    nome: str = ""

    def __str__(self):
        return f"{self.nome}: Kc={self.Kc:.3f}  Ti={self.Ti:.2f} s  Td={self.Td:.2f} s"


def imc_pid(K: float, tau: float, theta: float, lam: float) -> Tuning:
    """IMC-PID de Rivera, Morari e Skogestad (1986), com aproximação de Padé de 1ª ordem
    para o tempo morto. lam (λ) é a constante de tempo desejada em malha fechada:
    é o único parâmetro de ajuste. λ maior deixa a malha mais lenta e mais robusta.

        Kc = (2τ + θ) / (K · (2λ + θ))
        Ti = τ + θ/2
        Td = τθ / (2τ + θ)
    """
    if lam <= 0:
        raise ValueError("λ precisa ser positivo")
    Kc = (2 * tau + theta) / (K * (2 * lam + theta))
    Ti = tau + theta / 2
    Td = tau * theta / (2 * tau + theta)
    return Tuning(Kc, Ti, Td, f"IMC-PID (λ={lam:g} s)")


def ziegler_nichols_curva(K: float, tau: float, theta: float) -> Tuning:
    """Ziegler-Nichols pela curva de reação (malha aberta), aplicada ao mesmo FOPDT.
    É a sintonia clássica de referência na comparação.

        Kc = 1,2 τ / (K θ)    Ti = 2θ    Td = 0,5θ
    """
    if theta <= 0:
        raise ValueError("Ziegler-Nichols pela curva de reação exige θ > 0")
    return Tuning(1.2 * tau / (K * theta), 2 * theta, 0.5 * theta, "Ziegler-Nichols")
