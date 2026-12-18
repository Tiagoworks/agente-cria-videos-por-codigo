# Migração de Remotion e esclarecimento de licença

**Quando usar:** quando o usuário mencionar Remotion, pedir migração para HTML/CSS/JS/GSAP + FFmpeg ou precisar esclarecer licenças.

**Referência principal:** `references/pipeline-video-programatico-ffmpeg.md`

*Derivado de heygen-com/hyperframes (Apache-2.0); modificado por Tiagoworks.*

## Regra condicional sobre licença do Remotion

Se o usuário citar ou pedir Remotion, avise que o framework usa a **Remotion License** (exige licença comercial paga para empresas acima de 3 pessoas), não redistribua nem instale Remotion como dependência desta skill e conduza a implementação ou migração na base local HTML/CSS/JS/GSAP + Chrome headless + FFmpeg (Apache-2.0).

## Conceitos úteis reaproveitados sem dependência

1. **Sequenciamento declarativo com guarda `autoAlpha: 0` no elemento filho:** divida o vídeo em cenas independentes com início (`from`) e duração explícitos em quadros ou segundos. Nunca anime `autoAlpha`, `visibility` ou `display` no container `.clip` raiz; aplique `gsap.set(".clip > .cena-conteudo", { autoAlpha: 0 })` no elemento filho interno e alterne para `autoAlpha: 1` apenas durante o intervalo ativo, evitando vazamento visual sem quebrar medições do container.
2. **Helper `clamp()` para interpolação segura:** restrinja curvas manuais ao intervalo alvo para impedir valores negativos de opacidade ou escalas fora do esperado antes do início e depois do fim de uma transição:

```js
const clamp = (value, min, max) => Math.min(Math.max(value, min), max);

function interpolateClamped(frame, inMin, inMax, outMin, outMax) {
  const progress = clamp((frame - inMin) / (inMax - inMin), 0, 1);
  return outMin + progress * (outMax - outMin);
}
```

3. **Props dinâmicas via `window.__INPUT_PROPS__`:** substitua o `inputProps` do Remotion por um objeto global injetado antes do quadro `0` (por `page.addInitScript` no Playwright), com fallback padrão na página:

```js
const props = Object.assign(
  { titulo: "Lançamento", corDestaque: "#2563eb" },
  window.__INPUT_PROPS__ || {}
);
```

4. **Legendas sincronizadas por timestamp:** gere legendas a partir de marcações palavra por palavra (JSON de timestamps), destacando a palavra ativa exatamente no quadro correspondente ao tempo `t = frame / fps`.

## Mapa rápido de migração (Remotion para HTML/GSAP + FFmpeg)

| Conceito no Remotion | Equivalente em HTML/GSAP + FFmpeg (Apache-2.0) |
| :--- | :--- |
| `<Composition width height fps durationInFrames />` | Metadados fixos (`window.__VIDEO_META__`) + viewport fixo no Chrome headless |
| `inputProps` / `defaultProps` | `window.__INPUT_PROPS__` injetado via `addInitScript` com fallback padrão |
| `useCurrentFrame()` + `interpolate(..., { extrapolateRight: 'clamp' })` | `gsap.timeline({ paused: true })` controlado por `masterTl.seek(frame / fps, false)` ou helper `clamp()` |
| `<Sequence from={90} durationInFrames={120}>` | Sub-timeline nomeada em `masterTl.add(cena2(), 3.0)` com guarda `autoAlpha: 0` no filho `.clip > .cena-conteudo` |
| `<Audio src="trilha.mp3" startFrom={150} />` (recorte dentro do arquivo de áudio) | `-ss 5.0` **antes** de `-i trilha.mp3` no FFmpeg (`150 / 30fps = 5.0s` do arquivo de origem) |
| `<Sequence from={90}><Audio src="voz.wav" /></Sequence>` (atraso na timeline) | Filtro `adelay=3000|3000` (ms em ambos os canais) ou `-itsoffset 3.0` antes de `-i voz.wav` |
| `spring({ frame, fps, config })` | Curvas elásticas/back do GSAP ou função física determinística avaliada em `t` |

## Mixagem de múltiplas trilhas de áudio com `amix` e `loudnorm`

Quando a composição combina narração com atraso (`<Sequence from>`) e trilha musical recortada (`startFrom`), combine tudo em um único comando FFmpeg com `filter_complex`, `amix` e normalização `loudnorm` (-14 LUFS):

```bash
ffmpeg -y \
  -framerate 30 -start_number 0 -i frames/frame_%06d.png \
  -ss 12.0 -i trilha.mp3 \
  -i narracao.wav \
  -filter_complex "\
    [1:a]volume=0.20,apad[bgm]; \
    [2:a]adelay=1500|1500,volume=1.0,apad[voz]; \
    [bgm][voz]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]" \
  -map 0:v:0 -map "[aout]" \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -ar 48000 -b:a 192k -t 15 output_mixado.mp4
```

## Passo a passo para migrar um projeto existente

1. **Mapeie as cenas e durações:** converta cada `<Sequence>` em uma função que retorna uma `gsap.timeline()` própria, preservando `from / fps` como tempo inicial na timeline mestre e aplicando `autoAlpha: 0` no elemento filho dentro de `.clip`.
2. **Converta props e interpolações:** passe parâmetros via `window.__INPUT_PROPS__` e substitua `interpolate()` por tweens `fromTo` ou pelo helper `clamp()`.
3. **Separe recorte de atraso no áudio:** mapeie `startFrom` para `-ss` antes de `-i` e `<Sequence from>` para `adelay` (ou `-itsoffset`), mixando com `amix` e normalizando com `loudnorm`.
4. **Valide quadro a quadro:** compare quadros-chave (início, meio e fim de cada cena) no Chrome headless antes de rodar a exportação completa em FFmpeg.
