import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st
from agents.coordinator import create_maintenance_coordinator

DB_PATH = "data/maintenance.db"
SPECTRA_DIR = Path("data/spectra")
REPORTS_DIR = Path("data/reports")

st.set_page_config(page_title="Manutenção Preditiva Multiagente", layout="centered")


@st.cache_resource
def get_coordinator():
    '''Instancia o Team e conecta ao ChromaDB apenas uma vez por sessão'''
    return create_maintenance_coordinator()


def load_readings_table() -> pd.DataFrame:
    '''Lê apenas id_leitura e status_processamento do SQLite'''
    with sqlite3.connect(DB_PATH) as connect:
        return pd.read_sql_query(
            "SELECT id_leitura, status_processamento FROM leitura ORDER BY id_leitura",
            connect,
        )


def find_latest_file(folder: Path, pattern: str) -> Path | None:
    '''Localiza o arquivo mais recente gerado para a leitura (PNG ou PDF)'''
    if not folder.exists():
        return None
    matches = sorted(folder.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    return matches[0] if matches else None


st.title("Diagnóstico Preditivo de Máquinas Rotativas")
st.caption("Orquestração Multiagente")

# 1. Tabela de leituras (id_leitura e status_processamento)
df_readings = load_readings_table()
st.subheader("Fila de Leituras de Telemetria")
st.dataframe(df_readings, width='stretch', hide_index=True)

# 2. Seletor de ID para processamento (prioriza os pendente)
pending = df_readings.loc[
    df_readings["status_processamento"] == "PENDENTE", "id_leitura"
].tolist()
id_options = pending if pending else df_readings["id_leitura"].tolist()

col1, col2 = st.columns([2, 1], vertical_alignment="bottom")
with col1:
    selected_id = st.selectbox("Selecione o id_leitura para diagnosticar:", id_options)
with col2:
    run_clicked = st.button("Executar Diagnóstico", type="primary", width='stretch')

# 3. Execução do fluxo multiagente
if run_clicked and selected_id is not None:
    with st.spinner(f"Processando sinal FFT, normas ISO/SKF e Ordem de Serviço para leitura #{selected_id}..."):
        coordinator = get_coordinator()
        response = coordinator.run(
            f"Inicie o fluxo completo de diagnóstico preditivo para a leitura de telemetria id_leitura={selected_id}."
        )

        # Localiza o gráfico .png e o .pdf gerados nas pastas do projeto
        png_file = find_latest_file(SPECTRA_DIR, f"*{selected_id}*.png")
        pdf_file = find_latest_file(REPORTS_DIR, "*.pdf")

        st.session_state["ultimo_diagnostico"] = {
            "id_leitura": selected_id,
            "parecer": response.content,
            "png_path": str(png_file) if png_file else None,
            "pdf_path": str(pdf_file) if pdf_file else None,
        }
        st.rerun()  # Atualiza a tabela acima para mostrar 'PROCESSADO'

# 4. Exibição persistente do parecer, gráfico PNG e botão de download do PDF
if "ultimo_diagnostico" in st.session_state:
    result = st.session_state["ultimo_diagnostico"]
    st.divider()
    st.subheader(f"Parecer Técnico — Leitura #{result['id_leitura']}")
    st.markdown(result["parecer"])

    if result["png_path"] and Path(result["png_path"]).exists():
        st.subheader("Espectro Vibracional Gerado")
        st.image(result["png_path"], width='stretch')

    if result["pdf_path"] and Path(result["pdf_path"]).exists():
        pdf_path = Path(result["pdf_path"])
        with open(pdf_path, "rb") as f:
            st.download_button(
                label=f"Baixar Ordem de Serviço ({pdf_path.name})",
                data=f.read(),
                file_name=pdf_path.name,
                mime="application/pdf",
                type="primary",
            )