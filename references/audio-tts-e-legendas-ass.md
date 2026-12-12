# Áudio-primeiro, TTS, legendas karaokê ASS e auto-ducking

## Fluxo áudio-primeiro (agnóstico de provedor TTS)

Nunca chute a duração das cenas antes de gravar ou sintetizar a voz. Siga esta ordem fixa, independente do motor TTS ou gravador utilizado:

1. Gere ou grave a narração em formato sem perdas (`voz.wav`, 48 kHz ou 44,1 kHz).
2. Meça a duração real exata do arquivo com `ffprobe`:
   ```bash
   ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 voz.wav
   ```
3. Trave as durações das cenas no código da composição (HTML/GSAP ou Manim) a partir dos tempos reais medidos, somando respiros curtos (`0,3s` a `0,6s`) entre blocos.
4. Renderize o vídeo determinístico e só então execute o muxing final com o áudio.

## Alinhamento palavra a palavra e quebra de frases

- **Extração de timestamps:** use `faster-whisper` (`word_timestamps=True`) para fala em ritmo padrão, ou **WhisperX** (alinhamento forçado com `wav2vec2`) para fala rápida e narração densa, evitando desvio de 50 a 150 ms.
- **Segmentação legível:** quebre as legendas em pausas naturais e pontuação, formando blocos de **2 a 4 palavras** por tela. Nunca deixe uma palavra órfã isolada em uma segunda linha ou em um bloco de menos de `0,4s`.

## Legendas karaokê em ASS (`libass`, nunca `drawtext`)

Prefira arquivos `.ass` renderizados por `libass` em vez de empilhar filtros `drawtext` no FFmpeg. Para destaque progressivo palavra a palavra, use a tag `{\kf<centissegundos>}` (sempre em **centésimos de segundo**; ex.: `0,45s` equivale a `{\kf45}`):

```ass
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:02.35,Default,,0,0,420,,{\kf45}Render {\kf40}limpo {\kf50}por código
```

Queime as legendas respeitando as safe zones `9:16` (`1080x1920`) definidas em `references/pipeline-video-programatico-ffmpeg.md` (use `MarginV` >= `380` na base em `PlayResY: 1920`):

```bash
ffmpeg -y -i video.mp4 -vf "ass=legendas.ass:fontsdir=./fonts" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a copy video_legendado.mp4
```

## Auto-ducking (`sidechaincompress`) e normalização final

Abaixe a trilha musical automaticamente sempre que a voz entrar, preservando clareza e loudness final em `-14 LUFS`:

```bash
ffmpeg -y -i trilha.wav -i voz.wav \
  -filter_complex "[1:a]asplit=2[sc][mix];[0:a][sc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=250[bg];[bg][mix]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]" \
  -map "[aout]" -c:a aac -ar 48000 -b:a 192k mix_final.m4a
```

## Offsets explícitos para J-cuts e L-cuts

- **J-cut (áudio antecipa o corte visual):** inicie o áudio da cena seguinte `0,4s` a `0,8s` antes da troca de imagem.
- **L-cut (áudio atravessa o corte visual):** mantenha o áudio da cena anterior ativo sobre os primeiros `0,5s` a `1,0s` da cena seguinte.
- No FFmpeg, posicione cada faixa com `adelay=<ms>:all=1` (o flag `all=1` aplica o mesmo atraso em todos os canais estéreo sem dessincronizar esquerda e direita).
