# ContactFlow – Sistema de Gerenciamento de Contatos

## Objetivo
Agenda de contatos pessoais e profissionais com interface gráfica, criada para praticar
Python, banco de dados e Programação Orientada a Objetos.

## Tecnologias utilizadas
| Tecnologia | Uso |
|---|---|
| Python 3 (3.9 ou superior) | Linguagem |
| CustomTkinter | Interface gráfica |
| SQLite (`sqlite3`) | Armazenamento |
| `tkinter.messagebox` | Mensagens e confirmações |
| `re` | Validação de telefone e e-mail |

## Estrutura de pastas
```
ContactFlow/
├── main.py           # ponto de entrada
├── interface.py      # telas (CustomTkinter)
├── contato.py        # classe Contato
├── gerenciador.py    # classe GerenciadorContatos (regras de negócio)
├── banco_dados.py    # classe BancoDados (SQLite)
├── validacoes.py     # validações com Regex
├── exportacao.py     # importação e exportação CSV
├── requirements.txt
├── README.md
├── database/         # contatos.db é criado aqui na primeira execução
└── assets/icons/     # ícone do programa
```

### Como as camadas se conversam
```
interface.py  →  gerenciador.py  →  banco_dados.py  →  SQLite
                      │
                 validacoes.py          (contato.py é usado por todas)
```
A interface nunca executa SQL. Isso permite trocar a tela ou o banco sem reescrever o resto.

## Como instalar as dependências (Windows)
1. Instale o Python em <https://www.python.org/downloads/> e marque **Add Python to PATH**.
2. Abra o Prompt de Comando na pasta `ContactFlow`.
3. (Recomendado) Crie um ambiente virtual:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Instale a dependência:
   ```
   python -m pip install -r requirements.txt
   ```

## Como executar
```
python main.py
```

## Como utilizar

| Ação | Como fazer |
|---|---|
| Ver o resumo | Menu **Início** |
| Adicionar contato | **Novo contato** ou `Ctrl+N`. Nome e telefone são obrigatórios |
| Ver detalhes | Menu **Contatos** e clique em um nome |
| Editar | Botão **Editar** ou duplo clique no nome |
| Excluir | Botão **Excluir contato** (pede confirmação) |
| Favoritar / desfavoritar | Botão nos detalhes. Os favoritos ficam no menu **Favoritos** |
| Pesquisar | Digite nome, telefone, e-mail ou empresa. A lista atualiza sozinha |
| Filtrar e ordenar | Caixas de categoria, ordem e **Só favoritos** |
| Copiar telefone ou e-mail | Botões nos detalhes |
| Trocar o tema | Chave **Tema escuro** no rodapé do menu |

### Formatos aceitos
- **Telefone:** `(85) 99999-1234`, `85 3232-1010`, `+55 85 99999-1234`, ou número
  internacional começando com `+`. O DDD é obrigatório.
- **Telefone repetido:** `85999991234` e `+55 (85) 99999-1234` contam como o mesmo número.

### Painel inicial
*Pessoais* soma Pessoal, Família e Amigos. *Profissionais* soma Trabalho e Faculdade.
*Outros* entra apenas no total. Para mudar, edite as constantes em `contato.py`.

### Importar e exportar CSV
- O arquivo exportado usa `;` como separador e abre direto no Excel em português.
- Para importar, o CSV precisa das colunas `nome` e `telefone` (separador `;` ou `,`).
  As demais colunas são opcionais.
- Linhas inválidas ou com telefone repetido são ignoradas e listadas ao final.

### Backup e restauração
**Fazer backup** salva uma cópia do banco onde você escolher. Para restaurar: feche o
programa, copie o backup para a pasta `database` e renomeie para `contatos.db`
(isso substitui os dados atuais).

## Ideias para praticar
- Escrever testes automatizados para `validacoes.py` e `gerenciador.py`.
- Adicionar fotos aos contatos.
- Criar um botão para restaurar backup.
- Lembrar o tema escolhido entre as execuções.
