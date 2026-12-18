# Estilo Vox, vídeos Dark/Faceless, mapas animados e engenharia reversa

**Quando usar esta referência:** ao transformar um roteiro Dark/Faceless (incluindo saídas da skill `roteiros-de-video-curto`) em vídeo programático estilo Vox/documental, animar mapas geográficos, converter um print de referência em motion ou extrair o ritmo visual de um vídeo de referência sem desperdiçar tokens.

## Ponte direta com `roteiros-de-video-curto` (Tabela de tradução)

Quando receber um roteiro decupado em 5 colunas (`Tempo | Fala | Texto na Tela | Visual/B-Roll | Áudio/SFX`), mapeie cada marcação diretamente para um componente determinístico na timeline:

| Tag no roteiro | Componente programático correspondente | Motor / Técnica |
| :--- | :--- | :--- |
| `[POP-UP/MSG]` | Balão de notificação, card de WhatsApp/iMessage, alerta ou etiqueta de dado com entrada elástica (`back.out(1.4)`) | HTML/CSS + GSAP (ou overlay transparente ProRes 4444) |
| `[SVG/MOTION]` | Ícone vetorial, gráfico de barras/linha, seta desenhada em CSS (`stroke-dashoffset`) ou stickman/esquema animado | SVG inline + CSS/GSAP determinístico |
| `[BLENDER 3D]` | Objeto 3D rotacionando, câmera em órbita ou metáfora espacial renderizada como clipe `.mp4`/`.mov` alpha e composta na timeline | Blender `bpy`/MCP (`references/sub/video-3d-blender-python-mcp.md`) |
| `[CENA CITADA]` | Recorte de vídeo, print de notícia, trecho de documento ou foto com marca-texto animado (`clip-path: inset(...)`) e moldura documental | `<video>` servido via HTTP `Range` ou `<img>` + zoom suave GSAP |
| `[SFX: ...]` | Efeito sonoro local (`whoosh`, `pop`, `clique`, `teclado`) disparado exatamente no timestamp `t` da entrada visual | Pasta local de SFX + `adelay` no FFmpeg (`references/audio-tts-e-legendas-ass.md`) |

## Estética Vox / Documental em código (Blocos reutilizáveis)

Em vez de construir cada cena do zero, monte uma biblioteca de blocos modulares determinísticos (padrão inspirado no catálogo de blocos do HyperFrames):

1. **Destaque numérico com `tabular-nums`:** números grandes (`95%`, `200.000`, `3,4x`) com contador animado via `gsap.to(obj, { val: alvo, roundProps: "val" })` e `font-variant-numeric: tabular-nums` para zero tremor horizontal.
2. **Recorte de jornal/documento com marca-texto:** fundo de papel levemente texturizado (pré-renderizado em canvas offscreen, nunca filtro pesado por quadro), recorte com sombra dupla suave e barra amarela/vermelha revelada da esquerda para a direita via `scaleX` com `transform-origin: left`.
3. **Cards escalonados (stagger) com foco (spotlight):** grade de 3 a 4 cards onde todos entram escalonados (`stagger: 0.12`) e, na hora da fala sobre um item específico, os demais caem para `opacity: 0.25` enquanto o foco sobe para `scale: 1.05`.
4. **Seta e linha SVG com draw-on rápido em CSS:** inicialize `stroke-dasharray` e `stroke-dashoffset` direto no CSS antes do quadro `0` e anime apenas `strokeDashoffset: 0` no GSAP para manter seeks instantâneos no headless.

## Mapas animados em código (MapLibre, GeoJSON e CesiumJS)

Para cenas geográficas, fronteiras, rotas e voos estilo documentário:

- **Mapas 2D/2.5D leves (SVG + GeoJSON ou MapLibre GL):** use **SVG + GeoJSON** (via D3 `geoMercator`) para silhuetas limpas, preenchimento de países/estados e rotas tracejadas sem depender de tiles externos durante o render. Quando precisar de ruas e relevo reais, use **MapLibre GL** com `preserveDrawingBuffer: true` e aguarde o evento `idle` após cada `jumpTo()` antes de capturar o quadro.
- **Voos 3D geográficos (CesiumJS):** para mergulhos de satélite até uma cidade ou monumento, sincronize a câmera do CesiumJS de forma determinística por quadro (`t = frame / fps`) e valide no Loop de QA (Etapa 4) que todos os tiles terminaram de carregar antes da captura.

## Técnica: Print / Referência estática para Motion

Quando o usuário fornecer um print de interface, gráfico, post do Pinterest ou layout de referência para virar animação:

1. **Decomponha em camadas estáticas:** separe fundo, container/card, tipografia, ícones e elementos interativos (cursor, barra de busca, badge).
2. **Recrie em HTML/CSS fiel primeiro (quadro estático):** valide visualmente o print gerado contra a referência antes de adicionar qualquer movimento.
3. **Aplique coreografia com intenção:** anime na ordem de leitura (container -> título -> dado principal -> detalhe/cursor), garantindo permanência mínima de leitura (`references/gramatica-de-camera-e-storyboard.md`).

## Engenharia reversa econômica de vídeo referência (Regra dos 3 minutos)

Ao receber um vídeo longo de referência (ex.: 15 a 30 minutos) para replicar ritmo de edição, paleta e padrão visual sem desperdiçar contexto/tokens:

1. **Fatie apenas uma amostra de 3 minutos** representativa (ex.: `00:00` a `01:30` para gancho/introdução + `05:00` a `06:30` para desenvolvimento) com FFmpeg:
   ```bash
   ffmpeg -y -ss 00:00:00 -t 90 -i ref.mp4 -vf "fps=0.5,scale=640:-2" amostra_intro_%03d.png
   ```
2. **Extraia o DNA estrutural:** duração média de plano (em segundos), paleta dominante (3 cores HEX), estilo de legenda/destaque numérico, frequência de mudanças visuais (pattern interrupts) e tipos de transição.
3. **Converta em tokens e presets:** salve paleta, fontes locais e curvas GSAP em um bloco de configuração único para reutilizar em toda a série sem reanalisar o vídeo original.
