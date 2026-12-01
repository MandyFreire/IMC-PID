# Métricas (gerado por `python run.py`)

Processo: K = 2.5, τ = 50.0 s, θ = 10.0 s · passo 0.1 s · degrau de setpoint 0 → 1 em t = 10 s · perturbação de carga −0,2 na entrada do processo em t = 200 s.

## Parâmetros

| Sintonia | Kc | Ti [s] | Td [s] |
|---|---:|---:|---:|
| Ziegler-Nichols | 2.400 | 20.00 | 5.00 |
| IMC-PID (λ=10 s) | 1.467 | 55.00 | 4.55 |

## Cenário: nominal

| Métrica | Ziegler-Nichols | IMC-PID (λ=10 s) |
|---|---:|---:|
| sobressinal [%] | 65.163 | 3.833 |
| acomodação ±2 % [s] | 98.900 | 102.000 |
| IAE setpoint | 26.918 | 20.251 |
| desvio máx. na carga | 0.096 | 0.106 |
| IAE carga | 1.998 | 7.186 |
| variação total de u | 14.643 | 3.701 |

## Cenário: processo real diferente do modelo (K +20 %, θ +30 %)

| Métrica | Ziegler-Nichols | IMC-PID (λ=10 s) |
|---|---:|---:|
| sobressinal [%] | 205.631 | 33.419 |
| acomodação ±2 % [s] | nan | 117.300 |
| IAE setpoint | 194.565 | 26.411 |
| desvio máx. na carga | 3.562 | 0.148 |
| IAE carga | 358.433 | 7.228 |
| variação total de u | 264.399 | 5.894 |

## Cenário: ruído de medição (σ = 1 % do degrau)

| Métrica | Ziegler-Nichols | IMC-PID (λ=10 s) |
|---|---:|---:|
| sobressinal [%] | 65.245 | 4.017 |
| acomodação ±2 % [s] | 98.300 | 108.600 |
| IAE setpoint | 26.922 | 20.253 |
| desvio máx. na carga | 0.101 | 0.109 |
| IAE carga | 2.266 | 7.192 |
| variação total de u | 1096.375 | 662.965 |
