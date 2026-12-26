"""Testes das regras de negócio. Execute dentro de desktop/ com: python tests/testar_regras.py"""
import sys, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from banco_dados import BancoDados
from gerenciador import GerenciadorContatos
from contato import Contato
from validacoes import *
from exportacao import *
t = pathlib.Path(tempfile.mkdtemp())
g = GerenciadorContatos(BancoDados(t/"a.db"))
def falha(f):
    try: f()
    except ErroValidacao as e: return str(e)
    raise AssertionError("deveria falhar")
for x in ["(85) 99999-1234","85999991234","+55 85 3232-1010","+1 212 555 0100"]: assert telefone_valido(x), x
for x in ["123","99999-1234","abc","(85) 9999-99999","+55 123"]: assert not telefone_valido(x), x
for x in ["a@b.com","j.s+x@ufc.edu.br"]: assert email_valido(x), x
for x in ["a@b","@b.com","a..b@c.com","a b@c.com","a@-c.com"]: assert not email_valido(x), x
a = g.cadastrar(Contato("José da Silva","(85) 99999-1234","jose@x.com",empresa="=Acme",categoria="Trabalho",observacoes="l1\nl2"))
b = g.cadastrar(Contato("Ana","85 3232-1010",categoria="Família",favorito=True))
assert "Já existe" in falha(lambda: g.cadastrar(Contato("Y","+55 85999991234")))
assert "nome" in falha(lambda: g.cadastrar(Contato("  ","85 3333-1010")))
g.editar(a)
assert [c.nome for c in g.pesquisar("jose")] == ["José da Silva"]
assert [c.nome for c in g.pesquisar("999991234")] == ["José da Silva"]
assert [c.nome for c in g.pesquisar("acme")] == ["José da Silva"]
assert [c.nome for c in g.listar()] == ["Ana","José da Silva"]
assert g.alternar_favorito(a.id) and len(g.listar_favoritos()) == 2
assert not g.alternar_favorito(a.id)
r = g.resumo(); assert (r["total"],r["pessoais"],r["profissionais"],r["favoritos"]) == (2,1,1,1)
exportar_csv(g.listar(), t/"c.csv")
g2 = GerenciadorContatos(BancoDados(t/"b.db"))
assert importar_csv(g2, t/"c.csv") == (2, [])
def limpo(gg): return [{k:v for k,v in c.para_dict().items() if k!="id"} for c in gg.listar()]
assert limpo(g) == limpo(g2), (limpo(g), limpo(g2))
n, ig = importar_csv(g2, t/"c.csv"); assert n == 0 and len(ig) == 2
(t/"d.csv").write_bytes("Nome,Telefone,E-mail,Categoria\nJoão,85988887777,,familia\n,123,x,\n".encode("cp1252"))
n, ig = importar_csv(g2, t/"d.csv"); assert n == 1 and len(ig) == 1, ig
g.fazer_backup(t/"bk.db"); assert len(GerenciadorContatos(BancoDados(t/"bk.db")).listar()) == 2
g.excluir(a.id); assert len(g.listar()) == 1
falha(lambda: g.excluir(999))
print("TODOS OS TESTES PASSARAM")
