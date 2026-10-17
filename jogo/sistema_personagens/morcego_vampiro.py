from sistema_personagens.personagens import Personagem
from sistema_personagens.estado_morcego import EstadoMorcego
import pygame
import os
from sistema_personagens.ia_morcego import MorcegoIA

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ESCALA_SPRITE = 0.24

class MorcegoVampiroGigante(Personagem):
    def __init__(self, x, y):
        super().__init__(x, y, 18, 12, 0.4)
        self.frame_largura = 170
        self.frame_altura = 256
        self.frames_por_linha = 6
        self.velocidade_animacao = 8

        caminho = os.path.join(BASE_DIR, "assets", "estranhesaulon", "criaturas", "morcego_vampiro", "morcego_vampiro.png")
        imagem = pygame.image.load(caminho).convert_alpha()
        self.spritesheet = pygame.transform.scale(imagem, (1020, 1024))

        self.estado = EstadoMorcego.VOANDO
        self.ia = MorcegoIA(self)

    def atualizar(self, jogador, mapa):
        self.ia.atualizar(jogador, mapa)
        self.animar(True)

    def desenhar(self, tela):
        linhas = {
            "baixo": 0,
            "cima": 1,
            "direita": 2,
            "esquerda": 3
        }
        linha = linhas[self.direcao]
        x_frame = self.frame_atual * self.frame_largura
        y_frame = linha * self.frame_altura

        frame = self.spritesheet.subsurface((x_frame, y_frame, self.frame_largura, self.frame_altura))
        largura = int(self.frame_largura * ESCALA_SPRITE)
        altura = int(self.frame_altura * ESCALA_SPRITE)
        imagem = pygame.transform.scale(frame, (largura, altura))
        imagem.set_alpha(230)

        imagem_rect = imagem.get_rect(midbottom=(self.rect.centerx, self.rect.bottom - 5))
        tela.blit(imagem, imagem_rect)
        self.desenhar_sombra(tela, largura=36, altura=10, alpha=100)