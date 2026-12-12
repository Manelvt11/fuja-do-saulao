#falas ao interagir com objetos do mapa (cada fala é (nome, texto))

DIALOGO_PORTA_TRANCADA = [
    ("Benício", "A tranca nem reage ao ácido sulfúrico... Precisa de algo mais estranho."),
]

DIALOGO_MESA_PRIMEIRA_VEZ = [
    ("Benício", "Parece uma bancada de química. Hora de lembrar da aula."),
    ("Benício", "Até três itens por vez... e nem tudo aqui reage com alguma coisa."),
]

DIALOGO_ITEM_ISCA = [
    ("Benício", "Isso não reage com nada... perda de tempo."),
]

DIALOGO_INVENTARIO_CHEIO = [
    ("Benício", "Não aguento carregar mais nada! Preciso largar algo (Q)."),
]

#registro do computador roxo da sala secreta
DIALOGO_TERMINAL = [
    ("Terminal", "REGISTRO DO DR. SAULÃO — EXPERIMENTO Nº 7"),
    ("Terminal", "Selei a porta com o Ácido de Estranheza. Só o guardião do laboratório o carrega: eu."),
    ("Terminal", "Só um poder maior que o meu pode me deter. Por isso congelei o Jojo na câmara."),
    ("Terminal", "Para acordá-lo: Ácido Sulfúrico e Romeritana-67 sobre o zodíaco. Nunca deixe isso acontecer."),
    ("Terminal", "Romeritana-67: nitrogênio, dois rubídios, um tênis de corrida e a cabeça de um gnomo."),
    ("Terminal", "Nada disso se encontra pronto: o tênis, a cabeça e a arma saem da bancada, e em etapas, ou a mistura desanda."),
    ("Terminal", "Mesmo acordado, ele estará fraco. Desmontei a arma dele: só dá para refazê-la na bancada de trabalho."),
    ("Terminal", "Anotação: enxofre e oxigênio dão dióxido de enxofre. Mais oxigênio, trióxido. Misture com água e pronto."),
    ("Benício", "Então é isso: ácido sulfúrico, a Romeritana-67, o zodíaco... e a arma do Jojo."),
]

#zodíaco da sala secreta
DIALOGO_ZODIACO_APAGADO = [
    ("Benício", "O zodíaco já gastou toda a sua energia."),
]

DIALOGO_RITUAL_INICIO = [
    ("Benício", "Ácido Sulfúrico e Romeritana-67 sobre o zodíaco... lá vai."),
    ("???", "O círculo desperta... a câmara começa a derreter o gelo..."),
]

#primeira vez na bancada de trabalho (depois de ler o terminal da sala secreta)
DIALOGO_BANCADA_PRIMEIRA_VEZ = [
    ("Benício", "Uma bancada de trabalho. O terminal falou da Romeritana-67..."),
    ("Benício", "Nitrogênio, dois rubídios, um tênis de corrida e a cabeça de um gnomo. Não dá pra misturar tudo de uma vez."),
    ("Benício", "Primeiro a base: nitrogênio e dois rubídios. O resto eu descubro depois."),
]

#primeira vez na bancada sem ter lido o terminal ainda
DIALOGO_BANCADA_SEM_PISTA = [
    ("Benício", "Uma bancada de trabalho. Deve servir pra algo que a mesa de mistura não faz."),
    ("Benício", "Talvez aquele alçapão leve a alguma pista de como usá-la."),
]

#dica do próximo passo, mostrada depois de craftar cada item (quando a mesa fecha)
FALAS_CRAFT = {
    "Ácido Sulfúrico": [
        ("Benício", "Ácido sulfúrico pronto! Mas a porta pede algo mais estranho... isso deve servir pra outra coisa."),
        ("Benício", "Acho que lembro de ter visto em algum lugar que tenho que fazer a base romeritana agora"),
        ("Benício", "tenho que misturar Nitrogênio, e dois Rubídios")
    ],
    "Base de Romeritana": [
        ("Benício", "A base da Romeritana está pronta."),
        ("Benício", "Agora o tênis: carbono pra sola, carbono de novo e um pouco de aldeído pra colar."),
    ],
    "Tênis de Corrida": [
        ("Benício", "Um tênis de corrida! Agora a cabeça do gnomo..."),
        ("Benício", "Carbono, sódio e cloro. Do que mais seria feita a cabeça de um gnomo?"),
    ],
    "Cabeça de Gnomo": [
        ("Benício", "Uma cabeça de gnomo. Que nojo... mas é o que a receita pede."),
        ("Benício", "Agora é só juntar o tênis com a cabeça."),
    ],
    "Tênis Gnômico": [
        ("Benício", "O tênis ficou... gnômico. E estranhamente quente."),
        ("Benício", "Falta só juntar ele com a base da Romeritana."),
    ],
    "Romeritana-67": [
        ("Benício", "Romeritana-67 pronta!"),
        ("Benício", "Agora é levar ela e o ácido sulfúrico até o zodíaco, na sala secreta."),
        ("Benício", "Ahh, ainda preciso levar uma arma para o Super Jojo ir mais preparado"),
        ("Benício", "Vou misturar dois Ferros com um Bromo para ver se consigo fazer uma"),
    ],
    "Arma do SuperJojo": [
        ("Benício", "Parece uma arma de gelo... Deve ser a do Jojo. Guardo até ele acordar."),
    ],
    "Arma do SuperJojo (Jojo acordado)": [
        ("Benício", "Pronto! Chegue perto do Jojo e aperte E pra entregar a arma."),
    ],
}