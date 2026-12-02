LISTA_RECEITAS_MESA = [
    (["Enxofre", "Oxigênio"], "Dióxido de Enxofre"),
    (["Dióxido de Enxofre", "Oxigênio"], "Trióxido de Enxofre"),
    (["Hidrogênio", "Oxigênio"], "Água"),
    (["Trióxido de Enxofre", "Água"], "Ácido Sulfúrico"),
]

LISTA_RECEITAS_BANCADA = [
    (["Carbono", "Carbono", "Aldeído"], "Tênis de Corrida"),
    (["Carbono", "Sódio", "Cloro"], "Cabeça de Gnomo"),
    (["Ferro", "Ferro", "Bromo"], "Arma do SuperJojo"),

    (["Nitrogênio", "Rubídio", "Rubídio"], "Base de Romeritana"),
    (["Tênis de Corrida", "Cabeça de Gnomo"], "Tênis Gnômico"),
    (["Base de Romeritana", "Tênis Gnômico"], "Romeritana-67"),
]

def _chave(nomes):
    return tuple(sorted(nomes))


RECEITAS = {_chave(ingredientes): resultado for ingredientes, resultado in LISTA_RECEITAS_MESA}
RECEITAS_BANCADA = {_chave(ingredientes): resultado for ingredientes, resultado in LISTA_RECEITAS_BANCADA}

ITEM_FINAL = "Ácido Sulfúrico"

#item que abre a porta: dropado pelo Saulão depois que o SuperJojo o derrota
ITEM_PORTA = "Ácido de Estranheza"

def buscar_receita(nomes_selecionados, receitas=None):
    #procura uma receita com base nos nomes dos itens selecionados
    if receitas is None:
        receitas = RECEITAS

    return receitas.get(_chave(nomes_selecionados))