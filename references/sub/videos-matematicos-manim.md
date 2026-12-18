# Vídeos matemáticos e didáticos com ManimCE

**Quando usar:** ao criar animações matemáticas, provas visuais, gráficos dinâmicos e vídeos didáticos com ManimCE.

**Referência principal:** `references/pipeline-video-programatico-ffmpeg.md`

Crie animações matemáticas, provas visuais, gráficos dinâmicos e vídeos didáticos em Python com **Manim Community Edition (ManimCE)**.

- **Fora de escopo:** delegue diagramas matemáticos ou gráficos estáticos em SVG para `diagramas-visuais-html-svg`.

## Separação estrita de API (ManimCE vs. ManimGL)

Nunca misture a sintaxe do ManimCE com a do ManimGL (repositório original de 3Blue1Brown), pois classes e animações divergem:

- **Use sempre ManimCE:** `from manim import *`, CLI `manim`, classe base `Scene` e animações `Create()`, `Write()`, `Transform()`, `ReplacementTransform()`.
- **Proibido misturar ManimGL:** não use `from manimlib import *`, `ShowCreation()` ou flags exclusivas de `manimgl`.

## Pré-checagem de ambiente e textos

1. Valide o ambiente antes de gerar scripts com `manim --version`.
2. Se o vídeo precisar de equações (`MathTex` ou `Tex`), confirme a presença de `latex` e `dvisvgm` no PATH.
3. Quando não houver fórmulas matemáticas, use `Text()` em vez de `Tex()` para eliminar a dependência pesada de LaTeX e acelerar a compilação.
4. Sempre escreva strings raw (`r"..."`) em `MathTex(r"\int_0^\infty e^{-x^2}\,dx")` para evitar conflito com sequências de escape do Python.

## Anti-sobreposição, legibilidade e fluxo áudio-primeiro

- **Layout estruturado:** agrupe elementos com `VGroup(...).arrange(DOWN, buff=0.5)` e posicione rótulos relativos com `.next_to(alvo, RIGHT, buff=0.3)`.
- **Limite horizontal:** garanta que nenhum objeto ultrapasse a área segura da tela aplicando `.scale_to_fit_width(min(obj.width, config.frame_width - 1))` quando necessário.
- **Limpeza entre conceitos:** remova ou transforme objetos antigos com `FadeOut(...)` ou `ReplacementTransform(antigo, novo)` antes de introduzir o próximo conceito, evitando acúmulo de equações sobrepostas.
- **Fluxo áudio-primeiro:** quando houver narração, gere o áudio e meça cada trecho com `ffprobe` (veja `references/audio-tts-e-legendas-ass.md`) para ajustar `run_time` e `self.wait(...)` ao tempo real da fala.

## Fluxo CLI em dois estágios

1. **Iteração rápida com cache ativo:** mantenha `config.disable_caching = False` e valide layout e sobreposição em baixa resolução (`-ql`, 480p15) ou apenas o último quadro estático (`-s`):
   ```bash
   manim -ql -s cena.py MinhaCena
   manim -ql cena.py MinhaCena
   ```
2. **Render final:** somente após aprovar legibilidade, margens e ritmo no rascunho, exporte em alta resolução (`-qh` para 1080p60 ou `-qk` para 4K60):
   ```bash
   manim -qh cena.py MinhaCena
   ```
