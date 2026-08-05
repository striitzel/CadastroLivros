# Aplicação de Cadastro de Livros

Aplicação web desenvolvida com:

- Python
- Flask
- SQLite
- HTML e CSS

## Funcionalidades

- Cadastrar livros
- Pesquisar por título, autor, categoria ou ISBN
- Editar registros
- Excluir registros
- Exibir a quantidade de títulos e exemplares
- Salvar os dados no banco `livros.db`

## Como executar no Windows

1. Instale o Python:
   https://www.python.org/downloads/

2. Extraia a pasta do projeto.

3. Abra a pasta no Prompt de Comando.

4. Instale o Flask:

   pip install -r requirements.txt

5. Execute:

   python app.py

6. Abra o navegador e acesse:

   http://127.0.0.1:5000

## Estrutura da tabela

Tabela: livros

- id: chave primária
- titulo: texto obrigatório
- autor: texto obrigatório
- categoria: texto obrigatório
- ano: número inteiro
- isbn: texto
- quantidade: número inteiro
- data_cadastro: data e hora do cadastro
