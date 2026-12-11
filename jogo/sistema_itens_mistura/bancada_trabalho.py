import os
import pygame
from sistema_itens_mistura.mesa_mistura import MesaMistura
from sistema_itens_mistura.receitas import RECEITAS_BANCADA

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class BancadaTrabalho(MesaMistura):
    #segunda mesa de craft: é a que produz a Romeritana-67.
    #funciona igual à mesa de mistura (mesma interface), só muda a imagem e as receitas
    LARGURA_SPRITE = 52

    def __init__(self, x, y):
        #(x, y) = centro da base da bancada no mapa
        super().__init__(x, y)

        self.receitas = RECEITAS_BANCADA

        imagem = pygame.image.load(
            os.path.join(BASE_DIR, "assets", "objetos", "bancada_trabalho.png")
        ).convert_alpha()

        #corta as margens transparentes e reduz pro tamanho do mapa
        imagem = imagem.subsurface(imagem.get_bounding_rect()).copy()
        altura = int(imagem.get_height() * self.LARGURA_SPRITE / imagem.get_width())
        self.imagem = pygame.transform.smoothscale(imagem, (self.LARGURA_SPRITE, altura))

        self.imagem_rect = self.imagem.get_rect(midbottom=(x, y))
        self.rect = self.imagem_rect.copy()

        #colisão: só a parte de baixo (o tampo e as gavetas), pro benicio poder passar "atrás" da parte de cima
        corte = int(self.imagem_rect.height * 0.45)
        self.rect_colisao = pygame.Rect(
            self.imagem_rect.left + 3,
            self.imagem_rect.top + corte,
            self.imagem_rect.width - 6,
            self.imagem_rect.height - corte
        )

        #área onde o benicio pode apertar E
        self.rect_interacao = self.rect_colisao.inflate(18, 18)