import sqlite3
import numpy as np
import scipy.io as sio
import matplotlib.pyplot as plt
from pathlib import Path
from core.fft_tree import FFTTree
from scipy.signal import find_peaks
from scipy.stats import kurtosis
from scipy.fft import rfft, rfftfreq


def get_reading_metadata(
        reading_id: int, db_path: str = "maintenance.db"
) -> tuple[Path, float]:
    '''Prepara o caminho para os arquivos .mat de leitura'''
    db_file = Path(db_path)

    with sqlite3.connect(db_file) as connect:
        # Ativa a integridade referencial para a conexão atual
        connect.execute("PRAGMA foreign_keys = ON;")

        result = connect.execute(
            """
            SELECT caminho_arquivo, taxa_amostragem
            FROM leitura
            WHERE id_leitura = ?;
            """,
            (reading_id,),
        ).fetchone()

        if not result:
            raise ValueError(f"Leitura {reading_id} não encontrada no banco de dados.")

        file_path_str, sampling_rate = result
        file_path = Path(file_path_str)

        # Garante a resolução do caminho dentro de data/signals caso o banco salve apenas o nome do arquivo
        if not file_path.exists():
            file_path = Path("data/signals") / file_path.name

        return file_path, float(sampling_rate)


def load_mat_signal(
    file_path: str | Path, preferred_sensor: str = "DE_time"
) -> np.ndarray:
    '''Carrega o arquivo .mat e extrai o vetor 1D do acelerômetro x[n]'''
    file_path = Path(file_path) if isinstance(file_path, str) else file_path
    if not file_path.exists():
        raise FileNotFoundError(f"Arquivo .mat não encontrado em: {file_path}")

    mat_data = sio.loadmat(file_path)

    # Filtra apenas as chaves que representam séries temporais reais
    time_series_keys = [key for key in mat_data.keys() if key.endswith("_time")]

    # Tenta pegar o sensor preferencial; se não existir, pega a primeira série temporal
    target_key = None
    for key in time_series_keys:
        if preferred_sensor in key:
            target_key = key
            break

    if target_key is None:
        if time_series_keys:
            target_key = time_series_keys[0]

        else:
            raise KeyError(f"Nenhuma série temporal (_time) encontrada nas chaves: {list(mat_data.keys())}")
            

    # Converte a matriz coluna (N, 1) em vetor unidimensional (N,)
    # np.asarray converte entrada para float64
    # Aplica um flatten transformando um array multidimensional em um array 1D
    return np.asarray(mat_data[target_key], dtype=np.float64).ravel()


def get_bearing_fault_freqs(
        bearing_model: str = "SKF 6205-2RS JEM", db_path: str = "data/maintenance.db"
) -> dict[str, float]:
        """Busca as frequências características de defeito já calculadas no banco."""
        with sqlite3.connect(db_path) as connect:
            row = connect.execute(
                """
                SELECT BPFO, BPFI, BSF, FTF
                FROM rolamento
                WHERE modelo = ?;
                """,
                (bearing_model,),
            ).fetchone()

            if not row:
                raise ValueError(f"Rolamento {bearing_model} não encontrado no banco.")

            return {
                "BPFO (Pista Externa)": row[0],
                "BPFI (Pista Interna)": row[1],
                "BSF (Esfera)": row[2],
                "FTF (Gaiola)": row[3],
            }

def extract_signal_features(segment: np.ndarray, sampling_rate: float) -> dict[str, float]:
    '''Extrai features no domínio do tempo e energia por bandas de frequência para o classificador'''
    n_samples = len(segment)
    segment_ac = segment - np.mean(segment)

    # 1. Features estatísticas no domínio do tempo
    rms_val = float(np.sqrt(np.mean(segment_ac**2)))
    peak_val = float(np.max(np.abs(segment_ac)))
    kurt_val = float(kurtosis(segment_ac))
    crest_val = peak_val / rms_val if rms_val > 0 else 0.0
    p2p_val = float(np.ptp(segment_ac))

    # 2. Espectro unilateral janelado para extração de energia por bandas
    window = np.hanning(n_samples)
    fft_vals = rfft(segment_ac * window)
    freqs = rfftfreq(n_samples, d=1.0 / sampling_rate)
    amps = (2.0 / n_samples) * 2.0 * np.abs(fft_vals)
    amps[0] /= 2.0

    # Calcula a energia RMS em 4 faixas características de vibração mecânica
    bands = {
        "band_low_0_150hz": (0.0, 150.0),         # Rotação do eixo e desbalanceamento
        "band_fault_150_500hz": (150.0, 500.0),   # Frequências fundamentais BPFO/BPFI/BSF
        "band_harm_500_2000hz": (500.0, 2000.0),  # Harmônicos e bandas laterais
        "band_high_2000_10000hz": (2000.0, 10000.0),  # Ressonâncias estruturais de impacto
    }

    band_features = {}
    for band_name, (f_min, f_max) in bands.items():
        mask = (freqs >= f_min) & (freqs < f_max)
        band_energy = float(np.sqrt(np.mean(amps[mask] ** 2))) if np.any(mask) else 0.0
        band_features[band_name] = round(band_energy, 6)

    return {
        "rms": round(rms_val, 5),
        "kurtosis": round(kurt_val, 4),
        "crest_factor": round(crest_val, 4),
        "peak_to_peak": round(p2p_val, 5),
        **band_features,
    }


def run_fft_tool(
    reading_id: int,
    n_samples: int = 8192,
    db_path: str = "data/maintenance.db",
    output_dir: str = "data/spectra",
    max_plot_hz: float = 500.0,
) -> dict:
    """
    Tool FFT para o agente Signal Analyst:
    Calcula o espectro via FFTTree, salva o gráfico .png e retorna picos e features.
    """
    # 1. Busca caminho e fs no banco e carrega o .mat
    file_path, fs = get_reading_metadata(reading_id, db_path=db_path)
    raw_signal = load_mat_signal(file_path, preferred_sensor="DE_time")

    if len(raw_signal) < n_samples:
        raise ValueError(f"Sinal tem apenas {len(raw_signal)} amostras; menor que N={n_samples}.")
    segment = raw_signal[:n_samples]

    # 2. Pré-processamento (Remoção de DC + Janela de Hanning)
    segment_ac = segment - np.mean(segment)
    hanning_window = np.hanning(n_samples)
    windowed_signal = (segment_ac * hanning_window).tolist()

    # 3. Executa a FFT usando a implementação recursiva FFTTree
    tree = FFTTree()
    spectrum_complex = tree.fft(windowed_signal)

    # 4. Espectro Unilateral de Amplitude (até Nyquist = fs/2)
    half_n = n_samples // 2
    freqs = np.array([r * (fs / n_samples) for r in range(half_n)])
    amplitudes = np.array([(2.0 / n_samples) * 2.0 * abs(spectrum_complex[r]) for r in range(half_n)])
    amplitudes[0] /= 2.0

    # 5. Extração dos picos dominantes na banda de interesse (até 1000 Hz)
    band_mask = freqs <= 1000.0
    band_freqs = freqs[band_mask]
    band_amps = amplitudes[band_mask]

    # Define distância mínima entre picos (~5 Hz) para evitar múltiplos bins do mesmo lóbulo
    min_bin_distance = max(1, int(5.0 / (fs / n_samples)))
    peak_indices, _ = find_peaks(band_amps, distance=min_bin_distance)

    # Ordena os picos encontrados da maior para a menor amplitude e pega os Top 8
    top_indices = peak_indices[np.argsort(band_amps[peak_indices])[::-1]][:8]
    dominant_peaks = [
        {"frequencia_hz": round(float(band_freqs[idx]), 2), "amplitude_g": round(float(band_amps[idx]), 5)}
        for idx in top_indices
    ]

    # 6. Extração de features estatísticas no tempo (para alimentar a futura Tool Classifier)
    features = extract_signal_features(segment, fs)

    # 7. Salva o espectro (.png) em disco sem travar com plt.show()
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)
    png_path = out_folder / f"spectrum_reading_{reading_id}.png"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7))
    fig.suptitle(f"Análise Espectral — Leitura #{reading_id} ({file_path.name})", fontsize=13, fontweight="bold")

    time_axis = np.arange(n_samples) / fs
    ax1.plot(time_axis * 1000, segment, color="#37474f", lw=0.8)
    ax1.set_title(f"1. Sinal Temporal Bruto — Sensor DE (fs = {fs/1000:.0f} kHz, N = {n_samples})")
    ax1.set_xlabel("Tempo (ms)")
    ax1.set_ylabel("Aceleração (g)")
    ax1.grid(True, linestyle="--", alpha=0.5)

    plot_mask = freqs <= max_plot_hz
    ax2.plot(freqs[plot_mask], amplitudes[plot_mask], color="#263238", lw=1.4, label="Espectro FFT")
    ax2.fill_between(freqs[plot_mask], amplitudes[plot_mask], color="#90a4ae", alpha=0.3)
    ax2.set_title(f"2. Espectro Unilateral de Amplitude (0 a {max_plot_hz:.0f} Hz)")
    ax2.set_xlabel("Frequência (Hz)")
    ax2.set_ylabel("Amplitude Pico (g)")
    ax2.set_xlim(0, max_plot_hz)
    ax2.set_ylim(0, np.max(amplitudes[plot_mask]) * 1.25)
    ax2.legend(loc="upper right", fontsize=9)
    ax2.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(png_path, dpi=150)
    plt.close(fig)

    # 8. Retorna o contrato exato esperado pelo Signal Analyst e pela Tool Classifier
    return {
        "id_leitura": reading_id,
        "taxa_amostragem_hz": fs,
        "resolucao_espectral_hz": round(fs / n_samples, 3),
        "picos_dominantes": dominant_peaks,
        "features_temporais": features,
        "caminho_png": str(png_path),
    }
if __name__ == "__main__":
    result = run_fft_tool(reading_id=1)
    print(result)