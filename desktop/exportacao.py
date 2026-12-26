"""Exportação e importação de contatos em CSV."""

import csv

from banco_dados import COLUNAS
from contato import CATEGORIAS, Contato
from gerenciador import GerenciadorContatos, sem_acentos
from validacoes import ErroValidacao, telefone_valido

# Células que começam assim podem ser executadas como fórmula pelo Excel.
INICIOS_PERIGOSOS = ("=", "+", "-", "@", "\t", "\r")


def _proteger(valor: str) -> str:
    if valor.startswith(INICIOS_PERIGOSOS) and not telefone_valido(valor):
        return "'" + valor
    return valor


def _desproteger(valor: str) -> str:
    if valor.startswith("'") and valor[1:].startswith(INICIOS_PERIGOSOS):
        return valor[1:]
    return valor


def exportar_csv(contatos: list, caminho) -> int:
    """Grava os contatos em CSV (separador ';', compatível com Excel em português)."""
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS, delimiter=";",
                                  extrasaction="ignore")
        escritor.writeheader()
        for contato in contatos:
            dados = contato.para_dict()
            dados["favorito"] = "sim" if contato.favorito else "não"
            escritor.writerow({k: _proteger(v) if isinstance(v, str) else v
                               for k, v in dados.items()})
    return len(contatos)


def _ler_texto(caminho) -> str:
    """Lê o arquivo em UTF-8 ou, se falhar, na codificação antiga do Windows."""
    with open(caminho, "rb") as arquivo:
        conteudo = arquivo.read()
    try:
        return conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return conteudo.decode("cp1252", errors="replace")


def importar_csv(gerenciador: GerenciadorContatos, caminho):
    """Importa o CSV. Devolve (quantidade importada, lista de linhas ignoradas)."""
    linhas = _ler_texto(caminho).splitlines(keepends=True)
    if not linhas:
        raise ErroValidacao("O arquivo está vazio.")
    separador = ";" if linhas[0].count(";") >= linhas[0].count(",") else ","
    leitor = csv.DictReader(linhas, delimiter=separador)

    # Aceita cabeçalhos como "Nome", "Endereço" ou "E-mail".
    cabecalhos = {nome: sem_acentos(nome).strip().replace("-", "").replace(" ", "_")
                  for nome in (leitor.fieldnames or [])}
    if not {"nome", "telefone"} <= set(cabecalhos.values()):
        raise ErroValidacao("O CSV precisa ter as colunas 'nome' e 'telefone'.")

    categorias = {sem_acentos(c): c for c in CATEGORIAS}
    importados, ignorados = 0, []
    for linha in leitor:
        dados = {cabecalhos[k]: _desproteger((v or "").strip())
                 for k, v in linha.items() if k in cabecalhos}
        if not any(dados.values()):
            continue
        dados.pop("id", None)
        categoria = dados.get("categoria", "")
        dados["categoria"] = categorias.get(sem_acentos(categoria), categoria or "Outros")
        dados["favorito"] = sem_acentos(dados.get("favorito", "")) in ("sim", "1", "true")
        try:
            gerenciador.cadastrar(Contato.de_dict({"nome": "", "telefone": "", **dados}))
            importados += 1
        except ErroValidacao as erro:
            ignorados.append(f"Linha {leitor.line_num}: {' '.join(erro.erros)}")
    return importados, ignorados
