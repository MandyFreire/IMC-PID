# IMC-PID no PID_Compact (S7-1200 / S7-1500)

[`IMC_PID_Compact.scl`](IMC_PID_Compact.scl) calcula os parâmetros IMC-PID a partir do modelo do processo e grava no
bloco `PID_Compact` do TIA Portal. Não é um controlador novo: é o PID padrão da Siemens com a sintonia vinda da regra IMC.

> Código de exemplo, **não testado em CLP físico**. Valide no PLCSIM antes de usar em qualquer processo real.

## Passo a passo

1. **Identifique o processo.** Com a malha em manual, dê um degrau na saída e meça a resposta da PV.
   Tire dela o ganho `K` (variação da PV ÷ variação da saída, em %), a constante de tempo `τ` e o tempo morto `θ`.
2. **Crie o PID_Compact.** No TIA Portal, adicione um OB de interrupção cíclica (ex.: OB30) e insira o
   `PID_Compact` (Technology → PID Control). Configure escala da PV, limites de saída e sentido de ação no editor.
3. **Cole o código.** Copie o conteúdo de `IMC_PID_Compact.scl` no mesmo OB e crie as variáveis locais/estáticas:

   | Variável | Tipo | Uso |
   |---|---|---|
   | `K`, `Tau`, `Theta`, `Lambda` | Real | modelo do processo e ajuste desejado |
   | `Kc`, `Ti`, `Td` | Real | parâmetros calculados |
   | `AplicarSintonia` | Bool | comando para gravar os parâmetros uma vez |
   | `Setpoint`, `PV`, `Saida` | Real | ligação com o processo |

4. **Aplique a sintonia** com o controlador em modo inativo ou manual: ponha `AplicarSintonia := TRUE`.
5. **Confira no editor de comissionamento** que Gain, Ti e Td são os esperados e teste no PLCSIM.
6. **Ajuste só o λ.** Resposta lenta demais: diminua λ. Oscilando ou sensível a ruído: aumente λ.

## Como os parâmetros batem com a simulação em Python

| Simulação (`imcpid/controller.py`) | PID_Compact |
|---|---|
| `Kc` | `Retain.CtrlParams.Gain` |
| `Ti` [s] | `Retain.CtrlParams.Ti` [s] |
| `Td` [s] | `Retain.CtrlParams.Td` [s] |
| filtro da derivada `Td/N`, N = 10 | `Retain.CtrlParams.TdFiltRatio = 0.1` |
| derivada sobre a PV | `Retain.CtrlParams.DWeighting = 0.0` |
| proporcional sobre o erro | `Retain.CtrlParams.PWeighting = 1.0` |

O `PID_Compact` tem detalhes próprios (anti-windup, tempo de amostragem, escala). Por isso, a resposta no CLP fica próxima
da simulação, mas não idêntica.

## Referência

Siemens, *SIMATIC S7-1200, S7-1500 PID control*, manual de funções (TIA Portal), capítulo "Using PID_Compact".
