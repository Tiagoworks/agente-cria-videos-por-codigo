# Paralaxe 2.5D, ritmo e shot list programático

**Quando usar:** ao estruturar paralaxe 2.5D, ritmo de cortes, duração de planos e shot list programático em CSS/GSAP.

Para direção cinematográfica, lentes, continuidade e prompts de geradores de vídeo IA, redirecione para `prompts-para-geradores-de-video`.

## Fatores de paralaxe 2.5D em CSS e GSAP

Em vídeos programáticos 2D/2.5D, evite aplicar apenas `scale()` uniforme sobre toda a cena. Separe a composição em três camadas com deslocamento proporcional em `translate3d` para simular profundidade real na timeline:

- **Fundo (background):** fator **`0.3x`** do deslocamento base (move devagar, passa sensação de distância).
- **Plano principal (midground / sujeito):** fator **`1.0x`** do deslocamento base (referência da câmera).
- **Primeiro plano (foreground / elementos próximos à lente):** fator **`1.4x`** do deslocamento base (passa mais rápido e cria separação espacial).

```js
const camX = -120; // deslocamento base de Tracking em pixels
masterTl
  .to(".layer-bg", { x: camX * 0.3, force3D: true, duration: 3 }, 0)
  .to(".layer-main", { x: camX * 1.0, force3D: true, duration: 3 }, 0)
  .to(".layer-fg", { x: camX * 1.4, force3D: true, duration: 3 }, 0);
```

## Ritmo, tempo de leitura e coreografia de produto

- **Tempo mínimo de permanência de texto:** após o texto terminar a animação de entrada, mantenha-o legível por `(numero_de_letras / 15) + 1.5` segundos. Respeite sempre os pisos mínimos de `>= 1,8s` para legendas curtas e `>= 4,0s` para cartões de título. Se o vídeo precisar de ritmo mais rápido, reduza o número de palavras por tela em vez de cortar o tempo de leitura.
- **Grade rítmica sincronizada ao áudio:** alinhe entradas, acentos visuais e trocas de cena à batida da trilha com `t = indice_batida * (60 / BPM)`.
- **Alternância entre movimento e pausa:** intercale batidas de ação rápida (entrada de cartão, zoom em recurso, troca de estado) com pausas estáveis de leitura; movimento contínuo sem descanso fatiga o olhar e reduz retenção.
- **Morph contínuo de elemento-âncora:** em demonstrações de produto, transforme um elemento compartilhado entre duas cenas (por exemplo, um botão que expande para virar o painel seguinte ou um cartão que desliza para o centro) em vez de empilhar cortes secos repetitivos.

## Modelo prático de shot list em quadros (timeline GSAP)

Estruture a sequência em segundos e quadros antes de codar a timeline (exemplo a 30 fps):

| Cena | Tempo / Quadros | Camadas e paralaxe | Ação na timeline e áudio |
| :--- | :--- | :--- | :--- |
| 01 | 0.0s a 4.5s (0 a 135) | BG 0.3x, UI 1.0x | Entrada do título com permanência mínima; entrada da trilha base |
| 02 | 4.5s a 8.0s (135 a 240) | UI 1.0x, destaque 1.4x | Morph do botão principal para o painel; narração TTS inicia |
| 03 | 8.0s a 10.5s (240 a 315) | Fixo (pausa de leitura) | Destaque da métrica final com som de clique e encerramento limpo |
