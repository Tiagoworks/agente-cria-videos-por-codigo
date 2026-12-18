# Vídeo 3D em Blender Python (`bpy`) e Blender MCP

**Quando usar esta referência:** ao criar, automatizar ou renderizar cenas e animações 3D cinematográficas reais via scripts Python `bpy` ou via servidor **Blender MCP** (Blender 5.1+ / `dcc-mcp-blender`), incluindo iluminação física, Geometry Nodes e importação de malhas 3D geradas por IA.

**Referência principal:** `references/pipeline-video-programatico-ffmpeg.md`

- **Fora de escopo:** para shaders GLSL leves em WebGL2/Three.js, use `references/sub/video-3d-threejs-e-shaders.md`; para prompts de geradores de vídeo IA, redirecione para `prompts-para-geradores-de-video`.

## Decisão de modo: Headless `bpy` vs. Blender MCP

| Modo | Quando escolher | Como opera |
| :--- | :--- | :--- |
| **Headless CLI (`bpy`)** | Automação em lote, CI, render reproduzível sem interface gráfica aberta | Executa `blender --background --python cena.py` gerando sequência PNG e encodando via FFmpeg |
| **Blender MCP (5.1+ / `dcc-mcp-blender`)** | Iteração visual assistida por agente com inspeção ao vivo da viewport | Agente envia código `bpy` via MCP Streamable HTTP, puxa assets e válida cada passo via screenshot da viewport |

## Pré-checagem de ambiente

Antes de gerar scripts ou acionar MCP, confirme o binário local:

```bash
blender --version
```

Se o Blender não estiver instalado no ambiente, peça confirmação antes de instalar ou gere o script `cena.py` completo e validado sintaticamente (`python3 -m py_compile cena.py`) declarando que o render depende do executável local.

## Contrato determinístico de cena em `bpy`

Todo script `bpy` deve limpar a cena, fixar resolução/fps/quadros, configurar gerenciamento de cor (`AgX`) e produzir saída determinística (mesma seed de ruído e de Geometry Nodes):

```python
import bpy
import math

# 1. Reset limpo de cena
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# 2. Contrato de vídeo (9:16 vertical ou 16:9 horizontal)
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 150  # 5 segundos

# 3. Motor e cor (EEVEE para iteração rápida / Cycles para realismo)
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"

# 4. Saída PNG com canal alpha opcional (overlay sobre outro vídeo)
scene.render.film_transparent = False  # True para exportar overlay RGBA
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA" if scene.render.film_transparent else "RGB"
scene.render.filepath = "//frames/frame_"
```

## Importação de assets e malhas 3D geradas por IA

Em vídeos Dark/Faceless ou explicativos 3D, evite modelar do zero objetos complexos quando puder importar e animar proceduralmente:

1. **Malhas externas (`.glb`/`.gltf`):** importe modelos do Polyhaven, Sketchfab ou geradores 3D por IA (como TRELLIS.2 ou Neural4D):
   ```python
   bpy.ops.import_scene.gltf(filepath="/caminho/modelo.glb")
   ```
2. **Normalização de escala e pivô:** centralize a origem (`origin_set(type='ORIGIN_GEOMETRY')`), normalize a altura alvo em metros e aplique escala (`transform_apply(scale=True)`) antes de animar keyframes ou anexar Geometry Nodes.
3. **Iluminação 3 pontos ou HDRI local:** nunca deixe a cena com fundo cinza padrão; use `World` com HDRI local ou 3 luzes `AREA` (Key, Fill suave e Rim para recorte de silhueta).

## Animação de câmera e curvas suaves

- Anime câmera apontando para um `Empty` alvo via constraint `TRACK_TO` para manter o sujeito sempre enquadrado durante órbitas e aproximações.
- Use interpolação `BEZIER` com alças suaves (`AUTO_CLAMPED`) nos keyframes para evitar paradas secas robóticas.
- Em cenas com texto 3D ou objetos de destaque para vídeo `9:16`, respeite as safe zones documentadas em `references/pipeline-video-programatico-ffmpeg.md`.

## Loop de QA visual e render em chunks (Etapa 4 e Etapa 5)

Nunca rode Cycles em 1080p full sem aprovar a composição antes:

1. **QA rápido (Etapa 4):** renderize apenas quadros-chave (início, meio e fim da cena) em `50%` da resolução com `BLENDER_EEVEE_NEXT` (ou tire screenshot da viewport via Blender MCP) e valide enquadramento, iluminação, silhueta e safe zone:
   ```bash
   blender --background --python cena.py -- --qa-frames 1,75,150
   ```
2. **Render final em chunks (Etapa 5):** em cenas longas, renderize sequências de PNG por faixa de quadros (`-s 1 -e 90`, `-s 91 -e 180`) para poder retomar sem perda em caso de interrupção.
3. **Encodificação final via FFmpeg:** converta a sequência PNG em MP4 BT.709 (ou MOV ProRes 4444 se `film_transparent = True`) e valide obrigatoriamente com `ffprobe` seguindo `references/pipeline-video-programatico-ffmpeg.md`.
