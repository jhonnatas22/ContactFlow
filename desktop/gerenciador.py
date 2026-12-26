"""Regras de negócio da agenda."""

import unicodedata
from dataclasses import replace

from banco_dados import BancoDados
from contato import CATEGORIAS, CATEGORIAS_PESSOAIS, CATEGORIAS_PROFISSIONAIS, Contato
from validacoes import ErroValidacao, normalizar_telefone, validar_contato

ORDENACOES = ("Nome (A–Z)", "Nome (Z–A)", "Mais recentes")


def sem_acentos(texto: str) -> str:
    """'José' -> 'jose', para buscar e ordenar sem depender de acentos."""
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).casefold()


class GerenciadorContatos:
    def __init__(self, banco: BancoDados = None):
        self._banco = banco or BancoDados()

    def cadastrar(self, contato: Contato) -> Contato:
        validar_contato(contato)
        self._verificar_duplicado(contato)
        contato.id = self._banco.inserir(contato)
        return contato

    def editar(self, contato: Contato) -> Contato:
        validar_contato(contato)
        self._verificar_duplicado(contato)
        if not self._banco.atualizar(contato):
            raise ErroValidacao("Contato não encontrado.")
        return contato

    def excluir(self, id_contato: int) -> None:
        if not self._banco.remover(id_contato):
            raise ErroValidacao("Contato não encontrado.")

    def obter(self, id_contato: int):
        return self._banco.buscar_por_id(id_contato)

    def listar(self, ordem: str = ORDENACOES[0]) -> list:
        contatos = self._banco.buscar_todos()
        if ordem == "Mais recentes":
            return sorted(contatos, key=lambda c: (c.data_cadastro, c.id), reverse=True)
        return sorted(contatos, key=lambda c: sem_acentos(c.nome),
                      reverse=ordem == "Nome (Z–A)")

    def pesquisar(self, termo: str = "", categoria: str = None,
                  somente_favoritos: bool = False, ordem: str = ORDENACOES[0]) -> list:
        """Busca por nome, telefone, e-mail ou empresa, combinada com os filtros."""
        contatos = self.listar(ordem)
        if categoria in CATEGORIAS:
            contatos = [c for c in contatos if c.categoria == categoria]
        if somente_favoritos:
            contatos = [c for c in contatos if c.favorito]

        termo = sem_acentos(termo.strip())
        if not termo:
            return contatos
        # Só compara como telefone se o termo não tiver letras.
        digitos = "" if any(c.isalpha() for c in termo) else "".join(
            c for c in termo if c.isdigit())

        def corresponde(c):
            textos = (c.nome, c.telefone, c.email, c.empresa)
            return (any(termo in sem_acentos(t) for t in textos)
                    or bool(digitos) and digitos in normalizar_telefone(c.telefone))

        return [c for c in contatos if corresponde(c)]

    def filtrar_por_categoria(self, categoria: str) -> list:
        return self.pesquisar(categoria=categoria)

    def listar_favoritos(self) -> list:
        return self.pesquisar(somente_favoritos=True)

    def alternar_favorito(self, id_contato: int) -> bool:
        """Marca ou desmarca como favorito e devolve a nova situação."""
        contato = self.obter(id_contato)
        if contato is None:
            raise ErroValidacao("Contato não encontrado.")
        alterado = replace(contato, favorito=not contato.favorito)
        self._banco.atualizar(alterado)
        return alterado.favorito

    def resumo(self) -> dict:
        contatos = self.listar("Mais recentes")
        return {
            "total": len(contatos),
            "pessoais": sum(c.categoria in CATEGORIAS_PESSOAIS for c in contatos),
            "profissionais": sum(c.categoria in CATEGORIAS_PROFISSIONAIS for c in contatos),
            "favoritos": sum(c.favorito for c in contatos),
            "por_categoria": {cat: sum(c.categoria == cat for c in contatos)
                              for cat in CATEGORIAS},
            "ultimos": contatos[:5],
        }

    def fazer_backup(self, destino) -> None:
        self._banco.copiar_para(destino)

    def _verificar_duplicado(self, contato: Contato) -> None:
        numero = normalizar_telefone(contato.telefone)
        for outro in self._banco.buscar_todos():
            if outro.id != contato.id and normalizar_telefone(outro.telefone) == numero:
                raise ErroValidacao(f"Já existe um contato com este telefone: {outro.nome}.")
