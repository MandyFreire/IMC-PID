import math

import numpy as np
import pytest

from imcpid import FOPDT, imc_pid, ziegler_nichols_curva, simulate, metrics

K, TAU, THETA, DT = 2.5, 50.0, 10.0, 0.1


def test_formulas_imc_rivera_1986():
    t = imc_pid(K, TAU, THETA, lam=10.0)
    assert t.Kc == pytest.approx((2 * TAU + THETA) / (K * (2 * 10 + THETA)))   # 1,467
    assert t.Ti == pytest.approx(TAU + THETA / 2)                               # 55 s
    assert t.Td == pytest.approx(TAU * THETA / (2 * TAU + THETA))               # 4,55 s


def test_formulas_ziegler_nichols_curva():
    t = ziegler_nichols_curva(K, TAU, THETA)
    assert (t.Kc, t.Ti, t.Td) == pytest.approx((1.2 * TAU / (K * THETA), 2 * THETA, 0.5 * THETA))


def test_lambda_maior_reduz_ganho():
    assert imc_pid(K, TAU, THETA, 20).Kc < imc_pid(K, TAU, THETA, 10).Kc


def test_fopdt_ganho_estatico_e_constante_de_tempo():
    p = FOPDT(K, TAU, 0.0, DT)
    y = [p.step(1.0) for _ in range(int(TAU / DT))]
    assert y[-1] == pytest.approx(K * (1 - math.exp(-1)), rel=1e-3)   # 63,2 % em t = τ
    for _ in range(int(10 * TAU / DT)):
        yf = p.step(1.0)
    assert yf == pytest.approx(K, rel=1e-3)


def test_fopdt_tempo_morto():
    p = FOPDT(K, TAU, THETA, DT)
    y = [p.step(1.0) for _ in range(int(THETA / DT) + 5)]
    n = int(THETA / DT)
    assert max(abs(v) for v in y[:n]) == 0.0      # nada sai antes de θ
    assert y[n + 2] > 0.0


def test_malha_fechada_imc_estavel_e_sem_erro():
    r = simulate(imc_pid(K, TAU, THETA, 10.0), FOPDT(K, TAU, THETA, DT))
    m = metrics(r)
    assert abs(r["y"][-1] - 1.0) < 0.01          # rejeita a carga e volta ao setpoint
    assert m["sobressinal [%]"] < 10
    assert np.isfinite(m["acomodação ±2 % [s]"])


def test_imc_mais_robusto_que_zn_com_descasamento():
    plant = lambda: FOPDT(K * 1.2, TAU, THETA * 1.3, DT)
    m_imc = metrics(simulate(imc_pid(K, TAU, THETA, 10.0), plant()))
    m_zn = metrics(simulate(ziegler_nichols_curva(K, TAU, THETA), plant()))
    assert m_imc["IAE setpoint"] < m_zn["IAE setpoint"]
    assert m_imc["desvio máx. na carga"] < m_zn["desvio máx. na carga"]
