# Evolução do projeto / Rede Easy Saúde

## Base documental e limites

Este relato foi preparado a partir do código presente no checkout, dos comentários de requisitos no código e do histórico Git acessível. Não foram encontrados documentos de levantamento anteriores, atas, versões de backlog, critérios de aceite datados ou artefatos da Unidade II que permitam reconstruir requisitos anteriores. Assim, a evolução abaixo não atribui à equipe decisões ou requisitos sem evidência.

## Requisitos

O código atual contém referências RF01–RF08 em comentários e rotas. Elas descrevem, retrospectivamente, capacidades implementadas: produtos (RF01), movimentações (RF02), atualização de saldo (RF03), consulta de estoque (RF04), alerta de mínimo (RF05), ajuste justificado (RF06), relatórios (RF07) e gestão de usuários (RF08). Essas referências documentam o escopo observado no código; sem uma especificação datada, não comprovam que os mesmos requisitos foram definidos em fases anteriores.

| Evidência atual | Informação histórica ausente |
|---|---|
| Referências RF01–RF08 e UC-1–UC-5 em comentários/rotas | Documento-fonte, data de aprovação, origem e versões anteriores |
| Comportamentos e validações nos modelos, formulários e views | Critérios de aceite aprovados originalmente e rastreabilidade requisito–teste |
| SQLite configurado no estado atual | Decisão original sobre banco e eventual plano de migração |
| Testes automatizados no app | Relatórios de execução associados a cada entrega |

Os identificadores ou critérios que não podem ser confirmados ficam como pendência, em vez de serem apresentados como requisitos anteriores.

## Funcionalidades desenvolvidas

No estado atual, o código contempla login por e-mail, perfis de acesso, painel, cadastro e consulta de produtos, entrada/saída/ajuste de estoque, histórico de movimentações, consulta de saldo e itens críticos, gestão de usuários, endpoint JSON de saldo e exportação de movimentações em PDF/CSV. O [backlog](BACKLOG.md) registra critérios verificáveis derivados desses fluxos e aponta a evidência de código de cada história.

## Evolução da arquitetura

O histórico disponível registra a passagem de commits iniciais e uma versão inicial para uma aplicação Django com app de domínio `estoque`, modelos e migrações, templates e arquivos estáticos. Em 30/11/2026, há um commit identificado como implementação de segurança e integridade do estoque; o snapshot atual contém autenticação por sessão, perfis, validações, constraints e operação transacional de movimentação. Os títulos do Git e o código atual não bastam para atribuir todas as decisões arquiteturais ou reconstituir cada etapa, portanto essa descrição não presume uma arquitetura anterior distinta.

Atualmente, `core` contém configuração e roteamento do projeto; `estoque` concentra domínio e casos de uso; templates e arquivos estáticos compõem a interface; Django ORM usa SQLite. Não foi localizada configuração de deploy. A visão detalhada está em [ARQUITETURA.md](ARQUITETURA.md).

## Segurança

Controles observáveis no código atual:

- Senhas são tratadas pelo sistema de autenticação do Django; a criação inicial usa `set_password` e solicita senha interativamente.
- Há validadores de senha configurados, backend de autenticação por e-mail e proteção de views com autenticação e perfil Gestor.
- Middleware de sessão, autenticação, CSRF e proteção contra clickjacking está habilitado; ações de alteração de estado são limitadas a POST em rotas relevantes.
- O método transacional de movimentação, as constraints de quantidade/saldo e as restrições a alterações diretas ajudam a preservar consistência e histórico.
- `DJANGO_SECRET_KEY` é obtida do ambiente; a chave não deve ser incluída em documentos ou arquivos versionados.

Pendência de implantação: `DEBUG=True` e `ALLOWED_HOSTS=['*']` permanecem em `core/settings.py`. Esses valores devem ser revistos e configurados para o ambiente de publicação antes de expor o sistema.

## Testes

`estoque/tests.py` contém casos para formulários e usuários, autenticação por e-mail, permissões e métodos HTTP, integridade de estoque, rollback de movimentações e respostas de fluxos web. A presença desses testes é evidência no repositório, não evidência de aprovação. A suíte não foi executada durante esta revisão documental; a equipe deve registrar o comando, ambiente, resultado e eventuais falhas na entrega final.

## Histórico Git observado

Histórico da branch `main` disponível no momento da análise (datas e títulos registrados pelo próprio Git):

| Data | Commit | Registro |
|---|---|---|
| 28/11/2026 | `26d2d69` | Initial commit |
| 28/11/2026 | `83cb387` | Add README for inventory management system |
| 29/11/2026 | `36e880a` | Versão inicial Rede Easy Saúde |
| 30/11/2026 | `67040f1` | Implementa segurança e integridade do estoque |
| 30/11/2026 | `71a8dd3` | Integra histórico remoto do GitHub |
| 30/11/2026 | `b060686` | Corrige documentação da configuração do banco |
| 01/12/2026 | `6083e29` | Update project title format in README.md |

Os títulos são descrições resumidas dos commits; não substituem análise de requisitos nem comprovam implantação ou aprovação acadêmica.

## Relação com a Unidade II

O material disponível permite relacionar, de forma limitada, a implementação atual a atividades típicas de Engenharia de Software: requisitos identificados no código, organização por componentes, controle de versão, validação de dados, testes automatizados e documentação de arquitetura/backlog. Isso é uma leitura do estado atual, não uma afirmação sobre entregáveis ou critérios oficiais da Unidade II.

**Pendente de validação pela equipe:** anexar ou consultar o enunciado/rubrica e os artefatos da Unidade II; mapear cada requisito e atividade efetivamente solicitados para evidências e entregas deste projeto. Sem esses materiais, não é possível afirmar aderência específica à unidade nem inventar a sequência de requisitos anteriores.

## Pendências da equipe

- Disponibilizar o documento original de requisitos/backlog, se existente, para validar histórico, prioridades e critérios oficiais.
- Confirmar a relação e a rastreabilidade com os materiais/rubrica da Unidade II.
- Executar e registrar a suíte de testes no ambiente de entrega.
- Publicar um protótipo navegável e inserir a URL pública no README; o endereço local de desenvolvimento não atende a esse requisito.
- Ajustar as configurações de segurança para o ambiente de implantação antes de uma publicação externa.
