from sistema_personagens.personagens import Personagem
from sistema_personagens.ia_fogueira import FogueiraIA
from sistema_personagens.estado_fogueira import EstadoFogueira
import pygame
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SPRITE_LARGURA = 211
SPRITE_ALTURA = 211
ESCALA_SPRITE = 0.19

class FogueiraAranha(Personagem):
    def __init__(self, x, y):
        super().__init__(x, y, 18, 12, 1.4)

        self.frame_largura = 211
        self.frame_altura = 211
        self.frames_por_linha = 6
        self.velocidade_animacao = 8

        spritesheet = os.path.join(BASE_DIR, "assets", "estranhesaulon", "criaturas", "fogueira_aranha", "fogueira_aranha.png")
        imagem = pygame.image.load(spritesheet).convert_alpha()
        imagem = pygame.transform.scale(imagem, (1266, 844))
        self.spritesheet = imagem

        spritesheet_ataque = os.path.join(BASE_DIR, "assets", "estranhesaulon", "criaturas", "fogueira_aranha", "fogueira_atacando.png")
        imagem_ataque = pygame.image.load(spritesheet_ataque).convert_alpha()
        imagem_ataque = pygame.transform.scale(imagem_ataque, (1266, 844))
        self.spritesheet_ataque = imagem_ataque

        self.ia = FogueiraIA(self)
        self.estado = EstadoFogueira.PARADA

    def atualizar(self, jogador, mapa):
        self.ia.atualizar(jogador, mapa)
        if self.estado == EstadoFogueira.ATACANDO:
            self.frame_ataque = min(self.ia.tempo_ataque // 8, 5)
        else:
            self.frame_ataque = 0
            self.animar(True)

    def desenhar(self, tela):
        linha = self.direcoes[self.direcao]

        if self.estado == EstadoFogueira.ATACANDO:
            spritesheet = self.spritesheet_ataque
            x_frame = self.frame_ataque * self.frame_largura
        else:
            spritesheet = self.spritesheet
            x_frame = self.frame_atual * self.frame_largura

        y_frame = linha * self.frame_altura

        frame = spritesheet.subsurface((x_frame, y_frame, self.frame_largura, self.frame_altura))
        largura = int(self.frame_largura * ESCALA_SPRITE)
        altura = int(self.frame_altura * ESCALA_SPRITE)

        imagem = pygame.transform.scale(frame, (largura, altura))
        imagem.set_alpha(230)
        imagem_rect = imagem.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 8))

        tela.blit(imagem, imagem_rect)
        self.desenhar_sombra(tela, largura=32, altura=10, alpha=110)