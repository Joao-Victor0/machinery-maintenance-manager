from dotenv import load_dotenv
from agno.models.google import Gemini
from agno.team import Team
from agents.diagnostic_engineer import create_diagnostic_engineer
from agents.signal_analyst import create_signal_analyst
from tools.report_pdf import generate_service_order_pdf

load_dotenv()


def create_maintenance_coordinator() -> Team:
    '''Cria o Team Coordenador que orquestra, valida e emite a Ordem de Serviço em PDF'''
    signal_analyst = create_signal_analyst()
    diagnostic_engineer = create_diagnostic_engineer()

    return Team(
        name="Maintenance Coordinator",
        mode="coordinate",
        model=Gemini(id="gemini-3.6-flash"),
        members=[signal_analyst, diagnostic_engineer],
        tools=[generate_service_order_pdf],
        instructions=[
            "Você é o Coordenador de Manutenção Preditiva responsável por gerenciar o diagnóstico, aprovar o laudo e emitir a Ordem de Serviço (OS).",
            "Ao receber uma solicitação de análise para um 'id_leitura', execute rigorosamente este fluxo em três etapas:",
            "1. Delegue primeiro ao 'Signal Analyst' solicitando a análise espectral (FFT), indicadores temporais, geração do gráfico .png e classificação estatística para o 'id_leitura'.",
            "2. Aguarde o retorno completo do 'Signal Analyst' e delegue ao 'Diagnostic Engineer' repassando todos os valores obtidos (fs, delta_f, picos em Hz/g, RMS, curtose, fator de crista, classe predita, confiança e o caminho do gráfico .png) para que ele consulte o banco de dados, consulte as normas ISO/SKF no ChromaDB e registre o diagnóstico no SQLite.",
            "3. Após receber e validar o parecer do 'Diagnostic Engineer', chame sua própria ferramenta 'generate_service_order_pdf(...)' reunindo o 'codigo_diagnostico', os dados da máquina/rolamento, a severidade, o diagnóstico fundamentado nas normas ISO/SKF, o plano de ação e o caminho do gráfico .png gerado na etapa 1.",
            "4. Apresente o resumo executivo final informando o código da OS, a fundamentação normativa e o caminho do arquivo PDF gerado.",
            "Não pule etapas nem peça ao Diagnostic Engineer para agir antes de ter os resultados do Signal Analyst.",
        ],
        tool_call_limit=4,
        retries=1,
        show_members_responses=True,
        markdown=True,
    )


if __name__ == "__main__":
    # Teste ponta a ponta do sistema multiagentes com a leitura #9
    coordinator = create_maintenance_coordinator()
    coordinator.print_response(
        "Inicie o fluxo completo de diagnóstico preditivo para a leitura de telemetria id_leitura=9.",
        stream=True,
    )