# Pipeline de vídeo programático em HTML, GSAP e FFmpeg

*Derivado de heygen-com/hyperframes (Apache-2.0); modificado por Tiagoworks.*

**Quando usar esta referência:** ao montar composição determinística HTML/CSS/JS/GSAP, captura headless em Playwright, codificação FFmpeg (MP4 BT.709, overlays transparentes ProRes 4444/WebM alpha, GIF com loop count, timeline OpenTimelineIO) ou auditoria obrigatória com `ffprobe`.

## Regras agnósticas de determinismo Web e GSAP

Qualquer variação ligada ao relógio do sistema ou à rede produz quadros inconsistentes entre execuções. Siga estas regras em toda composição:

- **Proibir fontes de tempo e aleatoriedade não determinísticas:** nunca use `Date.now()`, `performance.now()`, `Math.random()` sem PRNG com seed fixa (ex.: Mulberry32), `fetch()` durante a captura de quadros ou `repeat: -1` em tweens GSAP (defina contagem finita de repetições compatível com a duração).
- **Relógio virtual opcional (para libs sem `.seek()`):** em cenas Canvas, WebGL ou Lottie que leem `performance.now()` ou `requestAnimationFrame` internamente, injete um shim de relógio virtual via `addInitScript` que preserve primeiro `window.__nativeRAF = window.requestAnimationFrame.bind(window)` antes de sobrescrever `window.requestAnimationFrame` e `performance.now`, enfileirando os callbacks virtuais para disparar exatamente no tempo `t = frame / fps` a cada passo da captura.
- **Zero conflito de `transform`:** não aplique `transform` em CSS no mesmo elemento animado pelo GSAP; deixe o GSAP controlar integralmente posição, escala e rotação.
- **Nunca animar visibilidade no container `.clip` raiz:** não anime `display`, `visibility` ou `autoAlpha` no container `.clip` raiz da cena; aplique a guarda de opacidade/visibilidade sempre no elemento filho interno (ex.: `.clip > .cena-conteudo`) para preservar layout, medição e fluxo da timeline.
- **SVG draw-on inicializado em CSS:** defina `stroke-dasharray` e `stroke-dashoffset` no CSS antes do quadro `0` e anime apenas `strokeDashoffset` no GSAP para garantir seeks rápidos no headless sem custo de layout por quadro.
- **Fontes locais sem rede:** carregue todas as fontes via `@font-face` apontando para arquivos `.woff2` locais antes do quadro `0`, sem depender de CDNs externos durante o render.
- **Áudio estruturado para J-cuts e L-cuts:** declare trilhas em elementos `<audio id="..." src="..." data-start="0.0" data-trim-in="0.0">` com offsets explícitos em segundos. No muxing FFmpeg, isso permite implementar **J-cuts** (áudio da cena seguinte entra antes do corte visual) e **L-cuts** (áudio da cena anterior continua sobre o início da cena seguinte) com precisão de milissegundos.

## Contrato de cena determinística, WebGL e Canvas 2D

1. **Desativar transições CSS no modo render e travar o ticker do GSAP:** adicione a classe `.render-mode` no `<html>` durante a captura e zere o `lagSmoothing` do GSAP para impedir saltos temporais:

```css
.render-mode *,
.render-mode *::before,
.render-mode *::after {
  transition: none !important;
  animation: none !important;
}
```

```js
gsap.ticker.lagSmoothing(0);
const masterTl = gsap.timeline({ paused: true });
```

2. **WebGL e Canvas 2D em headless:**
   - Inicialize WebGL sempre com `canvas.getContext("webgl2", { preserveDrawingBuffer: true })` para evitar tela preta no screenshot após a troca de buffer.
   - Passe as flags de GPU corretas no Chromium headless: `--use-angle=metal` no macOS ou `--use-angle=swiftshader --enable-webgl --ignore-gpu-blocklist --enable-unsafe-swiftshader` no Linux/CI sem GPU física.
   - Em Canvas 2D, pré-renderize efeitos pesados (blur, ruído granulado, textura de papel) uma única vez em um canvas offscreen durante o setup e componha por quadro com `drawImage` e `globalAlpha`, evitando `ctx.filter` e `shadowBlur` grande a cada quadro.

3. **Servidor HTTP com `Range` requests e aba em primeiro plano:** sirva arquivos `<video>` locais via servidor HTTP com suporte a `Accept-Ranges: bytes` (`206 Partial Content`, nunca `file://`) para que `video.currentTime` não trave em busca aleatória. Se capturar em navegador visível (headed), mantenha a aba em primeiro plano e não minimizada, pois o Chromium estrangula `requestAnimationFrame` em abas ocultas.

4. **Função global de busca por quadro e sincronização de `<video>`:** exponha `window.__seekFrame(frameIndex, fps)` na página. Quando a composição incluir elementos `<video>` embutidos, ajuste `video.currentTime` e aguarde o evento `seeked` antes de liberar a captura:

```js
window.__VIDEO_META__ = {
  width: 1920,
  height: 1080,
  fps: 30,
  durationInSeconds: 10,
};

async function syncEmbeddedVideos(t) {
  const videos = [...document.querySelectorAll("video")];
  await Promise.all(
    videos.map((v) => {
      const target = Math.min(Math.max(t, 0), v.duration || t);
      if (Math.abs(v.currentTime - target) < 0.001) return Promise.resolve();
      return new Promise((resolve) => {
        v.addEventListener("seeked", resolve, { once: true });
        v.currentTime = target;
      });
    })
  );
}

window.__seekFrame = async (frameIndex, fps = window.__VIDEO_META__.fps) => {
  const t = frameIndex / fps;
  masterTl.seek(t, false);
  await syncEmbeddedVideos(t);
};
```

5. **Prontidão antes do quadro 0 e estabilidade visual:** aguarde `await document.fonts.ready` e `await Promise.all([...document.images].map((img) => img.decode().catch(() => {})))` antes do quadro `0`. Fixe dimensões de contêineres e use `font-variant-numeric: tabular-nums` em contadores para eliminar vibração horizontal entre quadros.

## Resoluções, taxas de quadros e safe zones 9:16

- **Horizontal (YouTube, apresentações):** `1920x1080` (16:9), `30` ou `60 fps`.
- **Vertical (Reels, Shorts, TikTok):** `1080x1920` (9:16), `30` ou `60 fps`.
- **Quadrado (feeds e cards):** `1080x1080` (1:1), `30 fps`.
- **Escala de dispositivo:** use `deviceScaleFactor: 1` quando o viewport já estiver na resolução final (evitando custo desnecessário de 4x em pixels) ou `deviceScaleFactor: 2` apenas ao renderizar uma cena desenhada em metade da dimensão alvo.

Para vídeos verticais `1080x1920`, mantenha textos, títulos e legendas dentro das margens seguras abaixo para fugir da interface sobreposta de Reels, Shorts e TikTok:

| Margem em `1080x1920` | Reserva mínima | Motivo |
| :--- | :--- | :--- |
| Topo | `180px` a `220px` | Barra de status, abas superiores e busca |
| Base | `340px` a `400px` | Legenda nativa, nome da conta, trilha e botões de ação |
| Lateral direita | `130px` a `160px` | Coluna de ícones (curtir, comentar, compartilhar) |
| Lateral esquerda | `48px` a `64px` | Respiro visual contra recorte de borda em telas curvas |

## Captura em Chrome headless (Playwright) e envio ao FFmpeg

1. **Padrão de captura (`Page.captureScreenshot` + double-rAF flush):** abra a composição local em Chrome headless (Playwright) com o viewport exato, aplique `.render-mode` e use `page.screenshot({ type: "png", omitBackground: true })` (que aciona `Page.captureScreenshot` e preserva transparência quando necessário) após dois ciclos de `requestAnimationFrame`:

```js
await page.evaluate(async (f) => {
  await window.__seekFrame(f);
  const raf = window.__nativeRAF || requestAnimationFrame;
  await new Promise((r) => raf(() => raf(r)));
}, frame);
const pngBuffer = await page.screenshot({ type: "png", omitBackground: true });
```

Como alternativa experimental apenas em `chrome-headless-shell` no Linux, o protocolo CDP `HeadlessExperimental.beginFrame` avança o compositor diretamente por quadro sem esperar `rAF`. Evite esse caminho em overlays transparentes, pois `beginFrame` não preserva canal alpha.

**Fallback sem Playwright (CDP direto):** se `chromium` estiver instalado no ambiente sem `playwright`, a captura determinística pode ser dirigida via **CDP direto** (`Page.setDocumentContent` + `Runtime.evaluate` em `window.__seekFrame` + `Page.captureScreenshot` enviado ao FFmpeg via `image2pipe`), contornando também ambientes sandbox onde `127.0.0.1` é bloqueado.

2. **Opção sem arquivos temporários (`image2pipe` via `stdin`):** envie cada `pngBuffer` diretamente para o `stdin` do processo FFmpeg:

```bash
ffmpeg -y -f image2pipe -vcodec png -framerate 30 -i - \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -t 10 output.mp4
```

3. **Codificação a partir de sequência em disco:** passe `-start_number 0` explicitamente, garanta dimensões pares com `pad` e grave as tags de cor BT.709:

```bash
ffmpeg -y -framerate 30 -start_number 0 -i frames/frame_%06d.png \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -t 10 output.mp4
```

4. **Motion blur por subframes com `tmix`:** para movimentos rápidos sem efeito estroboscópico, renderize a `N` vezes a taxa final (ex.: `N = 2` a `60 fps` ou `N = 4` a `120 fps` para saída `30 fps`) e combine os subframes no FFmpeg antes de reduzir o `fps`:

```bash
ffmpeg -y -framerate 120 -start_number 0 -i frames/frame_%06d.png \
  -vf "tmix=frames=4:weights='1 1 1 1',fps=30,pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  output_blur.mp4
```

5. **Vídeos com canal alpha (overlays transparentes):** combine `omitBackground: true` na captura com o codec adequado ao destino:
   - **WebM VP9 alpha (para `<video>` HTML5 na web):**
     ```bash
     ffmpeg -y -framerate 30 -start_number 0 -i frames/frame_%06d.png \
       -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 24 \
       -metadata:s:v:0 alpha_mode="1" overlay.webm
     ```
   - **MOV ProRes 4444 (para ilhas de edição):**
     ```bash
     ffmpeg -y -framerate 30 -start_number 0 -i frames/frame_%06d.png \
       -c:v prores_ks -profile:v 4 -pix_fmt yuva444p10le overlay.mov
     ```

   - **GIF otimizado com loop count (para previews, docs e redes):** gere paleta dedicada em 2 passos (`-loop 0` infinito, `-loop 1` uma vez):
     ```bash
     ffmpeg -y -framerate 15 -start_number 0 -i frames/frame_%06d.png        -vf "fps=15,scale=720:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse"        -loop 0 preview.gif
     ```
   - **Timeline editável (OpenTimelineIO):** quando o projeto precisar seguir para edição fina no DaVinci Resolve, Premiere ou Final Cut, exporte cortes, overlays ProRes 4444 e trilhas de áudio/SFX em um arquivo `.otio` preservando timecodes e nomes de faixas.

6. **Muxing com áudio normalizado (`loudnorm` em -14 LUFS) sem `-shortest` cego:** evite `-shortest` isolado (ele pode cortar o vídeo antes do fim se a narração acabar antes da animação). Fixe a duração exata com `-t <duracao>`, complete silêncio final com `apad` e normalize o volume para plataformas digitais com `loudnorm=I=-14:TP=-1.5:LRA=11`:

```bash
ffmpeg -y -framerate 30 -start_number 0 -i frames/frame_%06d.png -i audio.wav \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -af "apad,loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -ar 48000 -b:a 192k \
  -t 10 output_com_audio.mp4
```

7. **Legendas queimadas (SRT ou ASS) com checagem de `libass`:** antes de usar `subtitles=`, confira se o FFmpeg local possui `libass` compilado rodando `ffmpeg -filters | grep subtitles`. Se o filtro não existir no binário local, renderize as legendas diretamente no HTML/GSAP em vez de tentar queimar pelo FFmpeg. Com `libass` disponível, passe `fontsdir`:

```bash
ffmpeg -y -i output_com_audio.mp4 \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,subtitles=legendas.ass:fontsdir=./fonts,scale=out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a copy output_legendado.mp4
```

Para fluxo áudio-primeiro com TTS, alinhamento palavra a palavra, legendas karaokê ASS (`\kf`) e auto-ducking com `sidechaincompress`, carregue `references/audio-tts-e-legendas-ass.md`.

## Loop enxuto de QA pré-render (2 passos)

Antes de gastar tempo em um render final em 1080p a 60 fps, valide a composição em dois passos rápidos:

1. **Contact sheet de quadros-chave:** capture apenas os instantes críticos (início, meio e fim de cada cena, além de `±0.1s` ao redor de cada corte ou transição) e monte uma grade única de revisão para checar alinhamento, contraste, safe zones e cortes limpos.
2. **Rascunho em movimento em baixa resolução:** renderize o vídeo completo em `640x360` (16:9) ou `540x960` (9:16) a `15 fps` na velocidade real (`1.0x`) para conferir ritmo, tempo de leitura e sincronia de áudio antes de rodar o render final em 1080p.

## Validação pós-render obrigatória com `ffprobe`

Antes de aceitar ou entregar qualquer MP4 renderizado (local ou remoto), inspecione os metadados reais de vídeo e áudio com `ffprobe`:

```bash
ffprobe -v error \
  -show_entries format=duration,size,bit_rate \
  -show_entries stream=index,codec_type,codec_name,width,height,r_frame_rate,pix_fmt,color_space,sample_rate,channels \
  -of json output.mp4
```

Confirme no JSON retornado:
- `width` e `height` pares e idênticos a `window.__VIDEO_META__`;
- `r_frame_rate` igual ao `fps` configurado (ex.: `30/1` ou `60/1`);
- `pix_fmt` igual a `yuv420p` (ou `yuva420p`/`yuva444p10le` em overlays transparentes) e `color_space` compatível (`bt709` em HD);
- `format.duration` alinhado à duração esperada da composição, sem corte abrupto de áudio ou vídeo.

## Checklist de validação antes de entregar

Antes de entregar, confirme e corrija se faltar:

1. Garanta determinismo completo (sem `Date.now()`, `performance.now()`, `Math.random()` sem seed, `fetch()` na captura ou `repeat: -1`), fontes `.woff2` locais, ausência de `autoAlpha`/`display` no container `.clip` raiz e `preserveDrawingBuffer: true` em WebGL.
2. Desative transições/animações CSS em `.render-mode`, configure `gsap.ticker.lagSmoothing(0)`, sirva `<video>` local via HTTP com `Accept-Ranges: bytes` e use double-rAF flush no Playwright.
3. Configure o FFmpeg com `-start_number 0` (em disco) ou `image2pipe`, filtro `pad` para dimensões pares, `-pix_fmt yuv420p` (ou `yuva420p`/`yuva444p10le` com `alpha_mode="1"` para transparência), `-movflags +faststart`, tags BT.709, `loudnorm=I=-14:TP=-1.5:LRA=11` e `-t` com `apad`.
4. Em vídeos `9:16`, respeite as safe zones de `1080x1920` e aprove o loop de QA (contact sheet + rascunho 15 fps) antes do render final.
5. Execute o comando `ffprobe` acima e entregue o resumo literal dos metadados confirmando resolução, `fps`, `pix_fmt`, `color_space` e duração real.

## Sub-referências (aprofundamento)

Carregue sob demanda apenas quando a tarefa exigir motor 3D, Manim, migração ou render remoto:

| Sub-referência | Quando abrir |
| :--- | :--- |
| `references/sub/video-3d-blender-python-mcp.md` | Cenas e animações 3D reais via Blender Python (`bpy`) ou Blender MCP. |
| `references/sub/video-3d-threejs-e-shaders.md` | Shaders GLSL ou 3D WebGL2/WebGPU offline com Three.js. |
| `references/sub/videos-matematicos-manim.md` | Animações matemáticas, provas visuais e gráficos didáticos com ManimCE. |
| `references/sub/migracao-remotion-e-licenca.md` | Migração de projetos React/Remotion ou dúvidas sobre licença Remotion. |
| `references/sub/renderizacao-mcp-remota.md` | Delegação confirmada de render pesado para servidor MCP remoto. |
