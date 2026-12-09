from tools.fft import run_fft_tool
from tools.classifier import run_classifier_tool


def run_pipeline_signal_analysis(reading_id: int) -> dict:
    '''
    Executa a análise espectral (FFT) e a classificação estatística (Random Forest)
    em uma única chamada determinística, economizando requisições ao LLM.
    '''
    fft_result = run_fft_tool(reading_id=reading_id)
    
    # Se houve erro na leitura (ex.: ID inexistente), retorna imediatamente
    if "erro" in fft_result or "error" in fft_result:
        return fft_result

    classification_result = run_classifier_tool(reading_id=reading_id)

    return {
        "analise_espectral": fft_result,
        "classificacao_estatistica": classification_result,
    }