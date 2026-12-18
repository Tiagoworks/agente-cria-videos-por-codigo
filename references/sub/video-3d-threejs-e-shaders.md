# Vídeo 3D offline com Three.js e shaders GLSL

**Quando usar:** ao renderizar cenas 3D e shaders GLSL offline para vídeo MP4 com Three.js e WebGL2.

**Referência principal:** `references/pipeline-video-programatico-ffmpeg.md`

Renderize cenas 3D e shaders GLSL offline para vídeo MP4 em Three.js.

- **Fora de escopo:** delegue cenas 3D interativas em sites (`OrbitControls`, raycasting, eventos de mouse) para `criar-sites-e-web-apps` e vistas isométricas ou diagramas explodidos estáticos para `diagramas-visuais-html-svg`.

## Determinismo de quadro em Three.js e WebGL2

- **Proibir relógio real:** nunca use `THREE.Clock()`, `Date.now()` ou `requestAnimationFrame` livre para dirigir animações no modo render.
- **Render síncrono por quadro:** atualize `u_time = frame / fps` nos uniformes dos shaders, avalie curvas de câmera/malhas diretamente a partir de `t` e chame `renderer.render(scene, camera)` de forma síncrona dentro de `window.__seekFrame(frame, fps)`.

## APIs atuais de Three.js (r186+)

- **WebGL2 ou WebGPU:** o suporte a WebGL 1 foi removido; construa materiais e shaders para WebGL2 (GLSL ES 3.00 quando necessário) ou WebGPU.
- **Carregamento HDR atualizado:** substitua o antigo `RGBELoader` por `HDRLoader` para mapas de ambiente `.hdr`.
- **Tone mapping explícito:** declare sempre o operador de tone mapping no renderer (`THREE.ACESFilmicToneMapping` ou `THREE.AgXToneMapping`) com `toneMappingExposure` fixo para evitar estouro de brilho entre cenas.

## Setup de captura headless

Configure o renderer para captura limpa em Chrome headless (reaproveitando as flags ANGLE de `references/pipeline-video-programatico-ffmpeg.md`):

```js
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  preserveDrawingBuffer: true,
  alpha: false, // mude para true em overlays transparentes
});
renderer.setPixelRatio(1);
renderer.setSize(width, height, false);
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.0;
```

- Sempre chame `camera.updateProjectionMatrix()` após alterar `fov`, `aspect`, `near` ou `far`.
- Ao atualizar matrizes de `InstancedMesh` em movimento, chame `mesh.computeBoundingSphere()` (ou defina `frustumCulled = false` se o volume mudar drasticamente) para evitar desaparecimento súbito por frustum culling incorreto.

## Render retomável em chunks e segurança visual

- **Chunks retomáveis:** em vídeos 3D longos ou pesados, divida o render em blocos fixos (ex.: 2 segundos por chunk em `chunk_000.mp4`, `chunk_001.mp4`), pule chunks já finalizados ao retomar e una tudo sem re-encode via FFmpeg `concat` demuxer:
  ```bash
  ffmpeg -y -f concat -safe 0 -i chunks.txt -c copy output_3d.mp4
  ```
- **Segurança visual em shaders:** limite flashes, estrobos e alternâncias de alta luminância em áreas grandes a `<= 3 Hz` para evitar risco de fotossensibilidade.
