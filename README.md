# Sistema de Gerenciamento de Estoque

Sistema web para gerenciamento e controle de estoque, desenvolvido em Python utilizando o framework Django. A aplicação permite controlar produtos, acompanhar movimentações de entrada, saída e ajustes, monitorar níveis mínimos de estoque e gerar relatórios para auxiliar na gestão.

O sistema possui dois perfis de acesso: **Gestor** e **Responsável**, com permissões específicas para cada tipo de usuário. A autenticação é realizada por e-mail e senha, com armazenamento seguro das senhas por meio de hash e controle de acesso às funcionalidades.

### Principais funcionalidades

- Cadastro e gerenciamento de produtos.
- Controle de entradas, saídas e ajustes de estoque.
- Registro do usuário responsável por cada movimentação.
- Histórico de movimentações com data, horário e observações.
- Alertas automáticos para produtos com estoque abaixo ou igual ao limite mínimo.
- Gerenciamento de usuários e permissões por perfil.
- Relatórios de movimentações com filtros.
- Exportação de relatórios em PDF e CSV.

### Tecnologias utilizadas

- **Backend:** Python e Django.
- **Frontend:** HTML5, CSS3 e JavaScript puro.
- **Banco de dados:** SQLite, com possibilidade de utilização do MySQL mediante configuração.
- **ORM:** Django ORM.
- **Geração de PDF:** ReportLab.
- **Exportação CSV:** módulo nativo do Python.

### Segurança e integridade dos dados

O sistema utiliza autenticação nativa do Django, senhas protegidas por hash e controle de acesso baseado em permissões. As movimentações são processadas de forma atômica, garantindo maior integridade entre as alterações na quantidade dos produtos e o registro das operações.

### Objetivo

Desenvolver uma solução web simples, organizada e eficiente para facilitar o controle de estoque, reduzir erros em operações manuais e proporcionar maior controle sobre os produtos e suas movimentações.
