# Relax Loop Builder

Script em Python que monta vídeos longos (1 a 3 horas) para canais de sons relaxantes e de sono. Ele pega **um clipe curto de vídeo**, **um áudio de chuva** e **um som de fundo**, repete tudo em loop e entrega um `.mp4` pronto para subir no YouTube.

Nasceu de um projeto real: um canal "dark" de sons relaxantes com cenas em primeira pessoa (POV), câmera parada e movimento mínimo.

> **Status:** projeto pessoal e experimental. Testado com um vídeo de 2 minutos. Versões longas (1h a 3h) devem ser conferidas por quem usar.

---

## O que ele faz

1. Cria versões "sem emenda" dos dois áudios, aplicando um crossfade entre o final e o começo de cada um (o loop não tem clique).
2. Repete o clipe de vídeo e os dois áudios até a duração desejada.
3. Mistura chuva e fundo com volumes diferentes e normaliza o volume final (`loudnorm`).
4. Junta tudo em um único `.mp4`, **sem recodificar o vídeo** (`-c:v copy`), o que deixa o processo rápido.

```
video_loop.mp4 ──┐  (repetido)
chuva.wav ───────┼─► crossfade ─┐
fundo.m4a ───────┘  (repetido)  ├─► mix + loudnorm ─► video_pronto.mp4
```

### Por que durações diferentes nos áudios?

Se a chuva tem 60s e o fundo tem 153s, os dois **não reiniciam juntos**. A combinação demora muito para se repetir, o que esconde o loop em vídeos de horas. Evite áudios com durações iguais ou múltiplas uma da outra.

---

## Requisitos

- Windows, macOS ou Linux (os exemplos de instalação abaixo são para Windows)
- [Python 3.9+](https://www.python.org/downloads/)
- [FFmpeg](https://ffmpeg.org/) (inclui o `ffprobe`)

Testado com Python 3.12 e FFmpeg 9.1 no Windows.

---

## Instalação (Windows)

### 1. Instalar o FFmpeg

No PowerShell:

```powershell
winget install Gyan.FFmpeg
```

> O nome do pacote é `Gyan.FFmpeg`. `Gyan.dev` é o nome do site e não funciona no `winget`.

**Feche e abra o terminal de novo** (o PATH só atualiza em um terminal novo). Se não quiser fechar, rode:

```powershell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
```

Confirme:

```powershell
ffmpeg -version
ffprobe -version
```

### 2. Instalar o Python

```powershell
winget install Python.Python.3.12
```

Abra um terminal novo e confirme:

```powershell
python --version
```

Se aparecer a mensagem da Microsoft Store em vez da versão:

- tente `py --version` (e use `py montar.py` nos comandos abaixo), ou
- desative o atalho em **Configurações → Aplicativos → Configurações avançadas de aplicativos → Aliases de execução de aplicativo**, desligando `python.exe` e `python3.exe`.

### macOS / Linux

```bash
# macOS (Homebrew)
brew install ffmpeg python

# Debian/Ubuntu
sudo apt install ffmpeg python3
```

---

## Estrutura de pastas

Crie uma pasta por vídeo e coloque os três arquivos junto com o script:

```
meu-video/
├── montar.py
├── video_loop.mp4      # clipe curto (10 a 30s)
├── chuva.wav           # som de chuva (30s ou mais)
└── fundo.m4a           # música ou som relaxante de fundo
```

Os nomes são configuráveis no começo do `montar.py`. Pode usar `.wav`, `.mp3` ou `.m4a` nos áudios.

---

## Como usar

### Passo 1: configurar

Edite as variáveis no começo do `montar.py`:

```python
VIDEO = "video_loop.mp4"
CHUVA = "chuva.wav"
FUNDO = "fundo.m4a"
SAIDA = "video_pronto.mp4"

DURACAO_MIN = 2          # duração em MINUTOS
VOL_CHUVA = 1.0
VOL_FUNDO = 0.5          # fundo mais baixo que a chuva
XFADE = 3                # segundos de crossfade na emenda do áudio
```

> **Atenção:** `DURACAO_MIN` é em **minutos**. 60 = 1 hora, 180 = 3 horas.

### Passo 2: rodar o teste curto

Sempre comece com `DURACAO_MIN = 2`:

```powershell
cd "caminho\da\pasta"
python montar.py
```

Na primeira execução ele cria `chuva_loop.wav` e `fundo_loop.wav`. Nas próximas, esses arquivos são reaproveitados.

### Passo 3: conferir o resultado

Abra o `video_pronto.mp4` e verifique:

- **Emenda da chuva:** ouça o ponto em que ela reinicia (ex.: aos 60s). Há clique ou corte?
- **Emenda do vídeo:** assista ao ponto em que o clipe reinicia. Há pulo ou piscada?
- **Volume:** a chuva está à frente e o fundo mais baixo? Ajuste `VOL_FUNDO` (0.3 mais baixo, 0.7 mais alto).
- **Final do arquivo:** a duração é a esperada e o fim está normal?

### Passo 4: gerar a versão longa

Só depois de passar no teste curto, ajuste `DURACAO_MIN` (60, 120, 180) e rode de novo.

Tamanho aproximado do arquivo: depende do clipe. Com um clipe de ~3,6 MB para 10s, espere algo na ordem de **1,3 GB por hora**. Confira o espaço em disco antes.

---

## Dicas para preparar os arquivos

### Vídeo (clipe em loop)
- 10 a 30 segundos, câmera **parada**, movimento mínimo (fogo, chuva no vidro, névoa).
- O último frame deve ser quase igual ao primeiro. Prompts do tipo "last frame matches first frame" ajudam, mas **não garantem**: confira sempre.
- Se a emenda piscar, aplique um crossfade de cerca de 1s no clipe em um editor (DaVinci Resolve, CapCut) e exporte de novo.
- Mãos e páginas de livro costumam deformar em vídeo gerado por IA. Cenas com menos elementos pequenos em movimento fecham melhor o loop.

### Áudio
- Prefira **WAV** (sem perda) quando possível.
- Evite trovões e picos de volume: em loop curto eles repetem a cada ciclo e viram padrão.
- Use durações diferentes e não múltiplas para chuva e fundo.
- O áudio precisa ter **mais de `4 × XFADE` segundos** (12s com o padrão de 3s).

---

## Solução de problemas

| Problema | Causa provável | Solução |
|---|---|---|
| `ffmpeg não é reconhecido` | PATH não atualizado | Feche e abra o terminal, ou rode o comando de atualização do PATH acima |
| `Python was not found; run without arguments to install from the Microsoft Store` | Atalho da Microsoft Store | Use `py`, ou desative o alias do `python.exe` |
| `FileNotFoundError` ao rodar | Nome do arquivo diferente do configurado | Renomeie os arquivos ou ajuste `VIDEO`, `CHUVA`, `FUNDO` |
| `... é curto demais para crossfade` | Áudio com menos de 12s | Use um áudio mais longo ou reduza `XFADE` |
| Emenda de áudio com clique | Áudio muito curto ou com mudança brusca no ponto de corte | Aumente `XFADE` ou gere um áudio mais uniforme |
| Vídeo pisca a cada loop | Primeiro e último frame diferentes | Corrija o clipe com crossfade em um editor |
| Mudou o áudio e nada mudou no resultado | `chuva_loop.wav` / `fundo_loop.wav` antigos foram reaproveitados | Apague os dois `*_loop.wav` e rode de novo |

---

## Limitações conhecidas

- **Não corrige a emenda do vídeo.** Isso depende do clipe de entrada.
- O script usa `-c:v copy`. Se o YouTube ou um player reclamar do arquivo, a alternativa é recodificar trocando por `-c:v libx264 -preset veryfast -crf 26 -pix_fmt yuv420p` (mais lento, arquivo menor).
- Sem argumentos de linha de comando: a configuração é feita editando o arquivo.
- Não gera os sons nem as imagens, apenas monta o que você já criou.

---

## Ideias para evoluir

- [ ] Argumentos de linha de comando (`--horas 3 --pasta cabana`)
- [ ] Validações com mensagens claras (FFmpeg instalado, arquivos existentes)
- [ ] Fade-in e fade-out no início e no fim
- [ ] Crossfade automático do vídeo (`xfade`)
- [ ] Vários sons de chuva/fundo com início aleatório
- [ ] Testes automatizados com `pytest` e mídia sintética gerada pelo próprio FFmpeg
- [ ] Registro automático do que foi produzido (catálogo em CSV)

---

## Publicando no YouTube

- Para enviar vídeos com mais de 15 minutos, a conta pode precisar de verificação por telefone. Confira as regras atuais no suporte do YouTube.
- O YouTube pode pedir que você marque conteúdo realista gerado ou alterado por IA. Verifique as opções no envio.
- Evite prometer efeitos de saúde nos títulos (cura de insônia, alívio de ansiedade).
- Produzir muitos vídeos quase idênticos pode ser tratado como conteúdo repetitivo. Varie cenário, luz e composição.

---

## Aviso sobre licenças

Este repositório contém **apenas o código**. As músicas, os sons e as imagens/vídeos gerados por ferramentas de IA têm termos próprios. Antes de monetizar, leia a licença do plano que você usa em cada ferramenta (planos gratuitos costumam ser só para uso não comercial).

**Não suba arquivos de mídia neste repositório.**

---

## `.gitignore` sugerido

```gitignore
# Mídia
*.mp4
*.mov
*.wav
*.mp3
*.m4a
*.aac

# Temporários do projeto
*_loop.wav
lista_audios.txt

# Python
__pycache__/
*.pyc
.venv/
```

---

## Contribuindo

Sugestões e correções são bem-vindas via issue ou pull request. Descreva o problema, o sistema operacional e a versão do FFmpeg (`ffmpeg -version`).

## Licença

Escolha uma licença antes de publicar (por exemplo, MIT) e adicione o arquivo `LICENSE` à raiz do repositório.
