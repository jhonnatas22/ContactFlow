# ContactFlow

Agenda de contatos pessoais e profissionais, em duas versões que seguem as mesmas regras:

| Pasta | O que é | Tecnologias |
|---|---|---|
| `desktop/` | Aplicativo para Windows | Python 3, CustomTkinter, SQLite, `re` |
| `web/` | Site de página única | HTML, CSS e JavaScript, publicável no Vercel |

```
ContactFlow/
├── README.md
├── .gitignore
├── desktop/                 # versão em Python
│   ├── main.py              # ponto de entrada
│   ├── interface.py         # telas (CustomTkinter)
│   ├── contato.py           # classe Contato
│   ├── gerenciador.py       # classe GerenciadorContatos (regras de negócio)
│   ├── banco_dados.py       # classe BancoDados (SQLite)
│   ├── validacoes.py        # validações com Regex
│   ├── exportacao.py        # importação e exportação CSV
│   ├── requirements.txt
│   ├── README.md            # guia completo da versão Python
│   ├── tests/testar_regras.py
│   ├── database/            # contatos.db é criado aqui na primeira execução
│   └── assets/icons/
└── web/                     # versão para navegador
    ├── index.html           # o site inteiro
    ├── favicon.ico
    └── vercel.json          # URLs limpas e cabeçalhos de segurança
```

## Versão Python (desktop)
```
cd desktop
python -m pip install -r requirements.txt
python main.py
```
Para rodar os testes das regras de negócio: `python tests/testar_regras.py`.
Detalhes de uso, formatos de telefone e CSV estão em `desktop/README.md`.

## Versão web
Abra `web/index.html` no navegador, ou, na pasta `web`, rode `python -m http.server 3000`
e acesse <http://localhost:3000>.

### Publicar no Vercel
1. Envie este projeto para um repositório no GitHub.
2. Em <https://vercel.com/new>, importe o repositório.
3. Em **Root Directory**, escolha `web`. Em **Framework Preset**, deixe **Other**.
   Deixe os campos de build vazios.
4. Clique em **Deploy**.

Se o site pedir login da Vercel ao abrir, desligue em *Settings > Deployment Protection >
Vercel Authentication*.

## Diferenças entre as versões
- **Onde ficam os dados:** o app Python grava em `desktop/database/contatos.db`. O site grava no
  navegador de cada pessoa (localStorage), então cada visitante vê só a própria agenda.
- **CSV e backup:** o app salva arquivos (`.csv` e `.db`). O site mostra o texto para copiar e
  colar, porque páginas não podem baixar arquivos por conta própria.
- **Os dados não são compartilhados** entre as duas versões. Para levar contatos de uma para a
  outra, exporte em CSV em uma e importe na outra.
- **As regras são as mesmas:** nome e telefone obrigatórios, e-mail válido quando informado,
  telefone repetido bloqueado e confirmação antes de excluir.
