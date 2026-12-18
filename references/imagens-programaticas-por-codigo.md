# Imagens programáticas por código (PNG e WebP)

**Quando usar:** ao gerar imagens estáticas PNG ou WebP por código (OG images, thumbnails, cards sociais e banners em lote).

Gere arquivos de imagem estática (PNG ou WebP) por código: Open Graph (OG images), thumbnails de vídeo, cards sociais, capas de carrossel e banners em lote com tipografia exata.

- **Fora de escopo:** delegue meta tags SEO ou interfaces web para `criar-sites-e-web-apps` e diagramas técnicos vetoriais, fluxogramas ou arquiteturas em SVG para `diagramas-visuais-html-svg`.

## Dimensões padrão por destino

| Formato | Dimensão (px) | Proporção | Uso principal |
| :--- | :--- | :--- | :--- |
| Open Graph (OG) | `1200x630` | `1.91:1` | Previews de links em WhatsApp, LinkedIn, Slack e web |
| X / Twitter card | `1200x675` | `16:9` | Cards largos e compartilhamento de posts |
| YouTube thumbnail | `1280x720` | `16:9` | Capas de vídeo com texto grande e alto contraste |
| Carrossel social | `1080x1350` | `4:5` | Slides verticais de Instagram e LinkedIn |

## Árvore de decisão de motor (4 caminhos)

### 1. Satori + `@resvg/resvg-js` (padrão rápido sem navegador)

Converte JSX em SVG e rasteriza para PNG com velocidade de milissegundos, ideal para geração em lote e tipografia nítida.

- **Subset CSS obrigatório:** suporta somente Flexbox; declare `display: "flex"` explicitamente em todo container com dois ou mais filhos. Não use CSS Grid complexo, `backdrop-filter`, `calc()` avançado nem animações.
- **Carregamento de fontes:** leia arquivos locais como `ArrayBuffer` nos formatos `.ttf`, `.otf` ou `.woff` (nunca `.woff2`, que o Satori não decodifica) e passe no array `fonts` do `satori()`.

### 2. Playwright Screenshot (layout avançado e shaders)

Use quando a arte exigir CSS Grid, `backdrop-filter`, máscaras complexas, Canvas 2D ou WebGL/Three.js.

- Abra o HTML local em viewport exato com `deviceScaleFactor: 2` (ou `3` para alta densidade), aguarde `await document.fonts.ready` e decodificação de imagens, e capture com `page.screenshot({ path: "card.png", omitBackground: true })` quando precisar de fundo transparente.

### 3. Pipeline híbrido IA + código (zero texto deformado)

Quando a peça combinar fundo fotográfico, textura orgânica ou ilustração complexa com texto legível:

1. Gere apenas o fundo ou ilustração limpa **sem nenhum texto embutido** em um modelo de imagem.
2. Componha tipografia, selos, badges, gradientes de contraste (scrim) e logos por cima usando Satori ou Playwright.

### 4. Pós-processamento e composição em lote com `sharp` (libvips)

Use após Satori ou Playwright para converter PNG em WebP ou AVIF otimizado, redimensionar (`fit: "cover"`) e aplicar overlays, selos ou marcas d'água em centenas de variantes em milissegundos, sem subir navegador:

```js
await sharp("base.png")
  .resize(1200, 630, { fit: "cover" })
  .composite([{ input: "marca.png", top: 48, left: 48, blend: "over" }])
  .webp({ quality: 86 })
  .toFile("card_final.webp");
```

- **Regra de dimensão no `.composite()`:** todo overlay passado em `.composite()` precisa ter largura e altura menores ou iguais às da imagem base, ou a operação falha.
- **Tipografia fora do `sharp`:** evite renderizar `<text>` complexo via buffer SVG direto no `sharp` quando o ambiente não tiver `fontconfig` e fontes configuradas; prefira gerar a camada de texto no Satori ou Playwright antes de compor.

## Checklist antes de entregar

Antes de entregar, confirme e corrija se faltar:

1. **Fontes carregadas:** confirme carregamento das fontes locais sem fallback inesperado (`.ttf`/`.otf`/`.woff` no Satori; `document.fonts.ready` no Playwright).
2. **Contraste e margem segura:** garanta contraste `>= 4.5:1` nos títulos sobre o fundo (com scrim escuro/claro se necessário) e respiro mínimo de `48px` a `64px` das bordas.
3. **Transparência correta:** ative `omitBackground: true` em PNGs com canal alpha (stickers, overlays, badges).
4. **Inspeção visual real:** abra o PNG/WebP final gerado e elimine qualquer texto truncado, quebra de linha estranha ou logo cortado.
