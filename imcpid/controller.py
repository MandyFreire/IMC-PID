"""PID discreto na forma ideal (ISA), como roda num CLP:

- derivada sobre a PV (sem chute quando o setpoint muda), com filtro de 1ª ordem (Td/N);
- saturação da saída e anti-windup por integração condicional.
"""


class PID:
    def __init__(self, Kc, Ti, Td, dt, u_min=0.0, u_max=100.0, N=10.0, u0=0.0):
        self.Kc, self.Ti, self.Td, self.dt = Kc, Ti, Td, dt
        self.u_min, self.u_max, self.N = u_min, u_max, N
        self.reset(u0)

    @classmethod
    def from_tuning(cls, t, dt, **kw):
        return cls(t.Kc, t.Ti, t.Td, dt, **kw)

    def reset(self, u0=0.0):
        self.I = u0          # termo integral já em unidades de saída
        self.D = 0.0
        self.pv_prev = None

    def __call__(self, sp: float, pv: float) -> float:
        e = sp - pv
        if self.pv_prev is None:
            self.pv_prev = pv
        # derivada filtrada sobre a PV
        if self.Td > 0:
            Tf = self.Td / self.N
            alpha = Tf / (Tf + self.dt)
            self.D = alpha * self.D - (1 - alpha) * self.Kc * self.Td * (pv - self.pv_prev) / self.dt
        self.pv_prev = pv

        u_unsat = self.Kc * e + self.I + self.D
        u = min(self.u_max, max(self.u_min, u_unsat))
        # integração condicional: não integra se estiver saturado empurrando para fora
        if u == u_unsat or (u_unsat > self.u_max and e < 0) or (u_unsat < self.u_min and e > 0):
            self.I += self.Kc * self.dt / self.Ti * e
        return u
