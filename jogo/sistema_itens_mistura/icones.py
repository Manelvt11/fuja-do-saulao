import pygame
import os
import unicodedata

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_ICONES = os.path.join(BASE_DIR, "assets", "itens", "icons")

#pasta com os ícones do ritual (tênis, cabeça de gnomo, bases, ácido de estranheza...)
PASTA_ITENS_RITUAL = os.path.join(BASE_DIR, "assets", "itens", "romerito_jojo_itens")

#cache para evitar carregar e redimensionar a mesma imagem várias vezes durante o jogo
_cache_icones = {}

MAPA_ARQUIVOS = {
    "Hidrogênio": "hidrogenio.png",
    "Oxigênio": "oxigenio.png",
    "Enxofre": "enxofre.png",
    "Cloro": "cloro.png",
    "Carbono": "carbono.png",
    "Sódio": "sodio.png",
    "Água": "agua.png",
    "Bromo": "bromo.png",
    "Ferro": "ferro.png",
    "Rubídio": "rubidio.png",
    "Nitrogênio": "nitrogenio.png",
    "Aldeído": "aldeido.png",
    "Dióxido de Enxofre": "dioxidoEnxofre.png",
    "Trióxido de Enxofre": "trioxidoEnxofre.png",
    "Ácido Sulfúrico": "acidoSulfurico.png",
    "diario": "diario.png"
}

#itens do ritual: o valor é o caminho (a partir da pasta do jogo), já que não ficam na pasta de ícones
ICONES_EXTRAS = {
    "Romeritana-67": ("assets", "romeritana67", "acido_romeritana.png"),
    "Arma do SuperJojo": ("assets", "superJojo", "armas", "arma_superjojo.png"),
    "Ácido de Estranheza": ("assets", "itens", "icons", "acidoEstranheza.png"),
    "Tênis de Corrida": ("assets", "itens", "icons", "tenis_de_corrida.png"),
    "Cabeça de Gnomo": ("assets", "itens", "icons", "cabeca_de_gnomo.png"),
    "Base de Romeritana": ("assets", "itens", "icons", "base_romeritana.png"),
    "Tênis Gnômico": ("assets", "itens", "icons", "tenis_gnomico.png"),
}

def _normalizar(texto):
    #minúsculas, sem acento, espaço, "_" ou "-": "Tênis de Corrida" e "tenis_de_corrida" viram a mesma coisa
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return "".join(c for c in texto.lower() if c.isalnum())

def _achar_na_pasta_ritual(nome):
    #procura na pasta do ritual um .png cujo nome combine com o do item
    #aceita também sem o "de": "Ácido de Estranheza" acha acidoEstranheza.png
    if not os.path.isdir(PASTA_ITENS_RITUAL):
        return None

    candidatos = {_normalizar(nome), _normalizar(nome.replace(" de ", " "))}

    for arquivo in os.listdir(PASTA_ITENS_RITUAL):
        base, extensao = os.path.splitext(arquivo)

        if extensao.lower() == ".png" and _normalizar(base) in candidatos:
            return os.path.join(PASTA_ITENS_RITUAL, arquivo)

    return None

def _criar_icone_padrao(tamanho):
    #cria icone simples para itens que ainda não possuem imagem cadastrada
    superficie = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.rect(superficie, (150,150,150), (0,0, tamanho, tamanho), border_radius=6)
    return superficie

def _padronizar_icone(original, tamanho):
    mascara = pygame.mask.from_surface(original)
    area = mascara.get_bounding_rects()

    if not area:
        return _criar_icone_padrao(tamanho)

    area = area[0]

    icone = original.subsurface(area).copy()
    tamanho_desenho = int(tamanho * 0.50)
    largura, altura = icone.get_size()
    escala = min(tamanho_desenho / largura, tamanho_desenho / altura)
    nova_largura = max(1, int(largura * escala))
    nova_altura = max(1, int(altura * escala))
    icone = pygame.transform.smoothscale(icone, (nova_largura, nova_altura))
    superficie = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    x = (tamanho - nova_largura) //2 
    y= (tamanho - nova_altura) // 2
    superficie.blit(icone, (x, y))
    return superficie

def obter_icone(nome, tamanho=40, reduzir=True):
    #retorna icone correspondente ao item
    #se o icone ja tiver sido carregado anteriormente, usa a versao armazenada no cache
    #caso o item não possua imagem cadastrada, retorna um ícone padrão
    chave = (nome, tamanho, reduzir)

    if chave in _cache_icones:
        return _cache_icones[chave]

    arquivo = MAPA_ARQUIVOS.get(nome)
    extra = ICONES_EXTRAS.get(nome)

    #itens que não estão na lista da pasta de ícones: tenta a pasta do ritual primeiro
    caminho_ritual = _achar_na_pasta_ritual(nome) if arquivo is None else None

    if arquivo is None and extra is None and caminho_ritual is None:
        superficie = _criar_icone_padrao(tamanho)

    else:
        if caminho_ritual is not None:
            caminho = caminho_ritual
        elif arquivo is not None:
            caminho = os.path.join(PASTA_ICONES, arquivo)
        else:
            caminho = os.path.join(BASE_DIR, *extra)
        
        try:
            original = pygame.image.load(caminho).convert_alpha()

        except (pygame.error, FileNotFoundError):
            print(f"não foi possível carregar o ícone do item '{nome}'")

            superficie = _criar_icone_padrao(tamanho)

        else:
            if nome == "diario":
                largura_original, altura_original = original.get_size()

                escala = min(
                    (tamanho * 0.9) / largura_original,
                    (tamanho * 0.9) / altura_original
                )

                nova_largura = int(largura_original * escala)
                nova_altura = int(altura_original * escala)

                imagem = pygame.transform.smoothscale(
                    original,
                    (nova_largura, nova_altura)
                )

                superficie = pygame.Surface(
                    (tamanho, tamanho),
                    pygame.SRCALPHA
                )

                superficie.blit(
                    imagem,
                    imagem.get_rect(center=(tamanho // 2, tamanho // 2))
                )

            elif reduzir:
                superficie = _padronizar_icone(original, tamanho)
            else:
                superficie = pygame.transform.smoothscale(original, (tamanho, tamanho))
    
    _cache_icones[chave] = superficie

    return superficie