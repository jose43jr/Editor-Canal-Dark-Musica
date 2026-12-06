import subprocess
from pathlib import Path

VIDEO = "video_loop.mp4"
CHUVA = "chuva.wav"
FUNDO = "fundo.m4a"
SAIDA = "video_pronto.mp4"

DURACAO_MIN = 60          # teste com 2 min; depois 60, 120, 180
VOL_CHUVA = 1.0
VOL_FUNDO = 0.5          # fundo mais baixo que a chuva
XFADE = 3                # segundos de crossfade na emenda do áudio


def duracao(p):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(p)],
        capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def audio_loop_perfeito(entrada, saida, x=XFADE):
    """Funde o final com o início, para o loop não ter clique."""
    d = duracao(entrada)
    if d < 4 * x:
        raise SystemExit(f"{entrada} é curto demais para crossfade de {x}s")
    filtro = (
        f"[0:a]atrim=start={x}:end={d - x},asetpts=PTS-STARTPTS[mid];"
        f"[0:a]atrim=start={d - x},asetpts=PTS-STARTPTS[tail];"
        f"[0:a]atrim=end={x},asetpts=PTS-STARTPTS[head];"
        f"[tail][head]acrossfade=d={x}[fade];"
        f"[mid][fade]concat=n=2:v=0:a=1[out]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(entrada), "-filter_complex", filtro,
         "-map", "[out]", "-ar", "48000", str(saida)], check=True)


# 1) prepara os loops de áudio (uma vez só)
for origem, destino in ((CHUVA, "chuva_loop.wav"), (FUNDO, "fundo_loop.wav")):
    if not Path(destino).exists():
        audio_loop_perfeito(origem, destino)

# 2) monta o vídeo final em um comando
alvo = DURACAO_MIN * 60
filtro = (
    f"[1:a]volume={VOL_CHUVA}[c];[2:a]volume={VOL_FUNDO}[f];"
    "[c][f]amix=inputs=2:duration=longest,loudnorm=I=-18:TP=-1.5[a]"
)
subprocess.run([
    "ffmpeg", "-y",
    "-stream_loop", "-1", "-i", VIDEO,
    "-stream_loop", "-1", "-i", "chuva_loop.wav",
    "-stream_loop", "-1", "-i", "fundo_loop.wav",
    "-filter_complex", filtro,
    "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
    "-t", str(alvo), "-movflags", "+faststart", SAIDA
], check=True)
print("Pronto:", SAIDA)