"""Modelo de domínio: representa um contato da agenda."""

from dataclasses import asdict, dataclass, fields
from datetime import datetime
from typing import Optional

CATEGORIAS = ("Pessoal", "Família", "Amigos", "Trabalho", "Faculdade", "Outros")

# Agrupamentos usados no painel inicial ("Outros" não entra em nenhum dos dois).
CATEGORIAS_PESSOAIS = ("Pessoal", "Família", "Amigos")
CATEGORIAS_PROFISSIONAIS = ("Trabalho", "Faculdade")

FORMATO_DATA = "%Y-%m-%d %H:%M:%S"


@dataclass
class Contato:
    nome: str
    telefone: str
    email: str = ""
    endereco: str = ""
    cidade: str = ""
    estado: str = ""
    empresa: str = ""
    profissao: str = ""
    categoria: str = "Outros"
    observacoes: str = ""
    favorito: bool = False
    data_cadastro: str = ""
    id: Optional[int] = None

    def __post_init__(self):
        # Remove espaços sobrando e garante os tipos corretos.
        for campo in fields(self):
            valor = getattr(self, campo.name)
            if isinstance(valor, str):
                setattr(self, campo.name, valor.strip())
        self.favorito = bool(self.favorito)
        if not self.data_cadastro:
            self.data_cadastro = datetime.now().strftime(FORMATO_DATA)

    @property
    def iniciais(self) -> str:
        partes = self.nome.split()
        if not partes:
            return "?"
        ultima = partes[-1][0] if len(partes) > 1 else ""
        return (partes[0][0] + ultima).upper()

    @property
    def data_formatada(self) -> str:
        """Data de cadastro no padrão brasileiro (dd/mm/aaaa hh:mm)."""
        try:
            data = datetime.strptime(self.data_cadastro, FORMATO_DATA)
        except ValueError:
            return self.data_cadastro
        return data.strftime("%d/%m/%Y %H:%M")

    def para_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def de_dict(cls, dados) -> "Contato":
        """Cria um Contato a partir de um dicionário ou linha do SQLite."""
        dados = dict(dados)
        nomes = {campo.name for campo in fields(cls)}
        return cls(**{k: ("" if v is None and k != "id" else v)
                      for k, v in dados.items() if k in nomes})
