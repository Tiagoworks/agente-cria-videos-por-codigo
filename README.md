# Vídeo programático e renderização por código

Skill Agent Criar Vídeos por Código: programa e renderiza vídeos MP4, overlays transparentes (ProRes 4444/WebM alpha) e peças visuais por código (HTML/CSS/JS/GSAP/HyperFrames + FFmpeg, áudio-primeiro TTS/multi-voz/SFX, legendas ASS, Blender Python bpy/MCP, Three.js 3D, ManimCE, estilo Vox/mapas animados, Remotion e OG images/thumbnails via Satori/Playwright/sharp), com execução em etapas, decisões, gates e loops e linter determinístico. Otimizada para economia de janela de contexto (carregamento progressivo).

**Tipo:** Skill Agent (opera em etapas obrigatórias com gates de validação e carregamento progressivo de referências para economizar janela de contexto).

## Novidades do fluxo atual

- **Execução em 5 etapas com gates e loops:** todo projeto (vídeos multi-cena, Dark/Vox, 3D/Blender, overlays transparentes, áudio-primeiro ou imagens programáticas) segue o fluxo em 5 etapas com decisão de motor, gate binário (`PASS`/`CORRIGIR`) e loop cirúrgico apenas na etapa reprovada (máximo 3 rodadas por etapa).
- **Predefinições de duração `30s` e `60s` + Gate de Duração Real vs. Alvo:** quando o usuário não informar duração, o contrato da Etapa 1 adota **`30s` ou `60s` (1 min)** conforme a densidade do conteúdo. Na Etapa 2, o `.wav` real medido no `ffprobe` precisa ficar dentro de `±10%` (ou `±2s`) de `target_duration` antes de animar e renderizar.
- **Fallback de captura via CDP direto sem Playwright:** quando `chromium` está instalado sem `playwright`, a captura determinística pode rodar via CDP direto (`Page.setDocumentContent`, `Runtime.evaluate` em `window.__seekFrame` e `Page.captureScreenshot` via `image2pipe` para o FFmpeg), inclusive em ambientes sandbox onde `127.0.0.1` é bloqueado.
- **Linter determinístico (`scripts/video_lint.py`):** valida regras de determinismo, contrato de busca por quadro e armadilhas de captura headless antes do render.

## Estrutura da skill

Total: 16 arquivos (5 referências principais em `references/` e 5 sub-referências especializadas em `references/sub/`).

- `SKILL.md`
- `LICENSE.md`
- `README.md`
- `.gitignore`
- `references/pipeline-video-programatico-ffmpeg.md`
- `references/estilo-vox-mapas-e-engenharia-reversa.md`
- `references/sub/video-3d-blender-python-mcp.md`
- `references/audio-tts-e-legendas-ass.md`
- `references/gramatica-de-camera-e-storyboard.md`
- `references/sub/video-3d-threejs-e-shaders.md`
- `references/sub/videos-matematicos-manim.md`
- `references/imagens-programaticas-por-codigo.md`
- `references/sub/migracao-remotion-e-licenca.md`
- `references/sub/renderizacao-mcp-remota.md`
- `scripts/video_lint.py`
- `licenca/LICENSE.md`

## Licença

Esta skill utiliza a licença **Apache-2.0** (com atribuições de terceiros e modificações por Tiagoworks). Consulte `licenca/LICENSE.md`.
