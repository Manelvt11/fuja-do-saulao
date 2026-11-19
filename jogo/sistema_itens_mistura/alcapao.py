import os
import pygame

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Alcapao:
    def __init__(self, x, y, largura, altura):
        caminho_imagem = os.path.join(BASE_DIR, "assets", "objetos", "alcapao.png")
        imagem = pygame.image.load(caminho_imagem).convert_alpha()

        #recorta as margens transparentes do png
        area_visivel = imagem.get_bounding_rect()
        imagem = imagem.subsurface(area_visivel).copy()

        #redimensiona a arte para o tamanho definido no tiled
        self.imagem = pygame.transform.smoothscale(imagem, (max(1, largura), max(1, altura)))

        #mantem a posicao original do obj no mapa
        self.rect = self.imagem.get_rect(topleft=(x, y))

        self.aberto = False

    def jogador_proximo(self, jogador):
        return self.rect.inflate(40, 40).colliderect(jogador.rect)

    def interagir(self, jogador, jogo):
        if not self.aberto:
            self.aberto = True
            jogo.entrar_sala_secreta()

    def desenhar(self, tela):
        tela.blit(self.imagem, self.rect.topleft)