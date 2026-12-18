# Renderização remota opcional via MCP

**Quando usar:** quando o usuário confirmar delegar renderização pesada para um servidor MCP remoto compatível.

**Referência principal:** `references/pipeline-video-programatico-ffmpeg.md`

*Derivado de heygen-com/hyperframes (Apache-2.0); modificado por Tiagoworks.*

Mantenha toda composição 100% local e portátil via HTML/CSS/JS/GSAP + Chrome headless + FFmpeg, sem depender de servidor externo para criar, testar ou exportar vídeos.

## Regras para usar um conector MCP remoto

Quando o usuário confirmar explicitamente delegar a renderização pesada a um servidor MCP compatível (por exemplo, um conector remoto do HyperFrames):

1. **Configuração isolada no cliente MCP:** configure o conector MCP diretamente no cliente de agentes ou ambiente antes de acionar a renderização remota, passando pela revisão de segurança e consentimento explícito de escopos antes de qualquer chamada.
2. **Zero segredos nos arquivos da skill:** nunca salve tokens, chaves de API, cabeçalhos de autorização, URLs privadas ou credenciais dentro de `SKILL.md`, arquivos de `references/` ou repositórios publicados no GitHub.
3. **Fallback local obrigatório:** mantenha a composição HTML/CSS/JS autocontida e renderizável localmente. Se o servidor MCP estiver indisponível, sem permissão ou desativado, execute o fluxo via Chrome headless + FFmpeg sem retrabalho no código da cena.
4. **Contrato de saída consistente:** valide que o vídeo retornado pelo servidor remoto mantém a mesma resolução, taxa de quadros (`fps`), formato de pixel (`yuv420p`), espaço de cor e duração definidos no contrato local (`window.__VIDEO_META__`).

## Validação pós-render

Antes de aceitar ou publicar um arquivo retornado pelo servidor MCP, execute o comando obrigatório de validação com `ffprobe` documentado em `references/pipeline-video-programatico-ffmpeg.md` e confirme no JSON retornado que resolução, `r_frame_rate`, `pix_fmt`, `color_space` e `duration` batem com `window.__VIDEO_META__`.
