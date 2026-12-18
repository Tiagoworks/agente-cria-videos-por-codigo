---
name: criar-videos-por-codigo
description: "Skill Agent Criar Vídeos por Código: programa e renderiza vídeos MP4, overlays transparentes (ProRes 4444/WebM alpha) e peças visuais por código (HTML/CSS/JS/GSAP/HyperFrames + FFmpeg, áudio-primeiro TTS/multi-voz/SFX, legendas ASS, Blender Python bpy/MCP, Three.js 3D, ManimCE, estilo Vox/mapas animados, Remotion e OG images/thumbnails via Satori/Playwright/sharp), com execução em etapas, decisões, gates e loops e linter determinístico. Acione para gerar ou renderizar vídeos por código, animações SVG/GSAP, overlays com canal alfa, cenas 3D em Blender/Three.js, vídeos dark/faceless ou estilo Vox programáticos, migrar Remotion ou criar thumbnails/cards por código. Não use para roteiros de vídeo curto (roteiros-de-video-curto), prompts de geradores de vídeo IA (prompts-para-geradores-de-video), design gráfico estático (design-grafico-e-direcao-de-arte) nem diagramas SVG estáticos (diagramas-visuais-html-svg). Otimizada para economia de janela de contexto (carregamento progressivo)."
---

# Vídeo programático e renderização por código

Produza e renderize vídeos MP4, overlays com fundo transparente e imagens estáticas **via código** com tempo determinístico em HTML/CSS/JS/GSAP + Chrome headless + FFmpeg, Blender Python (`bpy`) + MCP, Three.js offline, ManimCE e Satori/Playwright/sharp.

## Execução em Etapas com Gates e Loops

Execute todo projeto (vídeos MP4, overlays transparentes, cenas 3D/Manim, ajustes FFmpeg/ASS ou imagens programáticas) pelas **5 etapas obrigatórias abaixo**, calibrando o escopo de cada etapa à frente escolhida, com **decisão de rota**, **gate binário (`PASS`/`CORRIGIR`)** em cada etapa e **loop cirúrgico** somente na etapa reprovada (máximo **3 rodadas** por etapa):

### As 5 Etapas (Decisão -> Execução -> Gate -> Loop)

1. **Etapa 1: Ambiente, Decisão de Motor e Contrato**
   - **Ação:** cheque binários locais (`ffmpeg`, `ffprobe`, Playwright/Chromium, `blender`, `manim`, `latex`). Peça confirmação antes de instalar dependências pesadas ou acionar MCP remoto.
   - **Decisão de motor:**
     - Motion 2D/2.5D, UI, SVG, Dark/Vox, mapas, overlays transparentes -> **HTML/CSS/JS/GSAP + Chrome headless + FFmpeg** (`references/pipeline-video-programatico-ffmpeg.md` + `references/estilo-vox-mapas-e-engenharia-reversa.md`).
     - 3D cinematográfico, Geometry Nodes, malhas GLB/IA -> **Blender Python `bpy` / MCP** (`references/sub/video-3d-blender-python-mcp.md`).
     - Shaders GLSL ou 3D WebGL leve -> **Three.js offline** (`references/sub/video-3d-threejs-e-shaders.md`).
     - Provas matemáticas, gráficos e algoritmos didáticos -> **ManimCE** (`references/sub/videos-matematicos-manim.md`).
     - Thumbnails, OG images, cards em lote -> **Satori/Playwright/sharp** (`references/imagens-programaticas-por-codigo.md`).
   - **Contrato:** trave resolução (`1920x1080`, `1080x1920` ou `1080x1080`), `fps` (`30` ou `60`), safe zones, duração alvo (`target_duration`: quando o usuário não especificar duração, adote preferencialmente **`30s` ou `60s` (1 min)** conforme a densidade do conteúdo, evitando vídeos curtos demais de 12s-15s por padrão) e `window.__VIDEO_META__`.
   - **Gate 1 (`PASS`/`CORRIGIR`):** binários confirmados e contrato fechado. Se faltar binário, declare a limitação ou decida fallback antes de seguir.

2. **Etapa 2: Áudio-Primeiro, Multi-Vozes e Mapa de SFX (aplicável quando houver áudio/narração; em peças mudas ou estáticas, registre ausência de trilha no contrato e siga para a Etapa 3)**
   - **Ação:** carregue `references/audio-tts-e-legendas-ass.md`. Gere ou receba a narração (1 ou múltiplas vozes niveladas), meça durações reais com `ffprobe`, extraia timestamps palavra a palavra (`faster-whisper`/WhisperX) e mapeie arquivos da pasta local de SFX (`whoosh`, `pop`, `clique`) para os timestamps exatos dos eventos visuais.
   - **Gate 2 (Duração Real vs. Alvo, `PASS`/`CORRIGIR`):** todas as durações de cena ancoradas em medições reais de áudio (zero duração chutada). Após medir o `.wav` real com `ffprobe`, compare `audio_duration` com `target_duration` (`30s`, `60s` ou o tempo pedido). Se ficar fora de `±10%` (ou `±2s`), faça loop voltando para ajustar texto/pausas/ritmo e regenerar a narração antes de animar e renderizar.

3. **Etapa 3: Composição Determinística e Lint (`video_lint.py`)**
   - **Ação:** escreva a composição com relógio explícito (`t = frame / fps`, zero `setTimeout`/`setInterval`/`Date.now()`/`Math.random()` sem seed/`repeat: -1`). Quando o insumo vier de `roteiros-de-video-curto`, traduza diretamente as marcações `[CENA CITADA]`, `[SVG/MOTION]`, `[BLENDER 3D]`, `[POP-UP/MSG]` e `[SFX]` conforme `references/estilo-vox-mapas-e-engenharia-reversa.md`.
   - **Validação automática:** em composições HTML/CSS/JS, rode `python3 scripts/video_lint.py <arquivo_ou_pasta> --strict`.
   - **Gate 3 (`PASS`/`CORRIGIR`):** `0` erros bloqueantes no `video_lint.py` e fontes/ativos locais carregados. **Loop:** corrija cada erro reportado e rode o linter novamente até zerar.

4. **Etapa 4: Loop de QA Visual em Rascunho (Nunca renderizar às cegas)**
   - **Ação:** antes do render final em 1080p, gere evidência visual leve:
     - HTML/GSAP/Three.js: **contact sheet** dos quadros-chave (início/meio/fim de cada cena + `±0.1s` de cada corte) e rascunho em baixa resolução (`640x360` ou `540x960` a `15 fps`).
     - Blender `bpy`/MCP: render rápido da viewport/EEVEE em quadros-chave.
     - ManimCE: `manim -ql -s` (último quadro) e `manim -ql` (480p15).
   - **Decisão visual:** inspecione alinhamento, contraste, safe zones `9:16`, ausência de texto cortado, ausência de cena congelada e sincronia áudio-visual.
   - **Gate 4 (`PASS`/`CORRIGIR`):** visual e ritmo aprovados. **Loop:** se houver falha visual, volte cirurgicamente à Etapa 3, ajuste só a cena defeituosa e refaça o quadro de QA até `PASS`.

5. **Etapa 5: Render Final, Mixagem e Auditoria `ffprobe`**
   - **Ação:** exporte no destino exato: MP4 H.264 BT.709 (`yuv420p`, `+faststart`), overlay transparente (**MOV ProRes 4444** ou **WebM VP9 alpha**), GIF otimizado com loop count ou timeline editável (**OpenTimelineIO**). Aplique `sidechaincompress` + `loudnorm=I=-14:TP=-1.5:LRA=11` no áudio.
   - **Auditoria obrigatória:** execute `ffprobe` no arquivo final e confira `width`, `height`, `r_frame_rate`, `pix_fmt`, `color_space` e `duration`.
   - **Gate 5 (`PASS`/`CORRIGIR`):** metadados reais batem 100% com `window.__VIDEO_META__`. **Loop:** se algum metadado divergir (ex.: `pix_fmt` errado ou áudio cortado), corrija a linha FFmpeg e revalide antes de entregar.

## Mapa de Roteamento Progressivo

Carregue apenas os arquivos exigidos pela etapa e motor atuais (`references/` reúne as 5 referências principais mais frequentes; `references/sub/` guarda as 5 sub-referências especializadas para economia de janela de contexto), sem teto fixo quando o projeto combinar frentes:

| Arquivo | Quando abrir | O que você encontra lá dentro |
| :--- | :--- | :--- |
| `references/pipeline-video-programatico-ffmpeg.md` | Montar composição HTML/CSS/JS/GSAP, captura Playwright, FFmpeg (MP4, ProRes 4444, WebM alpha, GIF, OpenTimelineIO) ou validação `ffprobe`. | Regras de determinismo (base HyperFrames Apache-2.0), CSS SVG draw-on, safe zones `9:16`, captura double-rAF, `image2pipe`, `tmix`, overlays transparentes, GIF, `loudnorm` e `ffprobe`. |
| `references/estilo-vox-mapas-e-engenharia-reversa.md` | Codar vídeos Dark/Faceless, estilo Vox, mapas animados, print-para-motion, analisar vídeo referência longo ou integrar com `roteiros-de-video-curto`. | Ponte direta de `[CENA CITADA]`/`[SVG/MOTION]`/`[BLENDER 3D]`/`[POP-UP/MSG]`/`[SFX]`, blocos reutilizáveis (pop-ups, recortes, contadores), mapas MapLibre/CesiumJS, Print para Motion e amostra de 3 min para clonar ritmo. |
| `references/sub/video-3d-blender-python-mcp.md` | Criar ou automatizar animações 3D reais em Blender via Python (`bpy`) ou Blender MCP. | Setup Blender headless e Blender MCP (5.1+ / `dcc-mcp-blender`), cena determinística em `bpy`, Geometry Nodes, importação GLB/Polyhaven/malhas IA, QA por screenshot da viewport e render em chunks. |
| `references/audio-tts-e-legendas-ass.md` | Trabalhar com narração TTS (1 ou múltiplas vozes), pasta local de SFX, alinhamento palavra a palavra, legendas ASS ou auto-ducking. | Fluxo áudio-primeiro, multi-vozes niveladas, disparo de pasta de SFX por keyframe (`adelay` + `amix`), `faster-whisper`/WhisperX, karaokê ASS (`\kf`), `sidechaincompress` e J/L-cuts. |
| `references/gramatica-de-camera-e-storyboard.md` | Planejar paralaxe 2.5D, tempo mínimo de leitura, sincronia por BPM, morph de produto ou shot list em quadros. | Fatores `0.3x`/`1.0x`/`1.4x`, fórmula de permanência de texto, grade rítmica por BPM, morph contínuo e modelo de shot list em quadros. |
| `references/sub/video-3d-threejs-e-shaders.md` | Renderizar cenas 3D WebGL2/WebGPU e shaders GLSL offline para MP4 em Three.js. | Determinismo com `u_time = frame / fps`, APIs Three.js r186+ (`HDRLoader`, `AgXToneMapping`), setup headless com `preserveDrawingBuffer` e chunks retomáveis. |
| `references/sub/videos-matematicos-manim.md` | Criar animações matemáticas, provas visuais, gráficos dinâmicos ou algoritmos didáticos em Python. | Separação ManimCE vs. ManimGL, pré-checagem `manim`/`latex`, anti-sobreposição com `VGroup`, fluxo áudio-primeiro e CLI em 2 estágios (`-ql` -> `-qh`). |
| `references/imagens-programaticas-por-codigo.md` | Gerar PNG/WebP estáticos por código (OG images, thumbnails YouTube, cards sociais ou lotes com `sharp`). | Dimensões padrão, árvore de 4 motores (Satori, Playwright, híbrido IA + código, `sharp`), regras de fonte/contraste e checklist visual. |
| `references/sub/migracao-remotion-e-licenca.md` | Quando o usuário citar Remotion, Agent Skills do Remotion ou precisar migrar React/Remotion para HTML/GSAP/HyperFrames. | Esclarecimento da licença Remotion (> 3 pessoas), comparativo com HyperFrames Apache-2.0, mapa de migração (`<Sequence>`, `inputProps`, áudio) e `amix`. |
| `references/sub/renderizacao-mcp-remota.md` | Quando o usuário confirmar delegar render pesado para servidor MCP remoto (ex.: HyperFrames cloud/Lambda). | Isolamento de credenciais, consentimento de escopos, fallback local obrigatório e validação pós-render com `ffprobe`. |
| `scripts/video_lint.py` | Antes de renderizar qualquer composição HTML/CSS/JS/TS de vídeo programático (Etapa 3). | Linter Python 3 stdlib (`--json`, `--strict`): barra `setTimeout`/`setInterval`, `Date.now()`, `Math.random()` sem seed, `repeat: -1`, `fetch()`, `autoAlpha` em `.clip` raiz, WebGL sem `preserveDrawingBuffer` e ausência de `window.__seekFrame`. |

## Regras transversais e fronteiras

1. **Autonomia controlada:** confirme antes de instalar dependências pesadas (Chromium, Blender, LaTeX, Manim, FFmpeg) ou acionar render remoto via MCP.
2. **Entrega comprovada:** informe o caminho do arquivo final com o resumo literal do `ffprobe` (resolução, `r_frame_rate`, `pix_fmt`, `color_space`, `duration` e áudio), ou declare explicitamente a limitação do ambiente se o render local não puder rodar.
3. **Fronteiras de escopo:** roteiros verticais 9:16 e decupagem -> `roteiros-de-video-curto`; prompts cinematográficos para geradores de vídeo IA -> `prompts-para-geradores-de-video`; design gráfico estático/identidade -> `design-grafico-e-direcao-de-arte`; diagramas SVG estáticos -> `diagramas-visuais-html-svg`.
