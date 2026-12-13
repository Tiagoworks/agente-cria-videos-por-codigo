---
name: criar-videos-por-codigo
description: "Agent Skill de vídeo programático e geração de imagens por código. Acione automaticamente quando o usuário pedir para programar ou renderizar vídeos em HTML, CSS, JS e GSAP para MP4 via Chrome headless e FFmpeg, áudio-primeiro com TTS, legendas karaokê ASS e auto-ducking, vídeo 3D e shaders offline em Three.js, animações matemáticas com ManimCE, migrar projetos de Remotion ou gerar imagens programáticas por código (OG images em PNG/WebP, thumbnails e cards sociais via Satori, Playwright ou sharp). Não acione para escrever prompts de geração ou edição de vídeo por IA (prompts-para-geradores-de-video), prompts de geradores de imagem IA (criador-de-prompts-para-ia), animações interativas ou cenas 3D de sites (criar-sites-e-web-apps), edição manual em editores visuais nem diagramas técnicos em SVG (diagramas-visuais-html-svg)."
license: Apache-2.0
metadata:
  author: Tiagoworks
  url: https://github.com/Tiagoworks
  group: video
  version: 2.1.0
  sources:
    - "heygen-com/hyperframes (HeyGen, Apache-2.0)"
    - "remotion-dev/skills (referência comparativa de migração)"
    - "AbubakrChan/product-launch-motion (MIT)"
    - "Moessif/code-video-showcase (MIT)"
    - "kostja94/social-cards-skills (MIT)"
    - "adithya-s-k/manim_skill (MIT)"
    - "Yusuke710/manim-skill (MIT)"
    - "CloudAI-X/threejs-skills (MIT)"
  contextual_resources:
    - path: references/pipeline-video-programatico-ffmpeg.md
      triggers: ["vídeo programático", "renderizar vídeo", "renderização de vídeo", "renderização mp4", "renderizar mp4", "mp4 programático", "vídeo em mp4", "exportar mp4", "ffmpeg", "ffprobe", "gsap vídeo", "timeline de vídeo", "timeline gsap", "motion graphics em código", "chrome headless", "fps do vídeo", "vídeo explicativo em código", "timelapse programático", "shorts mp4 programático", "vídeo transparente", "alpha video", "vp9 alpha", "prores 4444", "motion blur ffmpeg", "tmix"]
    - path: references/migracao-remotion-e-licenca.md
      triggers: ["remotion", "migrar remotion", "migração remotion", "licença remotion", "remotion sequence", "remotion interpolate", "react video remotion"]
    - path: references/renderizacao-mcp-remota.md
      triggers: ["hyperframes mcp", "renderização remota", "renderização remota mcp", "renderização na nuvem"]
    - path: references/gramatica-de-camera-e-storyboard.md
      triggers: ["paralaxe 2.5d", "shot list gsap", "storyboard programático", "tempo de leitura vídeo", "ritmo bpm vídeo", "coreografia de produto gsap"]
    - path: references/imagens-programaticas-por-codigo.md
      triggers: ["satori", "resvg-js", "og image", "imagem og", "open graph image", "thumbnail por código", "capa programática", "imagem programática", "imagens programáticas", "gerar imagem por código", "social card png", "card social em png", "carrossel instagram em png", "tipografia sobre imagem ia", "playwright screenshot png", "gerar thumbnails em lote", "sharp imagem", "webp programático", "geração em lote png"]
    - path: references/audio-tts-e-legendas-ass.md
      triggers: ["legendas karaokê", "legenda ass", "karaokê ass", "ducking de áudio", "sidechaincompress", "áudio programático", "tts para vídeo", "narração sincronizada", "mixagem de vídeo ffmpeg", "j-cut ffmpeg", "l-cut ffmpeg", "whisperx", "faster-whisper"]
    - path: references/video-3d-threejs-e-shaders.md
      triggers: ["vídeo 3d", "vídeo three.js", "renderizar three.js", "shader em vídeo", "vídeo glsl", "animação 3d mp4", "three.js mp4", "webgl para vídeo", "webgl vídeo"]
    - path: references/videos-matematicos-manim.md
      triggers: ["manim", "manimce", "vídeo matemático", "animação matemática", "vídeo didático python", "animação de equação", "vídeo estilo 3blue1brown", "3b1b"]
---

# Vídeo programático e renderização por código

Produza e renderize vídeos e imagens estáticas **via código** em HTML/CSS/JS/GSAP + Chrome headless + FFmpeg, Three.js offline, ManimCE e Satori/Playwright/sharp. Para escrever prompts cinematográficos ou direção de câmera para geradores de vídeo IA, redirecione para `prompts-para-geradores-de-video`.

## Arquitetura de vídeo programático

1. **Tempo determinístico:** controle toda animação por um relógio explícito (por exemplo, `gsap.timeline({ paused: true })` avançado por quadro exato em `t = frame / fps`). Nunca dependa de `setTimeout`, `setInterval` ou `requestAnimationFrame` livre durante a renderização.
2. **Canvas e ativos fixos:** declare resolução (`1920x1080`, `1080x1920` ou `1080x1080`), taxa de quadros (`30` ou `60 fps`), duração total em segundos/quadros e aguarde o carregamento completo de fontes e imagens antes de capturar o quadro `0`.
3. **Núcleo local e portátil:** mantenha a composição 100% renderizável localmente com Chrome headless + FFmpeg, isolando qualquer renderização remota (MCP) como acelerador opcional.

## Ordem de execução, autonomia e entrega

1. **Cheque binários locais:** confirme disponibilidade de `ffmpeg`, `ffprobe`, navegador headless (Playwright/Chromium), `manim` ou `latex` conforme a frente antes de gerar scripts.
2. **Escolha o motor e carregue a referência:** selecione o pipeline adequado (HTML/GSAP, Three.js, ManimCE ou Satori/Playwright/sharp).
3. **Rode QA em rascunho:** valide quadros-chave (contact sheet) e rascunho em baixa resolução antes do render final.
4. **Renderize o arquivo final e valide com `ffprobe`:** execute a codificação final e inspecione os metadados reais do vídeo gerado (ou abra o PNG/WebP final para inspeção visual).
5. **Autonomia:** peça confirmação explícita do usuário antes de instalar dependências pesadas (Chromium, LaTeX, Manim, FFmpeg) ou acionar renderização remota via MCP.
6. **Entrega:** informe o caminho exato do arquivo gerado junto com o resumo literal do `ffprobe` (resolução, `r_frame_rate`, `pix_fmt`, `color_space`, `duration` e áudio), ou declare a limitação explicitamente se o ambiente não permitir renderização local.

## Carregamento contextual de referências

- Para estruturar timeline GSAP, contrato de captura quadro a quadro, codificação FFmpeg e validação `ffprobe`, carregue `references/pipeline-video-programatico-ffmpeg.md`.
- Para comparar com Remotion, entender `remotion-best-practices` ou migrar composições React/Remotion para HTML/GSAP, carregue `references/migracao-remotion-e-licenca.md`.
- Para configurar renderização remota opcional via conector MCP sem vazar credenciais, carregue `references/renderizacao-mcp-remota.md`.
- Para paralaxe 2.5D em CSS/GSAP, fórmula de tempo de leitura/BPM, morph de produto e shot list em quadros para timeline programática, carregue `references/gramatica-de-camera-e-storyboard.md`.
- Para gerar imagens estáticas programáticas por código (OG images, thumbnails e cards sociais via Satori, Playwright ou pipeline híbrido IA + código), carregue `references/imagens-programaticas-por-codigo.md`.
- Para fluxo áudio-primeiro com TTS, alinhamento palavra a palavra, legendas karaokê ASS e auto-ducking com `sidechaincompress`, carregue `references/audio-tts-e-legendas-ass.md`.
- Para renderizar cenas 3D e shaders GLSL offline em Three.js para MP4, carregue `references/video-3d-threejs-e-shaders.md`.
- Para criar vídeos matemáticos e didáticos em Python com Manim Community Edition (ManimCE), carregue `references/videos-matematicos-manim.md`.
