"""Ponto de entrada do ContactFlow."""

import sys
from tkinter import Tk, messagebox


def main():
    try:
        from interface import Aplicacao
    except ModuleNotFoundError as erro:
        if erro.name != "customtkinter":
            raise
        _mostrar_erro("A biblioteca CustomTkinter não está instalada.\n\n"
                      "Execute: python -m pip install -r requirements.txt")
        sys.exit(1)

    from banco_dados import ErroBancoDados
    from gerenciador import GerenciadorContatos

    try:
        gerenciador = GerenciadorContatos()
    except ErroBancoDados as erro:
        _mostrar_erro(str(erro))
        sys.exit(1)

    Aplicacao(gerenciador).mainloop()


def _mostrar_erro(mensagem):
    raiz = Tk()
    raiz.withdraw()
    messagebox.showerror("ContactFlow", mensagem)
    raiz.destroy()


if __name__ == "__main__":
    main()
