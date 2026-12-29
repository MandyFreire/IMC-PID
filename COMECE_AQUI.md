# Comece aqui

Primeira vez por aqui? Calma, você não precisa entender o projeto inteiro para ver ele funcionando. São três níveis. Cada um roda sozinho, e você para no que quiser.

| Nível | Tempo | Precisa de | O que você vê |
|---|---|---|---|
| 1. Rodar a comparação | 10 min | Só Python | Os gráficos das duas sintonias no mesmo processo |
| 2. Mexer no botão | 10 min | O mesmo, mais o Jupyter | O que muda quando você altera o λ ou o processo |
| 3. Levar para o CLP | Leitura de 10 min | Nada para ler, TIA Portal para usar | Onde cada número entra no `PID_Compact` |

**Uma palavra antes.** Pense no chuveiro: você gira o registro e a água demora a esquentar. Esse atraso é o **tempo morto**. Quem não espera gira demais e se queima. Um PID mal sintonizado faz o mesmo.

## Nível 1. Rodar a comparação

1. Instale o Python 3.10 ou mais novo em [python.org](https://www.python.org/downloads/). No Windows, marque a opção "Add python.exe to PATH" na instalação.
2. Baixe o projeto. Quem usa Git faz `git clone https://github.com/MandyFreire/IMC-PID.git`. Quem não usa clica em **Code** e depois em **Download ZIP** aqui no GitHub, e descompacta.
3. Abra um terminal dentro da pasta do projeto e crie um ambiente só para ele, para não bagunçar o Python do computador:

   Windows (PowerShell)
   ```
   py -m venv .venv
   .venv\Scripts\activate
   ```

   Mac ou Linux
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Instale as bibliotecas e rode:
   ```
   pip install -r requirements.txt
   python run.py
   ```

Em poucos segundos aparecem as tabelas, e os gráficos vão para a pasta `figs/`.

**Agora abra `figs/fig1_nominal.png`.** Ziegler-Nichols passa 65 % do ponto antes de acomodar. O IMC-PID passa 3,8 %. Mas olhe depois dos 200 s, quando entra uma perturbação: ali o Ziegler-Nichols se recupera melhor. Nenhum dos dois ganha em tudo.

**Depois abra `figs/fig2_descasamento.png`.** O processo ficou um pouco diferente do modelo, como sempre acontece na vida real, e o Ziegler-Nichols ficou instável.

Para rodar os testes, use `python -m pytest -q`. O esperado é `7 passed`.

## Nível 2. Mexer no botão

O IMC-PID tem um botão só, o λ. Menor é mais rápido e agressivo. Maior é mais lento e tolerante. Com o ambiente do nível 1 ativo:

```
pip install notebook
jupyter notebook notebooks/IMC_PID_Simulation.ipynb
```

Rode as células de cima para baixo com `Shift+Enter`. Depois tente:

- trocar `LAM = THETA` por `LAM = 3 * THETA` e rodar de novo;
- trocar `THETA_real` por `THETA * 1.3`, para simular um modelo errado;
- colocar o `K`, o `TAU` e o `THETA` do seu processo.

## Nível 3. Levar para o CLP

O caminho até o `PID_Compact` da Siemens está em [`siemens/README.md`](siemens/README.md). O código é um exemplo e não foi testado em CLP físico.

## Deu ruim?

| Sintoma | O que fazer |
|---|---|
| `python` não é reconhecido | No Windows, use `py` no lugar de `python`, ou reinstale marcando "Add python.exe to PATH". No Mac e no Linux, use `python3` |
| O PowerShell não deixa ativar o `.venv` | Rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo |
| "No module named 'numpy'" | O ambiente não está ativo. Ative de novo e repita o `pip install` |
| O Git mostra figuras alteradas depois do `run.py` | É esperado: os arquivos de imagem mudam conforme a versão das bibliotecas. Os números são os mesmos |

## Por onde seguir

- [README.md](README.md), com as fórmulas, os resultados e as limitações
- [`imcpid/tuning.py`](imcpid/tuning.py), as duas regras de sintonia em código
- [Referências](docs/references.md), os artigos de onde vêm as fórmulas
