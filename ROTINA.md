# Rotina automática diária — Reels @legadoheroisdafe

Objetivo: nos dias de publicação (segunda, quarta, sexta e domingo), criar 1 Reels no padrão oficial e agendá-lo no Metricool para publicação automática SÓ no Instagram (Reel) às 19:45 (America/Sao_Paulo; horário escolhido pelo dono em 28/11/2026).

PLANO GRATUITO DO METRICOOL (decisão do dono em 28/11/2026): limite de 20 publicações por mês. TRAVA: antes de agendar, contar no publicados/historico.md quantos Reels já foram agendados/publicados no mês corrente; se já houver 19, NÃO agendar e avisar o dono (sugerir o upgrade para o Starter). Não publicar no Facebook enquanto estiver no plano gratuito (cada rede conta como uma publicação).

Regras editoriais: seguir integralmente SKILL_reels-legado-da-fe.md (este repositório) — layout modelo 2 (seção 4.0), formato curto de legenda (seção 5.00, 120–160 palavras, frase EU QUERO obrigatória palavra por palavra), critério de aspas (seção 2), banco viral (seção 2B), exegese fiel (seção 5.0), variação P&B (seção 3).

## Passos
1. Instalar dependências se faltarem: `pip install --break-system-packages playwright pillow numpy opencv-python-headless` e `python -m playwright install --with-deps chromium`; ffmpeg via apt se faltar.
2. Ler publicados/historico.md: frases já usadas, última cor, últimos P&B.
3. Escolher 1 frase do banco viral (seção 2B) ainda não usadas, de autores COM FOTO (seção 1), preferindo maior visualização e autor diferente do último post. Evitar temas políticos (pular).
4. Verificar a autoria na fonte primária (WebSearch/WebFetch). Verificada → sem aspas, com nome. Não comprovada → entre aspas, item "sem_autor": true, sem biografia na legenda. Sabidamente de outro autor → pular a frase.
5. LAYOUT OFICIAL "MODELO 3" (desde 30/11/2026): montar items JSON (id, foto, cor do rodízio, linhas; marcação [[palavra]] = dourado e {{palavra}} = dourado GRANDE, usar 1–2 palavras grandes por frase; opcional align 'left' para frases longas, pw, dx, pb) e rodar: `python3 lote/compose4.py items.json saida/AAAA-MM-DD`. O compose3.py (modelo 2) fica só como histórico. Conferir a capa (Read) antes de seguir: texto dentro da tela, rosto inteiro.
6. Vídeo: `ffmpeg -loop 1 -framerate 30 -i capa.png -vf "fade=t=in:st=0:d=0.5,format=yuv420p" -t 10 -r 30 -c:v libx264 -preset slow -crf 14 -tune stillimage -profile:v high -pix_fmt yuv420p -movflags +faststart tmp.mp4` e renomear.
7. Legenda: formato 5.00; versículo conferido na ARC (bibliaonline.com.br/arc); contar palavras (120–160).
8. Copiar MP4 e PNG para `reels/AAAA-MM-DD/` e fazer commit + push no main. URL pública: https://raw.githubusercontent.com/<dono>/<repo>/main/reels/AAAA-MM-DD/<arquivo>
9. Agendar no Metricool (createScheduledPost): blogId da marca do getBrandSettings; providers SOMENTE instagram; instagramData type REEL, showReelOnFeed true; autoPublish true; media = [URL do MP4]; videoThumbnailUrl = URL do PNG; text = legenda; publicationDate com timezone America/Sao_Paulo. Opcional: audioConfiguration com música instrumental cristã em alta (audioVolume ~30) se a conta permitir; se der erro, agendar sem áudio.
10. Atualizar publicados/historico.md (uma linha, status "agendado" + plannerUrl), commit + push.
11. Enviar ao dono (SendUserMessage/notificação) um resumo curto: a frase, o autor, o horário, quantas publicações do mês já foram usadas (x/20), categoria (verificada/aspas) e links do Metricool.

Se algo falhar (frase sem verificação possível, erro do Metricool, Instagram desconectado), não publicar conteúdo duvidoso: pular para a próxima frase ou avisar o dono.

## Regras adicionais do dono (28/11/2026)
- FRASE FÁCIL DE ENTENDER na primeira leitura, por qualquer pessoa: nada de metáforas obscuras ou referências que exijam explicação (ex.: "o caracol chegou à arca" foi rejeitada). Se o banco viral não tiver frase assim, pesquisar na internet frases cristãs virais e fáceis (mesmo que a autoria não seja confirmada), seguindo o critério de aspas: não comprovada = entre aspas, sem nome na arte, sem biografia.
- NÃO citar dia da semana nem "fim de semana" na legenda (nem em hashtags). Reels temáticos de fim de semana só quando o dono pedir.
- LINHA DE SEGUIR OBRIGATÓRIA (decisão do dono em 30/11/2026), exatamente assim, seguida do link na linha de baixo:
  👇Siga para mais frases que edificam🙏
  https://www.instagram.com/legadoheroisdafe/
- ORIGEM DA FRASE NA ENTREGA (exigência do dono em 01/12/2026): primeiro usar o banco de frases virais da skill; só buscar fora se não houver frase fácil disponível no banco. Na mensagem ao dono, dizer SEMPRE de onde veio a frase: "banco viral nº X" ou "FORA do banco (motivo)".

- LINHA EU QUERO (atualizada pelo dono em 02/12/2026), palavra por palavra, com o 🙏 logo após a pergunta e nada no fim:
  💬 Quer entregar sua vida a Jesus hoje?🙏 Escreva “EU QUERO” e vamos orar por você.
- PARÁGRAFOS CURTOS (pedido do dono em 02/12/2026): quando um parágrafo da legenda ficar grande (mais de ~3 linhas no celular / ~40 palavras), quebrar em dois para a leitura ficar leve; ex.: a virada teológica com o versículo em um parágrafo e a ponte para a graça em Cristo em outro.
- FUNDO PADRÃO "ESCUDO DA FÉ" (aprovado pelo dono em 03/12/2026; substitui a textura tingida e o rodízio antigo de cores): em todo item do compose4.py usar "tema": "emblema" e "paleta": próxima cor do rodízio azul-real → carmim → esmeralda → purpura → recomeça (nunca a mesma cor duas vezes seguidas). O emblema original (escudo da fé + espada do Espírito, Ef 6:16-17; Bíblia aberta, cruz e louros) fica como marca-d'água suave atrás do herói, com raios e brilho dourados discretos: o fundo NÃO pode tirar o foco da frase. Não aumentar a opacidade do emblema nem acrescentar elementos sem pedido do dono.
- POSIÇÃO DA FRASE (pedido do dono em 03/12/2026): a frase começa a ~150 px do topo (antes 95), um pouco mais abaixo; já é o padrão do compose4.py.
- QUALIDADE DA FOTO (pedido do dono em 03/12/2026): fotos de autor com menos de ~1.100 px de largura devem ser ampliadas 2x com super-resolução EDSR (OpenCV dnn_superres, modelo EDSR_x2.pb do repositório Saafke/EDSR_Tensorflow) antes do uso, gerando src_hd.png + mask_hd.png e ajustando m2_head_y (x2) no autores.json. Spurgeon já está em HD. Vídeo final com -preset veryslow -crf 12.
