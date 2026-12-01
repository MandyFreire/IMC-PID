"""Malha fechada: degrau de setpoint seguido de perturbação de carga."""
import numpy as np

from .model import FOPDT
from .controller import PID


def simulate(tuning, plant: FOPDT, t_end=400.0, sp_step=(10.0, 1.0),
             load_step=(200.0, -0.2), noise_std=0.0, seed=0, u_limits=(-10.0, 10.0)):
    """Retorna um dicionário com t, sp, y, u.

    sp_step   = (instante, valor do novo setpoint)
    load_step = (instante, perturbação somada à entrada do processo)
    """
    dt = plant.dt
    n = int(round(t_end / dt)) + 1
    t = np.arange(n) * dt
    rng = np.random.default_rng(seed)
    plant.reset(0.0)
    pid = PID.from_tuning(tuning, dt, u_min=u_limits[0], u_max=u_limits[1])
    y = np.zeros(n); u = np.zeros(n); sp = np.zeros(n)
    yk = 0.0
    for k in range(n):
        sp[k] = sp_step[1] if t[k] >= sp_step[0] else 0.0
        d = load_step[1] if t[k] >= load_step[0] else 0.0
        pv = yk + (rng.normal(0, noise_std) if noise_std else 0.0)
        u[k] = pid(sp[k], pv)
        y[k] = yk
        yk = plant.step(u[k], d)
    return dict(t=t, sp=sp, y=y, u=u, sp_step=sp_step, load_step=load_step)


def metrics(r, band=0.02):
    """Métricas de setpoint (até a perturbação) e de rejeição de carga (depois dela)."""
    t, y, u, sp = r["t"], r["y"], r["u"], r["sp"]
    t_sp, ref = r["sp_step"]
    t_ld, _ = r["load_step"]
    a = (t >= t_sp) & (t < t_ld)
    b = t >= t_ld
    ya, ta = y[a], t[a]
    overshoot = max(0.0, (ya.max() - ref) / ref * 100)
    fora = np.where(np.abs(ya - ref) > band * abs(ref))[0]
    settle = (ta[fora[-1] + 1] - t_sp) if len(fora) and fora[-1] + 1 < len(ta) else (np.nan if len(fora) else 0.0)
    dt = t[1] - t[0]
    return {
        "sobressinal [%]": overshoot,
        "acomodação ±2 % [s]": settle,
        "IAE setpoint": float(np.sum(np.abs(sp[a] - ya)) * dt),
        "desvio máx. na carga": float(np.max(np.abs(ref - y[b]))),
        "IAE carga": float(np.sum(np.abs(ref - y[b])) * dt),
        "variação total de u": float(np.sum(np.abs(np.diff(u)))),
    }
