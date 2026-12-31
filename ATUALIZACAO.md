# Como atualizar os eventos do Ilha em Cartaz

Endereço do site: **https://ilhaemcartaz.com.br/** (dados em https://ilhaemcartaz.com.br/events.json). O endereço antigo, ilhaemcartaz.github.io, só redireciona: confira a publicação sempre no novo.

Só mudam em uma atualização: `events.json`, `status.json`, `fontes.json`, as páginas e o `sitemap.xml` refeitos por `ferramentas/paginas.py` (`index.html`, `hoje/`, `gratis/`, `fim-de-semana/`, `shows/`, `teatro/`, `exposicoes/`, `agenda-completa/` e a página de cada evento em `evento/`) e, se necessário, `img/`. Essas páginas levam os eventos escritos no código, para o Google e as ferramentas de IA: só esse trecho muda, e só pelo `paginas.py`. Nunca edite à mão `index.html` nem as outras páginas, e nunca altere `servico/` ou `ferramentas/`.

## O que entra
- Eventos presenciais em Florianópolis de **teatro, shows e exposições**. Vizinhas (São José, Palhoça) só para atração de destaque.
- Entram shows com cantor, banda, dupla ou grupo ao vivo em qualquer casa, inclusive bares, beach clubs de Jurerê e viradas de ano com banda anunciada.
- Ficam de fora: festas só com DJ, música eletrônica de festa, programação de shopping, stand-up de bar, cursos, palestras, feiras e eventos infantis genéricos.
- Exceção: evento que o dono enviou por link entra e fica, mesmo fora do critério (ex.: Trip to Deep, Réveillon Bosque, Museu das Ilusões). A exceção vale só para o evento enviado, não para o gênero.
- Teatro é a categoria mais vazia: procure sempre (CIC/Teatro Ademir Rosa, TAC, Teatro Pedro Ivo, Teatro da UFSC, Sesc Prainha, Casa Vermelha, grupos locais).
- Em toda rodada, comece pelas fontes de `fontes.json` cuja nota começa com "Teatro.". No CIC e no TAC, leia o mês atual e os seis seguintes com `?iccaldate=AAAA-M-1`.
- **Dança e ópera entram como `Teatro`** (regra de Heber, 31/12/2026): espetáculos de dança, balé, ópera e mostras de grupos e escolas abertas ao público, inclusive de grupos independentes. Procure em toda rodada nas mesmas fontes de teatro. Aulas, oficinas e bailes ficam de fora.
- Literatura, cinema e oficinas ficam de fora (decisão de 31/12/2026). Exposição sobre livros entra como `Exposição`.
- Humor em teatro (CIC, Pedro Ivo, TAC) entra como `Teatro`. Humor em bar, clube de comédia ou centro de convenções fica de fora.

## Onde procurar
1. **Fontes de partida:** cultura.sc.gov.br/programacao (todas as páginas), fundacaoculturalbadesc.com/agenda, guiafloripa.com.br/agenda (teatro e espetáculos, shows, exposições), secarte.ufsc.br.
2. **Casas e venda:** Pensa no Evento (Franz Cabaret, John Bull), Sympla, Blueticket, Meaple, Articket, Shotgun, Livepass, Ticketmaster, Célula Showcase, Bugio, Sesc SC, Arena Opus, Stage Music Park, Museu Victor Meirelles, Fundação Hassis, Biblioteca Pública de SC, Museu de Florianópolis.
3. **Imprensa e agregadores:** De Olho na Ilha, NSC Total, TocaOnde, Songkick, Bandsintown.

## Todas as regiões, uma por uma (obrigatório em toda rodada)
- Passe por todas, buscando casas e eventos em cada uma: Jurerê e Daniela; Canasvieiras, Cachoeira e Ponta das Canas; Ingleses e Santinho; Santo Antônio, Sambaqui, Cacupé e Ratones; Barra da Lagoa, Praia Mole e Joaquina; Lagoa da Conceição; Rio Tavares e Campeche; Armação, Pântano do Sul e Ribeirão; Centro, Agronômica, Trindade e Itacorubi; João Paulo e Saco Grande; Estreito, Coqueiros e o resto do continente.
- Conte os eventos de cada um dos próximos 14 dias. Dia com menos de cinco, ou sexta e sábado com menos de oito, pede nova busca por aquela data antes de publicar. Se mesmo assim não houver mais nada confirmado, publique e diga isso no aviso.
- No aviso final, diga quais regiões ficaram sem evento.

## Fontes novas
`fontes.json` é o cadastro de fontes e cresce com o tempo. As listas acima são o ponto de partida.
- Em toda rodada, procure pelo menos uma fonte que ainda não esteja no cadastro: site ou agenda de teatro, centro cultural, museu, galeria, casa de show, grupo de teatro, universidade, prefeitura, produtora, bilheteria ou veículo local. Comece por teatro.
- Comece pelas referências do dono: cada link que ele enviou aponta para uma casa, uma produtora e uma bilheteria. Procure a agenda de cada uma e o que mais publicam na Grande Florianópolis.
- Pensa no Evento, Sympla e Blueticket só mostram preço no navegador. Para achar a venda de um evento visto em agregador, busque o nome da casa em pensanoevento.com.br/eventos/busca?q= e em blueticket.com.br/shows.
- Ticketmaster e Shotgun recusam a leitura simples, mas costumam abrir no navegador (abriram em 28/12/2026): tente uma vez por rodada. Se recusarem, e no caso da Eventim, não insista: busque a data no site da casa e horário e preço na imprensa.
- Caminhos: o local de um evento encontrado, links de agenda nas páginas visitadas, buscas por bairro ou por tipo de espaço.
- Só entra fonte que você abriu, que publica eventos presenciais da Grande Florianópolis e que teve programação nos últimos 6 meses. Use o endereço da página de agenda, não a página inicial, quando houver.
- Não entram: sites que exigem login, redes sociais, cópias de outros agregadores e páginas suspeitas.
- Campos: `nome, url, tipo, situacao, desde, visita, nota`. `tipo`: `oficial`, `venda`, `imprensa` ou `agregador`. `desde` é a data de entrada e `visita`, a última vez em que abriu e foi lida.
- Fonte que falhar em três rodadas seguidas ou parar de publicar vira `situacao: "pausada"`, com o motivo em `nota`. Nunca apague. Teste as pausadas uma vez por mês.
- Rodízio: visite as fontes ativas com `visita` mais antiga primeiro, sem deixar nenhuma mais de 7 dias sem leitura.

## Regras de verificação
- **O que pode aparecer no site (obrigatória).** O principal é: nome, data, local, horário e a certeza de que o evento está de pé. Se qualquer um deles não puder ser confirmado, use `ver: "confirmar"`. A página esconde sozinha todo evento com `confirmar`; ele continua em `events.json` e as marcações das pessoas ficam guardadas.
  - Faltou só o preço, mesmo depois de abrir a página de compra: o evento aparece, com `inteira: null`. A página avisa que o valor não foi encontrado.
  - Link fora do ar ("evento não encontrado", 404, 410): procure outra fonte na mesma rodada. Achou, troque `url` e `src`. Não achou, `ver: "confirmar"`. Nunca deixe no ar um evento cujo link não abre.
  - Única exceção de horário: festival de vários dias com datas publicadas no site oficial. Aparece com `"A confirmar"` no horário.
  - Evento novo sem o principal confirmado pode ser gravado com `confirmar`, para ser buscado todo dia, sem aparecer.
  - Quando confirmar, mude `ver` para `oficial` ou `imprensa`, limpe o aviso de `why` e atualize `updated`. Ele volta à lista sozinho.
- **Conferência dupla (obrigatória, vale para todos os eventos).** Nenhuma informação entra ou continua no ar com uma leitura só. Confira nome, data, horário, local, preço e situação (confirmado, mudou, adiado, cancelado, esgotado):
  1. **Primeira conferência:** rode `python3 ferramentas/conferir.py`. Ele abre o link de todos os eventos futuros, mostra os que saíram do ar, separa os que vencem no dia e compara nome, data e horário com a página de origem. Resolva tudo o que sair em LINK FORA DO AR e leia tudo o que sair em DIVERGE ou LER À MÃO. Se ele não tiver acesso à internet, abra as páginas uma a uma.
  2. **Segunda conferência:** depois de editar, releia a fonte e compare de novo com o que ficou gravado, campo por campo. Sempre que houver, use outra fonte: a agenda da própria casa, a bilheteria ou a imprensa. A página da casa no Pensa no Evento mostra todas as datas de uma vez.
  3. **Página de compra (obrigatória, para todos os eventos).** Valor, entrada gratuita e esgotado só valem depois de lidos na página de compra ou de retirada do ingresso. Notícia e agenda de terceiros servem para achar o evento, não para confirmar o valor:
     - Abra a página do evento. Se ela não mostra o valor, procure o botão de compra ("Comprar", "Ingressos", "Garanta seu ingresso", "Retirar ingresso") e siga até a página onde os valores aparecem. Se os setores vierem fechados, abra um por um. Nunca coloque ingresso no carrinho, não entre em conta e não preencha dados.
     - Muitas páginas só mostram o valor no navegador. Não conclua que não há preço pela leitura simples: abra no navegador e olhe a tela.
     - Leia todos os lotes: qual é a inteira à venda agora, se há meia ou solidário, se algum está esgotado e se todos estão. "A partir de" em notícia costuma ser a meia: confira.
     - `inteira` é o valor sem a taxa. Se a página só mostra o valor com a taxa, use esse e diga em `pnote`.
     - Leia também data, horário e local na página de compra. Se ela discordar da notícia, vale a página de compra.
     - Aponte `url` para a página de compra, para a pessoa chegar direto aos ingressos. Se ela recusa leitura automática, mantenha o link que abre e diga em `pnote` onde comprar.
     - Se o link do evento é uma notícia, ela não encerra a busca: procure a venda oficial pelo nome do evento nas bilheterias (Blueticket, Ingresse, Q2, Pensa no Evento, Sympla).
     - Ao reler, abra todos os setores de novo. O lote vira, e setor que tinha saído da venda pode voltar mais barato.
     - Exposição e museu sem venda: procure a página de visitação do próprio espaço.
     - `inteira: null` só depois de tudo isso. Grave em `compra` a data (`AAAA-MM-DD`) dessa busca e explique em `pnote` o que a página mostrou. Refaça a busca a cada 7 dias. O validador reprova sem isso.
     - Exemplo de 28/12/2026: a notícia dizia que o show do Dazaranha era pago. No Sympla o ingresso era gratuito, com 1 kg de alimento, e estava esgotado.
  4. **Prazos:** evento de hoje até depois de amanhã, todo dia. Os demais, a cada 7 dias. Os "a confirmar", todo dia.
  5. Grave em `checado` a data (`AAAA-MM-DD`) em que as duas conferências foram feitas de verdade. Nunca grave sem ter lido. O validador reprova a rodada quando algum prazo vence.
  6. **Fontes que discordam:** vale a casa ou a página de venda oficial. Entre duas páginas de venda, vale a que está com a venda aberta, não a que já encerrou. Se não der para decidir, use `ver: "confirmar"` e explique em `why`.
  7. **Página que saiu do ar, ou evento que sumiu da agenda da casa:** mude para `ver: "confirmar"` (sai da vista) e anote o motivo em `why`. Só escreva "Cancelado: " com aviso da casa, do artista ou da produção.
  8. **Site que recusa a leitura:** não insista. Procure outra fonte. Se nenhuma confirmar até o prazo, mude para `ver: "confirmar"`.
- Abra a página de cada evento novo antes de incluir. Resultado de busca não basta.
- Data, horário, local e preço só entram se estiverem escritos na página. Não deduza. Sem horário: `"A confirmar"` e `ver: "confirmar"`. Sem preço nem na página de compra: `inteira: null`.
- `ver`: `oficial` (site do espaço, do órgão ou do artista), `imprensa` (veículo, página de venda ou agregador), `confirmar` (só uma listagem, ou falta local ou horário).
- Agregador que reproduz o post da própria casa, do artista ou da produção com a data e o local, e informa o horário, vale como `imprensa`.
- **Checagem diária dos "a confirmar" (obrigatória).** Em toda rodada, qualquer que seja o dia da semana e antes de procurar eventos novos, cheque um por um todos os eventos que ainda não passaram, inclusive os que estão fora da vista, e que têm `ver: "confirmar"` ou "A confirmar" no horário:
  1. Abra a página do evento. Depois procure pelo nome do artista ou da turnê, cidade e data: site da casa, bilheteria (101 Tickets, Minha Entrada, Pensa no Evento, Articket) e imprensa. Os agregadores costumam guardar local e preço antigos.
  2. Antes de desistir, passe por estes quatro lugares: a agenda no site da própria casa (a página de agenda, não só a notícia da temporada), a bilheteria para onde o botão da casa leva, os links "Informações" ou "Ingressos" da agenda que citou o evento, e o cartaz publicado por quem organiza. Leia a imagem do cartaz: horário e valor muitas vezes só estão nela. Post de rede social serve para confirmar um evento, não para entrar em `fontes.json`. Se pedir login, não insista.
  3. Achou o que faltava: preencha horário, local, preço e link, mude `ver` para `oficial` ou `imprensa` e atualize `updated`. Mudou de local ou de data: diga no começo de `why`. Foi cancelado: siga a regra de cancelamento.
  4. Não achou: deixe como está, sem mudar `updated`.
  5. Nos dois casos, grave `checado` com a data de hoje. O validador reprova a rodada se faltar algum.
  6. No resumo, diga quais foram confirmados, quais mudaram e quais continuam fora da vista.
- Reconfira os eventos futuros que já estão na lista, começando pelos próximos 30 dias e pelos `confirmar`: data, horário, local, preço, cancelamento e prorrogação.
- Complete o que estiver faltando (horário, preço), troque link quebrado e prefira a página de venda ou oficial à imprensa.

## Pendência se resolve na mesma rodada (obrigatória)
- Antes de escrever o aviso final, faça três listas: eventos no ar que não foram relidos na rodada, eventos fora da vista e eventos sem valor. Tente resolver cada item das três antes de encerrar.
- Só pode ir para o aviso como pendente o que foi procurado nesta rodada e não apareceu. Diga, para cada um, o que falta e por quê.
- Museu, galeria e centro cultural: abra a lista do que está em cartaz e compare com a agenda. Exposição que está lá e não está aqui entra na mesma rodada.
- Depois de publicar, confira a lista no ar com um endereço novo (`events.json?t=` e a hora), para não ler uma cópia antiga.
- Exemplo de 30/12/2026: uma rodada terminou com 29 eventos sem reler, 10 fora da vista e vários sem valor. Na segunda busca, três foram confirmados, os desfiles ganharam valor, dois preços tinham mudado e duas exposições novas entraram. Tudo isso já estava publicado nas fontes.

## Regras dos dados
- **Nunca apague um evento e nunca mude um `id`.** As marcações do dono dependem deles, e os eventos passados formam o histórico.
- Mesmo evento em datas distantes (ex.: Candlelight): um registro só, com a próxima data em `start` e `end` e as outras em `why`. Quando a data passar, mude para a seguinte.
- Cancelado: mantenha, comece `why` com "Cancelado: ", informe a fonte e atualize `updated`.
- Evento novo: `added` e `updated` com a data e hora de São Paulo, no formato `AAAA-MM-DDTHH:MM`.
- Evento existente: mude `updated` só se data, horário, local, preço ou situação mudou. Reescrever texto não conta.
- `id`: minúsculas, números e hífens, com a data no fim quando for show (`franz-dudu-fileti-15-01`).
- Sessões em dias diferentes: `time` começa com cada dia e hora, como `"Sáb 20h, dom 19h. 60 min. 14+"`. A página mostra os dois horários no resumo.
- Preço que varia por setor: `inteira` recebe a menor inteira, como `"a partir de R$ 150,00"`, e `pnote` lista os outros setores.
- `esgotado`: ponha `true` só quando a página de venda mostra **todos** os ingressos esgotados. Um lote ou setor esgotado não conta (vai em `pnote`). A lista mostra a etiqueta "Esgotado". Se voltar a ter ingresso, tire o campo. Confira de novo em toda rodada.
- Entrada solidária sem preço (só 1 kg de alimento): `free: true`, `inteira: null`, e o alimento em `pnote`.
- `cat`: `Teatro` (inclui dança e ópera), `Show` ou `Exposição`. Exposição sem fim informado: `end: null`. Show de um dia: `end` igual a `start`.
- Campos: `id, name, cat, start, end, time, venue, area, why, url, src, ver, base, tags, added, updated, free, inteira, pnote`. `base` é a relevância de 1 a 5. `ilu` só existe em local sem desenho próprio. `checado` é a data da última conferência dupla. `compra` é a data da última busca do valor na página de compra, obrigatória em evento sem valor. `area` é o bairro, ou `Florianópolis` se não informado.
- Reaproveite nomes de local, bairros e tags que já existem.
- `why`: uma ou duas frases com fatos da página (quem, o quê, por que é diferente). Sem elogio vazio e sem copiar o texto da fonte.
- Texto em português do Brasil, sem travessão longo e sem emojis. Links sem `utm_`.
- **Fotos:** a agenda não usa fotos, nem de casas, artistas ou obras. Não preencha `photo`, `imgSrc`, `photoKind` nem `photoPos`. A página mostra uma ilustração própria do tema ou do local.
- **Ilustração (obrigatória, regra de Heber):** nenhum evento entra sem ilustração. Antes de gravar, veja se o nome do local está em `LOCAIS` ou se o id do evento está em `TEMAS`, no `index.html`. Se não estiver, preencha no evento o campo `ilu` com o nome (sem `.svg`) de um desenho de `img/l` que combine com o que se sabe da casa ou da música, sem inventar: `seufulano` (pandeiro, pagode e samba), `alamedasamba` (cavaquinho), `consulado` (surdo, escola de samba), `passarela` (penas, carnaval), `underground` (guitarra, rock), `comedy` (microfone), `secreto` (disco, som e DJ), `life` (globo, balada), `velozes` (maracas, música latina), `arenacentral` (palco de rua), `frostbier` (chope), `barzin` (drinque), `coffee` (café), `taberna` (barril), `p12` (beach club), `brava` (praia), `casafloresta` (casa entre árvores), `bentosilverio` (praça), `slaviero` (hotel), `beiramar` (ponte e fogos), `galeriaberlin` (quadro, exposição), `dionisio` (palco de teatro), `literatura` (livro). No aviso final, diga quais locais usaram `ilu`: eles esperam um desenho só deles. O validador recusa a atualização sem ilustração.

## status.json
- `conferido`: data da conferência (`AAAA-MM-DD`), mesmo quando nada mudou.
- `atualizado`: data e hora de São Paulo (`AAAA-MM-DDTHH:MM`) do fim da rodada. Aparece na página como "Última atualização". Preencha logo antes de enviar, sempre que mudar `conferido`, mesmo sem evento novo, e em **qualquer** ajuste de `events.json`, até de um evento só (preço, etiqueta, horário). O `validar.py` recusa o envio se a agenda mudar e este horário não.
- `curadoria`: registro interno sobre a programação dos teatros (não aparece mais na página). Atualize quando deixar de ser verdade.

## Antes de enviar
Depois da última mudança em `events.json` ou `status.json`, rode `python3 ferramentas/paginas.py`. Ele refaz a lista em texto que os buscadores e as ferramentas de IA leem em `index.html`, `hoje/`, `gratis/`, `fim-de-semana/`, `shows/`, `teatro/`, `exposicoes/` e `agenda-completa/`, a página de cada evento em `evento/ID/` e o `sitemap.xml`. Evento novo ganha página, evento que passou fica com o aviso "Este evento já passou" e evento `confirmar` perde a página: tudo sozinho. Envie todos junto com a agenda (`git add -A` depois de conferir `git status`).

Rode `python3 ferramentas/validar.py`. Se falhar, corrija os dados, não o validador. Se não der para corrigir, não envie nada e avise.

## Lugar no mapa (filtro "Perto de mim")

Local novo na agenda: procure o endereço em fonte pública e o ponto no OpenStreetMap e acrescente em `locais.json`, em `casas`, com o nome igual ao do campo `venue`. Sem ponto certo, não chute: o site usa o centro do bairro e mostra "cerca de". Bairro novo entra em `bairros`. O validador avisa quando faltar um bairro.
