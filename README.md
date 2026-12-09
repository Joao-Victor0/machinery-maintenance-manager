[![English](https://img.shields.io/badge/lang-English-blue.svg)](README.en.md)

# Sistema Multiagente de Manutenção Preditiva em Máquinas Rotativas

Sistema de diagnóstico preditivo de falhas em rolamentos industriais baseado em orquestração multiagente (**Agno**), processamento digital de sinais (**FFT**), aprendizado de máquina (**Random Forest**) e **Agentic RAG** fundamentado nas normas **ISO 20816-3:2022**, **ISO 15243:2017** e **SKF Vibration Diagnostic Guide (CM5003)**.

## Arquitetura do Sistema

O fluxo é orquestrado por um time hierárquico (`Team` no modo `coordinate`) com três responsabilidades isoladas:

1. **Maintenance Coordinator (`Agno Team`):** Gerencia o fluxo de trabalho, valida o parecer técnico e emite a Ordem de Serviço (OS) consolidada em PDF (`fpdf2`).
2. **Signal Analyst (`Agent`):** Executa o pipeline determinístico de extração do sinal vibracional (`SQLite` + `.mat`), cálculo de FFT, indicadores temporais (RMS, curtose, fator de crista), geração do espectro em `.png` e inferência estatística com `RandomForestClassifier`.
3. **Diagnostic Engineer (`Agent` + `Agentic RAG`):** Consulta os parâmetros geométricos do rolamento (`BPFO`, `BPFI`, `BSF`, `FTF`) e histórico no `SQLite`, realiza busca semântica na base vetorial (`ChromaDB`) contendo as normas ISO/SKF e registra o diagnóstico técnico no banco relacional.

### Diagrama de Sequência UML
![Diagrama de Sequência](docs/diagrama_sequencia.png)

### Arquitetura C4
![Diagrama C4](docs/diagrama_c4.png)

## Exemplo de Saída Gerada (Leitura #2)

Abaixo está um exemplo real produzido pelo pipeline multiagente para uma leitura de telemetria (`id_leitura=2`), contemplando a assinatura vibracional extraída pelo *Signal Analyst* e a Ordem de Serviço consolidada pelo *Maintenance Coordinator*:

### 1. Espectro Vibracional (`Signal Analyst`)
![Espectro Vibracional — Leitura #2](results/spectrum_reading_2.png)

### 2. Ordem de Serviço Emitida (`Maintenance Coordinator`)
* 📄 **[Visualizar Ordem de Serviço Completa (OS_DIAG-002-802CE2_leitura_2.pdf)](results/OS_DIAG-002-802CE2_leitura_2.pdf)** — Laudo técnico com diagnóstico fundamentado nas normas ISO/SKF, severidade e plano de ação recomendado.

## Base de Dados e Persistência

O projeto adota uma arquitetura de persistência híbrida, combinando um banco relacional para controle operacional e telemetria com um banco vetorial para recuperação normativa:

### 1. Banco Relacional (`SQLite` — `data/maintenance.db`)
Gerencia os ativos industriais, o ciclo de vida das leituras vibracionais e o rastreamento das Ordens de Serviço emitidas pelos agentes:

* **Ativos e Rolamentos:** Armazena os metadados das máquinas rotativas, especificações dos rolamentos e suas frequências características de falha (`BPFO`, `BPFI`, `BSF` e `FTF`), consultadas pelo *Diagnostic Engineer* para validar picos espectrais.
* **Leituras de Telemetria (`leitura`):** Indexa os caminhos dos arquivos de vibração (`.mat`), taxa de amostragem (`48 kHz`) e controla a fila de processamento via `status_processamento` (`PENDENTE` $\rightarrow$ `PROCESSADO`).
* **Histórico e Diagnósticos:** Registra o histórico de intervenções anteriores e persiste os pareceres técnicos gerados (`codigo_diagnostico`), garantindo auditabilidade ponta a ponta.

![Modelo Relacional (DER)](docs/diagrama_der.png)

### 2. Sinais Vibracionais (Dataset CWRU)
* Amostras reais de acelerômetros (48 kHz) provenientes do repositório público [Case Western Reserve University (CWRU) Bearing Data Center](https://engineering.case.edu/bearingdatacenter), cobrindo operação normal e defeitos induzidos na pista interna (`IR`), pista externa (`OR`) e elemento rolante (`B`).
* Uma amostra de 10 leituras pré-cadastradas acompanha o repositório em `data/signals/` para execução imediata.

### 3. Base Vetorial Normativa (`ChromaDB` — `data/chromadb/`)
* Armazena os *embeddings* da documentação técnica estruturada em `data/knowledge/`, contemplando as normas **ISO 20816-3:2022** (severidade de vibração), **ISO 15243:2017** (classificação de modos de falha em rolamentos) e o guia **SKF Vibration Diagnostic Guide (CM5003)**.
* A base vetorial é construída automaticamente na primeira execução do sistema caso ainda não exista localmente.
## Como Executar Localmente

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone [https://github.com/Joao-Victor0/machinery-maintenance-manager.git](https://github.com/Joao-Victor0/machinery-maintenance-manager.git)
   cd machinery-maintenance-manager
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure a chave da API Gemini:**
   Crie um arquivo `.env` na raiz do projeto contendo:
   ```env
   GOOGLE_API_KEY=sua_chave_aqui
   ```

5. **Inicie a interface web (Streamlit) ou a execução via terminal:**
   ```bash
   streamlit run app.py
   # Ou via CLI:
   python main.py
   ```

## Notas de Desenvolvimento

* Projeto desenvolvido no contexto da disciplina de Inteligência Artificial.
* Ferramentas de IA generativa (Google Gemini) foram utilizadas como assistente de *pair-programming* na estruturação arquitetural, depuração e documentação do código.