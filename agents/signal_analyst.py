from agno.agent import Agent
from agno.models.google import Gemini
from tools.signal_pipeline import run_pipeline_signal_analysis
from dotenv import load_dotenv

load_dotenv()


def create_signal_analyst() -> Agent:
    '''Cria e configura o agente Analista de Sinais com as ferramentas de FFT e Classificação'''
    return Agent(
        name='Signal Analyst',
        role='"Especialista em Processamento Digital de Sinais e Análise Espectral de Vibrações',
        model=Gemini(id='gemini-3.6-flash'),
        tools=[run_pipeline_signal_analysis],
        instructions=[
            "Você é um engenheiro especialista em análise espectral (FFT) e diagnóstico vibracional de máquinas rotativas.",
            "Ao receber um 'id_leitura', chame 'run_pipeline_signal_analysis(reading_id=id_leitura)' para extrair o espectro FFT, os indicadores no tempo, o gráfico .png e a classificação estatística.",
            "Consolide um resumo técnico objetivo contendo: frequência de amostragem (fs), resolução espectral (delta_f), os principais picos em Hz e amplitude (g), os indicadores no tempo (RMS, curtose, fator de crista), o veredito do classificador com sua confiança (%) e o caminho do arquivo .png gerado.",
            "Não invente valores; baseie-se estritamente nos retornos da ferramenta.",
        ],
        tool_call_limit=3,
        retries=1,
        markdown=True,
    )


if __name__ == "__main__":
    # Teste isolado do Signal Analyst antes de conectar ao Coordinator
    analyst = create_signal_analyst()
    analyst.print_response(
        "Analise a leitura de vibração id_leitura=4 e me entregue o resumo espectral e a classificação.",
        stream=True,
    )