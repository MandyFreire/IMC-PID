# IMC-PID: sintonia de PID para processos com tempo morto

**Primeira vez por aqui?** Comece pelo [COMECE_AQUI.md](COMECE_AQUI.md). Em 10 minutos, só com Python, você compara duas sintonias de PID no seu computador.

[![testes](https://github.com/MandyFreire/IMC-PID/actions/workflows/testes.yml/badge.svg)](https://github.com/MandyFreire/IMC-PID/actions/workflows/testes.yml)

Comparação reprodutível entre duas formas de sintonizar o mesmo PID num processo de primeira ordem com tempo morto
(FOPDT): a regra **IMC-PID** (*Internal Model Control*) e a clássica **Ziegler-Nichols pela curva de reação**.
Inclui simulação em Python, testes automáticos, um notebook interativo e o código para aplicar a sintonia no
`PID_Compact` de um CLP Siemens S7-1200/S7-1500.

> **Escopo:** os números abaixo são de **simulação**, sobre um modelo FOPDT de exemplo. Não são medições de planta.

## A ideia em 30 segundos

Tempo morto é o atraso entre mexer na válvula e o processo começar a responder. Ele é o que mais estraga sintonia
por tentativa e erro: o controlador "não vê" efeito, empurra mais, e a malha passa do ponto.

O IMC-PID resolve isso partindo do modelo do processo (ganho `K`, constante de tempo `τ`, tempo morto `θ`) e de
**um único botão**, `λ`, a velocidade desejada em malha fechada:

| Parâmetro | Regra IMC-PID (Rivera, Morari e Skogestad, 1986) |
|---|---|
| Ganho `Kc` | (2τ + θ) / (K · (2λ + θ)) |
| Tempo integral `Ti` | τ + θ/2 |
| Tempo derivativo `Td` | τθ / (2τ + θ) |

`λ` menor deixa a malha mais rápida e mais agressiva. `λ` maior deixa mais lenta e mais robusta. Um ponto de partida
comum é `λ = θ` (Skogestad, 2003).

## Resultados (simulação)

Processo de exemplo: `K = 2,5` · `τ = 50 s` · `θ = 10 s`. Degrau de setpoint em t = 10 s e perturbação de carga em
t = 200 s. Gerados por `python run.py` (tabela completa em [`results/metricas.md`](results/metricas.md)).

| Sintonia | Kc | Ti | Td |
|---|---:|---:|---:|
| Ziegler-Nichols | 2,40 | 20,0 s | 5,0 s |
| IMC-PID (λ = 10 s) | 1,47 | 55,0 s | 4,55 s |

| Cenário | Métrica | Ziegler-Nichols | IMC-PID |
|---|---|---:|---:|
| Nominal | sobressinal | 65 % | 3,8 % |
| | IAE no setpoint | 26,9 | 20,3 |
| | IAE na perturbação de carga | **2,0** | 7,2 |
| | variação total da saída | 14,6 | 3,7 |
| Processo diferente do modelo (K +20 %, θ +30 %) | sobressinal | instável | 33 % |
| | desvio máximo na carga | instável | 0,15 |

![nominal](figs/fig1_nominal.png)

![processo diferente do modelo](figs/fig2_descasamento.png)

**Leitura honesta:**

- No **setpoint**, o IMC-PID é muito melhor: quase sem sobressinal e com um quarto do esforço na válvula.
- Na **perturbação de carga**, o Ziegler-Nichols vence: recupera mais rápido, porque tem ação integral bem mais forte.
  É uma limitação conhecida do IMC quando `τ` é bem maior que `θ` (Skogestad, 2003). O botão `λ` não resolve isso
  sozinho; a regra SIMC, que limita o `Ti`, é o próximo passo natural.
- Com o **processo diferente do modelo**, o Ziegler-Nichols fica instável e o IMC-PID continua controlando.
  Esse é o principal argumento a favor do IMC: robustez a erro de modelo.

![efeito do lambda](figs/fig4_lambda.png)

## Estrutura

```
imcpid/
  model.py        processo FOPDT discreto, com tempo morto como fila de amostras
  tuning.py       regras IMC-PID e Ziegler-Nichols (curva de reação)
  controller.py   PID discreto forma ISA: derivada na PV com filtro, anti-windup
  simulation.py   malha fechada e métricas
run.py            gera figuras (figs/) e tabelas (results/)
notebooks/        notebook interativo para testar outros processos
siemens/          aplicação da sintonia no PID_Compact (TIA Portal, SCL)
tests/            testes das fórmulas, do modelo e da malha fechada
```

## Reproduzir

```bash
pip install -r requirements.txt
python run.py          # figuras em figs/ e métricas em results/
pytest -q              # 7 testes
```

Para usar com o seu processo, abra `notebooks/IMC_PID_Simulation.ipynb` e troque `K`, `τ` e `θ`.

## No CLP

O passo a passo para levar a sintonia ao `PID_Compact` está em [`siemens/README.md`](siemens/README.md).
O código SCL é um exemplo e não foi testado em CLP físico.

## Limitações

- Modelo FOPDT: processos com integrador, resposta inversa ou forte não linearidade pedem outras regras.
- A comparação usa uma única referência clássica (Ziegler-Nichols), que é conhecida por ser agressiva.
- Os resultados dependem do modelo identificado. Na prática, o ensaio em degrau tem ruído e erro de leitura.

## Histórico

- **dez/2026:** revisão completa. A versão anterior não simulava o processo em malha fechada (o gráfico mostrava só a
  saída do controlador com erro constante), usava uma fórmula de sintonia diferente da publicada por Rivera et al. e
  tinha o notebook salvo como texto. Código, figuras, testes e documentação foram refeitos; os resultados acima
  substituem os da versão anterior.
- **jul/2025:** primeira versão, ligada a [este post no LinkedIn](https://www.linkedin.com/posts/amandafreireengineer_automaaexaetoindustrial-engenharia-pid-activity-7348404273652686849-sKHb).

## Referências

Ver [`docs/references.md`](docs/references.md).

## Autora

Amanda Freire · [LinkedIn](https://www.linkedin.com/in/amandafreireengineer)
