from sistema_personagens.personagens import Personagem
from sistema_personagens.ia_zumbi import ZumbiIA
import pygame
import os
from sistema_personagens.estado_zumbi import EstadoZumbi

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ESCALA_SPRITE = 0.19
SPRITE_LARGURA = int(168 * ESCALA_SPRITE)
SPRITE_ALTURA = int(264 * ESCALA_SPRITE)

class Zumbi(Personagem):
    def __init__(self, x, y, velocidade=0.8):
        super().__init__(x, y, 10, 7, velocidade)
        self.rect_corpo = pygame.Rect(self.rect.centerx - 5, self.rect.bottom - 5, 10, 5)
        self.frame_largura = 168
        self.frame_altura = 264
        self.frames_por_linha = 6
        self.velocidade_animacao = 8

        spritesheet = os.path.join(BASE_DIR, "assets", "estranhesaulon", "criaturas", "zumbi", "zumbi.png")
        self.spritesheet = pygame.image.load(spritesheet).convert_alpha()

        spritesheet_ataque = os.path.join(BASE_DIR, "assets", "estranhesaulon", "criaturas", "zumbi", "zumbi_atacando.png")
        self.spritesheet_ataque = pygame.image.load(spritesheet_ataque).convert_alpha()
        self.frame_ataque = 0

        self.ia = ZumbiIA(self)
        self.estado = EstadoZumbi.PERSEGUINDO

    def atualizar(self, jogador, mapa):
        posicao_anterior = self.rect.topleft
        self.ia.atualizar(jogador, mapa)

        if self.estado == EstadoZumbi.ATACANDO:
            self.frame_ataque = min(self.ia.tempo_ataque // 4, 5)
            andando = False
        else:
            self.frame_ataque = 0
            andando = self.pos_x != posicao_anterior[0] or self.pos_y != posicao_anterior[1]
            self.animar(andando)

    def desenhar(self, tela):
        linha = self.direcoes[self.direcao]

        if self.estado == EstadoZumbi.ATACANDO:
            spritesheet = self.spritesheet_ataque
            x_frame = self.frame_ataque * self.frame_largura
        else:
            spritesheet = self.spritesheet
            x_frame = self.frame_atual * self.frame_largura

        y_frame = linha * self.frame_altura
        frame = spritesheet.subsurface((x_frame, y_frame, self.frame_largura, self.frame_altura))

        imagem = pygame.transform.scale(frame, (29, 46))
        imagem.set_alpha(230)
        imagem_rect = imagem.get_rect(midbottom=(self.rect.centerx, self.rect.bottom))

        tela.blit(imagem, imagem_rect)
        self.desenhar_sombra(tela, largura=26, altura=10, alpha=110)