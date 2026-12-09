from datetime import datetime
from pathlib import Path
from fpdf import FPDF


def _sanitize_text(text: str) -> str:
    '''Garante compatibilidade com fontes padrão Latin-1 do FPDF removendo caracteres fora da tabela'''
    replacements = {
        "—": "-",
        "–": "-",
        "•": "*",
        "“": '"',
        "”": '"',
        "’": "'",
        "‘": "'",
        "≈": "~",
        "×": "x",
        "Δ": "Delta",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def generate_service_order_pdf(
    reading_id: int,
    diag_code: str,
    machine_info: str,
    bearing_model: str,
    severity: str,
    diagnosis_summary: str,
    action_plan: str,
    spectrum_png_path: str,
    output_dir: str = "data/reports",
) -> dict:
    '''
    Tool PDF: Gera o arquivo PDF oficial da Ordem de Serviço (OS) embutindo o gráfico FFT.
    '''
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)
    pdf_path = out_folder / f"OS_{diag_code}_leitura_{reading_id}.pdf"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Cabeçalho Institucional
    pdf.set_fill_color(38, 50, 56)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 12, _sanitize_text(f"ORDEM DE SERVICO PREDITIVA - {diag_code}"), ln=True, align="C", fill=True)

    pdf.set_text_color(60, 60, 60)
    pdf.set_font("Helvetica", "", 9)
    timestamp_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    pdf.cell(0, 7, _sanitize_text(f"Emissao: {timestamp_str} | Leitura ID: #{reading_id} | Severidade: {severity}"), ln=True, align="C")
    pdf.ln(4)

    # Seção 1: Identificação do Ativo
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "1. IDENTIFICACAO DO EQUIPAMENTO E COMPONENTE", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, _sanitize_text(f"Equipamento: {machine_info}\nRolamento Avaliado: {bearing_model}"))
    pdf.ln(3)

    # Seção 2: Parecer Técnico e Embasamento Normativo (RAG)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "2. DIAGNOSTICO TECNICO E FUNDAMENTACAO NORMATIVA", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, _sanitize_text(diagnosis_summary))
    pdf.ln(3)

    # Seção 3: Assinatura Espectral (Gráfico PNG)
    png_file = Path(spectrum_png_path)
    if png_file.exists():
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "3. ASSINATURA ESPECTRAL (FFT) E SINAL TEMPORAL", ln=True)
        pdf.image(str(png_file), w=185)
        pdf.ln(3)

    # Seção 4: Plano de Ação
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "4. PLANO DE ACAO RECOMENDADO", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, _sanitize_text(action_plan))

    pdf.output(str(pdf_path))
    return {"status": "sucesso", "caminho_pdf": str(pdf_path)}