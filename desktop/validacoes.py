"""Validações de dados com expressões regulares."""

import re
from datetime import datetime

from contato import CATEGORIAS, FORMATO_DATA, Contato

# Telefone brasileiro: DDD + 8 ou 9 dígitos, com +55 opcional.
# Exemplos: (85) 99999-1234 | 85 3232-1010 | +55 85 999991234
REGEX_TELEFONE = re.compile(
    r"^(\+55[\s-]?)?(\([1-9]\d\)|[1-9]\d)[\s-]?(9\d{4}|[2-8]\d{3})[\s-]?\d{4}$"
)
# Telefone de outros países: começa com "+" (diferente de +55) e tem 8 a 15 dígitos.
REGEX_TELEFONE_INTERNACIONAL = re.compile(r"^\+(?!55)[1-9](?:[\s().-]*\d){7,14}$")

REGEX_EMAIL = re.compile(
    r"^[A-Za-z0-9_%+-]+(\.[A-Za-z0-9_%+-]+)*@"
    r"([A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}$"
)


class ErroValidacao(Exception):
    """Erro de regra de negócio. Guarda a lista de mensagens encontradas."""

    def __init__(self, erros):
        self.erros = [erros] if isinstance(erros, str) else list(erros)
        super().__init__("\n".join(self.erros))


def telefone_valido(telefone: str) -> bool:
    telefone = telefone.strip()
    return bool(REGEX_TELEFONE.match(telefone)
                or REGEX_TELEFONE_INTERNACIONAL.match(telefone))


def email_valido(email: str) -> bool:
    return bool(REGEX_EMAIL.match(email.strip()))


def normalizar_telefone(telefone: str) -> str:
    """Deixa só os dígitos (sem o +55), para comparar telefones repetidos."""
    digitos = re.sub(r"\D", "", telefone)
    if digitos.startswith("55") and len(digitos) in (12, 13):
        digitos = digitos[2:]
    return digitos


def validar_contato(contato: Contato) -> None:
    """Levanta ErroValidacao com todos os problemas do contato."""
    erros = []
    if not contato.nome:
        erros.append("O nome é obrigatório.")
    if not contato.telefone:
        erros.append("O telefone é obrigatório.")
    elif not telefone_valido(contato.telefone):
        erros.append("Telefone inválido. Use, por exemplo, (85) 99999-1234.")
    if contato.email and not email_valido(contato.email):
        erros.append("E-mail inválido. Use, por exemplo, nome@dominio.com.")
    if contato.categoria not in CATEGORIAS:
        erros.append("Categoria inválida.")
    try:
        datetime.strptime(contato.data_cadastro, FORMATO_DATA)
    except ValueError:
        erros.append("Data de cadastro inválida.")
    if erros:
        raise ErroValidacao(erros)
