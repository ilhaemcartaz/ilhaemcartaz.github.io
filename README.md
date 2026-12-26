# Ilha em Cartaz

Agenda de teatro, shows e exposições em Florianópolis.

- `index.html`: página
- `gratis/`, `hoje/`, `fim-de-semana/`: páginas por assunto, para as buscas. São geradas do `index.html`: depois de mudar o `index.html`, rode `python3 ferramentas/paginas.py`. Não edite à mão.
- `events.json`: lista de eventos
- `status.json`: data da última conferência
- `fontes.json`: cadastro de fontes consultadas
- `ATUALIZACAO.md` e `ferramentas/`: regras e trava das atualizações
- `img/`: imagens e favicon
- `servico/`: cópia do serviço de sincronização (Cloudflare Worker e tabelas do D1). Não é publicado a partir daqui.

## Perfis
Qualquer pessoa vê a agenda. Para acompanhar eventos, marcar se vai ou anotar, é preciso criar um perfil (nome e senha) no botão Criar perfil, no topo; quem já tem usa Entrar. Quem marca sem perfil cai na janela de criar, e a marcação é feita logo depois (`pedePerfil()`). O cadastro é aberto. Contra cadastros falsos, há a verificação do Cloudflare Turnstile (chave pública na constante `TURNSTILE` da página, segredo em `TURNSTILE_SECRET` no serviço) e um limite por dia (`MAX_CADASTROS_IP` e `MAX_CADASTROS` no `worker.js`). Sem o segredo, o serviço não cria perfis.
Quem esquece a senha usa a chave reserva (criada no menu do perfil, vale uma vez) ou troca a senha por um aparelho ainda conectado. Ninguém, nem o dono, abre o perfil de outra pessoa pelo site.
Cada pessoa pode excluir o próprio perfil no menu do nome (o dono vê a opção com a explicação de que o perfil dele não pode ser apagado, porque administra o site). O aviso de privacidade fica no rodapé: atualize o texto quando mudar o que é guardado.
**Regra:** ninguém favorita, marca ou anota sem perfil. A trava fica em `patchItem()`, além dos botões.
`servico/migracao-perfis.sql` leva o perfil único antigo para o novo formato, sem apagar nada.

As marcações não ficam neste repositório.

## Medições e buscadores

- Visitas: Cloudflare Web Analytics, sem cookies.
- Cliques e rolagem: Microsoft Clarity (projeto zxuigkvd67), com cookies desligados e máscara estrita no painel. Se isso mudar, atualize antes o aviso de privacidade.
- Google Search Console: confirmado pelo arquivo `google0671390c16cceff9.html`. Não apague.
- Ahrefs: confirmado pela etiqueta `ahrefs-site-verification` no `index.html`. Não apague.
