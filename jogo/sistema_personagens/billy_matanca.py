import os
import pygame
from sistema_personagens.personagens import Personagem
from sistema_personagens.estado_billy import EstadoBilly
from sistema_personagens.ia_billy import BillyIA

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESCALA_SPRITE = 0.24

class BillyMatanca(Personagem):
    def __init__(self, x, y, velocidade=1.3):
        super().__init__(x, y, 16, 18, velocidade)

        caminho = os.path.join(BASE_DIR, "assets", "estranhesaulon", "criaturas", "billy", "billy_matanca.png")
        self.spritesheet = pygame.image.load(caminho).convert_alpha()
        self.frame_largura = self.spritesheet.get_width() // 6
        self.frame_altura = self.spritesheet.get_height() // 4
        self.velocidade_animacao = 8
        self.estado = EstadoBilly.PARADO
        self.ia = BillyIA(self)

    def atualizar(self, jogador, mapa):
        posicao_anterior = self.rect.topleft
        self.ia.atualizar(jogador, mapa)

        andando = self.rect.topleft != posicao_anterior and self.estado == EstadoBilly.PERSEGUINDO
        self.animar(andando)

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
        tamanho = (int(self.frame_largura * ESCALA_SPRITE), int(self.frame_altura * ESCALA_SPRITE))
        imagem = pygame.transform.scale(frame, tamanho)

        if self.estado == EstadoBilly.TELETRANSPORTANDO:
            imagem.set_alpha(90 if (pygame.time.get_ticks() // 100) % 2 else 210)
        else:
            imagem.set_alpha(230)

        imagem_rect = imagem.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 3))
        tela.blit(imagem, imagem_rect)
        self.desenhar_sombra(tela, largura=32, altura=10, alpha=100)