# SKF Condition Monitoring — Vibration Diagnostic Guide (CM5003)

## 1. Princípios de Detecção vs. Análise e Domínios de Medição (Part 1)
- **Detecção vs. Análise de Causa Raiz:** Trocar um rolamento danificado sem investigar a causa primária (desalinhamento, desbalanceamento, folga mecânica ou lubrificação deficiente) apenas transforma o programa em troca corretiva recorrente.
- **Domínio do Tempo vs. Espectro FFT:**
  - **Aceleração (g):** Medida por acelerômetros piezoelétricos com ampla resposta em frequência; essencial para capturar impactos repetitivos de alta frequência gerados por defeitos incipientes em rolamentos.
  - **Forma de Onda no Tempo (*Time Waveform*):** Revela pulsos periódicos de impacto que elevam indicadores estatísticos impulsivos (como Curtose e Fator de Crista) mesmo antes de a energia global (RMS) atingir níveis extremos.
  - **Espectro FFT:** Decompõe o sinal em amplitudes discretas por frequência, permitindo localizar exatamente qual componente mecânico está excitando a vibração.
- **Limitação das Cartas ISO de Banda Larga para Rolamentos (Part 2 — Bearing Defects):** Defeitos em rolamentos geram sinais de alta frequência e baixa energia inicial que ficam mascarados na medição global ISO de baixa frequência; portanto, o diagnóstico de rolamentos exige a inspeção das frequências características de defeito no espectro FFT.

## 2. Frequências Características de Defeito em Rolamentos (Part 2 — Bearing Defects)
Para um rolamento com $n$ esferas/rolos, diâmetro dos elementos $B_d$, diâmetro primitivo $P_d$, ângulo de contato $\phi$ e rotação do eixo em $\text{RPM}$ ($f_r = \text{RPM}/60$):
- **BPFO ($F_{\text{ord}}$ — Ball Pass Frequency Outer Race):** Frequência de passagem de esferas por defeito na **pista externa**:
  $$\text{BPFO} = \frac{n}{2} \cdot \frac{\text{RPM}}{60} \cdot \left(1 - \frac{B_d}{P_d}\cos\phi\right)$$
- **BPFI ($F_{\text{ird}}$ — Ball Pass Frequency Inner Race):** Frequência de passagem de esferas por defeito na **pista interna**:
  $$\text{BPFI} = \frac{n}{2} \cdot \frac{\text{RPM}}{60} \cdot \left(1 + \frac{B_d}{P_d}\cos\phi\right)$$
- **BSF ($F_{\text{bd}}$ — Ball Spin Frequency):** Frequência de defeito nos **elementos rolantes (esferas/rolos)**:
  $$\text{BSF} = \frac{P_d}{2 B_d} \cdot \frac{\text{RPM}}{60} \cdot \left[1 - \left(\frac{B_d}{P_d}\cos\phi\right)^2\right]$$
- **FTF ($F_{\text{c}}$ — Fundamental Train Frequency):** Frequência fundamental da **gaiola**:
  $$\text{FTF} = \frac{1}{2} \cdot \frac{\text{RPM}}{60} \cdot \left(1 - \frac{B_d}{P_d}\cos\phi\right)$$

## 3. Assinaturas Espectrais e Modulação por Tipo de Defeito (Part 2 — Pages 21–24)
- **Verificação de Harmônicos:** Picos na frequência fundamental de defeito acompanhados de harmônicos ($2\times, 3\times, 4\times, 5\times\dots$), ou uma série clara de harmônicos superiores mesmo quando a fundamental tem menor amplitude, confirmam a existência real de um defeito localizado no rolamento.
- **Defeito na Pista Externa (BPFO):** Como a pista externa é estacionária em relação à zona de carga, os impactos têm amplitude uniforme e o espectro exibe picos em $n \times \text{BPFO}$ **sem bandas laterais significativas** moduladas pela rotação do eixo.
- **Defeito na Pista Interna (BPFI):** Como o defeito gira junto com o eixo, entrando e saindo da zona de carga a cada revolução, o sinal sofre modulação de amplitude na frequência de rotação ($1\times \text{RPM}$). No espectro FFT, isso produz picos em $n \times \text{BPFI}$ **cercados por bandas laterais espaçadas pela frequência de rotação do eixo ($\pm 1\times f_r, \pm 2\times f_r$)**.
- **Defeito nos Elementos Rolantes (BSF):** Apresenta picos em $n \times \text{BSF}$ frequentemente modulados pela frequência de rotação da gaiola (**FTF**).
- **Evolução do Defeito:** Em estágios iniciais (*spall* pequeno), predominam impulsos agudos de alta frequência. Conforme o defeito cresce e as bordas se desgastam, surgem múltiplos harmônicos e elevação da energia vibracional global, exigindo intervenção antes da perda de vida residual.

## 4. Causas Primárias Associadas e Recomendações de Inspeção (Part 2)
Ao confirmar um defeito de rolamento, o plano de ação deve verificar também as causas raiz mais frequentes:
- **Desalinhamento (Angular ou Paralelo):** Caracterizado por picos elevados em $1\times$ e $2\times \text{RPM}$ (especialmente na direção axial), sobrecarregando axialmente os rolamentos e acelerando a fadiga de contato.
- **Desbalanceamento:** Caracterizado por pico radial dominante em $1\times \text{RPM}$, aumentando a carga dinâmica radial sobre o rolamento.
- **Folga Mecânica (*Looseness*):** Caracterizada por longa série de harmônicos ($2\times$ a $10\times \text{RPM}$) e sub-harmônicos ($0,5\times$), indicando folga no assento do mancal, base ou desgaste severo interno.
- **Lubrificação e Montagem:** Verificar quantidade, viscosidade e ausência de contaminação do lubrificante, além das tolerâncias de ajuste entre eixo, anel interno e alojamento durante a substituição.