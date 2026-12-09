🇧🇷 [Leia em Português](README.md)

# Multi-Agent Predictive Maintenance System for Rotating Machinery

Predictive fault diagnosis system for industrial bearings built on hierarchical multi-agent orchestration (**Agno**), digital signal processing (**FFT**), machine learning (**Random Forest**), and **Agentic RAG** grounded in **ISO 20816-3:2022**, **ISO 15243:2017**, and the **SKF Vibration Diagnostic Guide (CM5003)**.

## System Architecture

The workflow is orchestrated by a hierarchical team (`Team` in `coordinate` mode) with three decoupled responsibilities:

1. **Maintenance Coordinator (`Agno Team`):** Manages the diagnostic workflow, validates the engineering report, and generates the consolidated Work Order (WO) in PDF (`fpdf2`).
2. **Signal Analyst (`Agent`):** Executes the deterministic vibration signal processing pipeline (`SQLite` + `.mat`), computes the Fast Fourier Transform (FFT) and time-domain indicators (RMS, kurtosis, crest factor), exports the frequency spectrum plot (`.png`), and runs statistical fault inference via a `RandomForestClassifier`.
3. **Diagnostic Engineer (`Agent` + `Agentic RAG`):** Queries bearing geometric fault frequencies (`BPFO`, `BPFI`, `BSF`, `FTF`) and maintenance logs from `SQLite`, performs semantic retrieval over the vector knowledge base (`ChromaDB`) containing ISO/SKF standards, and persists the technical diagnosis back to the relational database.

### System Architecture (C4 Model)
![View C4 Architecture Diagram (png)](docs/diagrama_c4.png)

### Execution Flow (UML Sequence Diagram)
![View UML Sequence Diagram (png)](docs/diagrama_sequencia.png)

## Sample Generated Output (Reading #2)

Below is an actual output produced by the multi-agent pipeline for telemetry reading `id_leitura=2`, featuring the vibration spectrum extracted by the *Signal Analyst* and the Work Order issued by the *Maintenance Coordinator*:

### Vibration Spectrum (`Signal Analyst`)
![Vibration Spectrum — Reading #2](results/spectrum_reading_2.png)

### Issued Work Order (`Maintenance Coordinator`)
* 📄 **[View Full Work Order (OS_DIAG-002-802CE2_leitura_2.pdf)](results/OS_DIAG-002-802CE2_leitura_2.pdf)** *(generated in Portuguese)* - Technical report detailing the ISO/SKF normative assessment, vibration severity, and recommended maintenance action plan.

## Database and Hybrid Persistence

The system employs a hybrid persistence layer, combining a relational database for operational telemetry with a vector store for normative retrieval:

### 1. Relational Database (`SQLite` — `data/maintenance.db`)
Manages industrial assets, vibration reading lifecycles, and end-to-end auditability of agent-generated Work Orders:

* **Assets & Bearings:** Stores rotating machinery metadata, bearing specifications, and characteristic fault frequencies (`BPFO`, `BPFI`, `BSF`, and `FTF`) queried by the *Diagnostic Engineer* to validate spectral peaks.
* **Telemetry Readings (`leitura`):** Indexes raw vibration file paths (`.mat`), sampling rates (`48 kHz`), and tracks processing states via `status_processamento` (`PENDENTE` $\rightarrow$ `PROCESSADO`).
* **Maintenance History & Diagnoses:** Logs prior interventions and persists technical opinions (`codigo_diagnostico`) linked to each reading.

![View Entity-Relationship Diagram — ERD (png)](docs/diagrama_der.png)

### 2. Vibration Signals (CWRU Dataset)
* Real accelerometer recordings (`48 kHz`) sourced from the public [Case Western Reserve University (CWRU) Bearing Data Center](https://engineering.case.edu/bearingdatacenter), covering healthy baseline operation as well as seeded faults on the inner race (`IR`), outer race (`OR`), and rolling element (`B`).
* A curated sample of 10 pre-registered readings is included in `data/signals/` for immediate out-of-the-box execution.

### 3. Normative Vector Store (`ChromaDB` — `data/chromadb/`)
* Stores embeddings of the structured technical documentation in `data/knowledge/`, covering **ISO 20816-3:2022** (vibration severity evaluation), **ISO 15243:2017** (rolling bearing damage and failure modes), and the **SKF Vibration Diagnostic Guide (CM5003)**.
* Automatically initialized and populated on first run if not present locally.

## Running Locally

1. **Clone the repository and navigate to the project directory:**
   ```bash
   git clone [https://github.com/Joao-Victor0/machinery-maintenance-manager.git](https://github.com/Joao-Victor0/machinery-maintenance-manager.git)
   cd machinery-maintenance-manager
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your Gemini API key:**
   Create a `.env` file in the project root containing:
   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```

5. **Launch the web interface (Streamlit) or run via CLI:**
   ```bash
   streamlit run app.py
   # Or via terminal:
   python main.py
   ```

## Development Notes

* Developed as an applied engineering project on Multi-Agent Systems and Industrial Predictive Maintenance.
* Generative AI tools (Google Gemini) were used as a pair-programming assistant for architectural structuring, debugging, and technical documentation.
* The system prompts, relational database schema, and generated Work Order PDFs are natively structured in Brazilian Portuguese.