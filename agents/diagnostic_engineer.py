from agno.agent import Agent
from agno.knowledge.embedder.google import GeminiEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.markdown_reader import MarkdownReader
from agno.models.google import Gemini
from agno.vectordb.chroma import ChromaDb
from tools.database import get_machine_and_bearing_context, save_diagnostic_report
from dotenv import load_dotenv

load_dotenv()


def _build_normative_knowledge() -> Knowledge:
    '''Cria e indexa a base vetorial local com as normas ISO 20816-3, ISO 15243 e guia SKF CM5003'''
    vector_db = ChromaDb(
        collection="maintenance_norms",
        path="data/chromadb",
        persistent_client=True,
        embedder=GeminiEmbedder(id="gemini-embedding-2"),
    )

    knowledge = Knowledge(vector_db=vector_db)

    # Indexa todos os arquivos .md dentro de data/knowledge/ (mantenha apenas os .md nessa pasta)
    knowledge.insert(
        path="data/knowledge/",
        reader=MarkdownReader(),
        skip_if_exists=True,
    )

    return knowledge


def create_diagnostic_engineer() -> Agent:
    '''Cria o agente Engenheiro de Diagnóstico responsável pelo cruzamento de dados e ordem de serviço'''
    normative_kb = _build_normative_knowledge()

    return Agent(
        name='Diagnostic Engineer',
        role='Engenheiro de Confiabilidade e Manutenção Preditiva',
        model=Gemini(id='gemini-3.6-flash'),
        knowledge=normative_kb,
        search_knowledge=True, #executa o retriever padrão do Agno
        tools=[get_machine_and_bearing_context, save_diagnostic_report],
        instructions=[
            "Você é um engenheiro sênior de manutenção preditiva especializado em análise de falhas de rolamentos.",
            "Ao receber o relatório espectral de uma leitura ('id_leitura'), siga rigorosamente estas etapas:",
            "1. Chame 'get_machine_and_bearing_context(reading_id=id_leitura)' para obter os dados da máquina, as frequências características (BPFO, BPFI, BSF, FTF) e o histórico de manutenção.",
            "2. Utilize sua base de conhecimento normativa (search_knowledge) contendo os PDFs oficiais ISO 20816-3:2022, ISO 15243:2017 e SKF Vibration Diagnostic Guide (CM5003) para fundamentar a severidade e o modo de falha.",
            "3. Chame 'save_diagnostic_report(reading_id=id_leitura, technical_opinion=...)' passando um resumo objetivo de até 95 caracteres.",
            "4. Retorne ao Coordenador o parecer técnico completo contendo: o 'codigo_diagnostico' gerado, os dados da máquina/rolamento, a severidade, a fundamentação normativa citando explicitamente as normas ISO/SKF e o plano de ação recomendado.",
        ],
        retries=1,
        tool_call_limit=3,
        markdown=True
    )


if __name__ == "__main__":
    # Teste isolado simulando o repasse vindo do Signal Analyst para a leitura #4
    engineer = create_diagnostic_engineer()
    simulated_signal_report = (
        "Análise da leitura id_leitura=4: fs=48000 Hz, delta_f=5.859 Hz. "
        "RMS=0.2808 g, Curtose=4.4796, Fator de Crista=5.5244. "
        "Picos principais: 609.38 Hz (0.06882 g), 667.97 Hz (0.02535 g), 451.17 Hz (0.01833 g). "
        "Classificador: IR007 (Falha Pista Interna 0.007 polegadas) com 100% de confiança."
    )
    engineer.print_response(simulated_signal_report, stream=True)
