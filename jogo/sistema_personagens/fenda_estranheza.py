import os
import pygame

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class FendaEstranheza:
    def __init__(self, x, y, jogador, duracao=180, dano=1.5):
        caminho = os.path.join(BASE_DIR, "assets", "estranhesaulon","criaturas", "billy", "fenda_estranheza.png")
        self.imagem = pygame.image.load(caminho).convert_alpha()
        largura_original, altura_original = self.imagem.get_size()
        altura = 28
        largura = 48
        self.imagem = pygame.transform.smoothscale(self.imagem, (largura, altura))
        self.rect = self.imagem.get_rect(center=(x, y))

        direcao = pygame.Vector2(jogador.rect.center) - pygame.Vector2(x, y)

        if direcao.length_squared() > 0:
            direcao = direcao.normalize()

        self.velocidade = 3.0
        self.direcao = direcao
        self.duracao = duracao
        self.tempo = 0
        self.dano = dano
        self.ativa = True

    def atualizar(self, jogador):
        if not self.ativa:
            return

        self.tempo += 1

        if self.tempo >= self.duracao:
            self.ativa = False
            return

        movimento = self.direcao * self.velocidade
        self.rect.x += round(movimento.x)
        self.rect.y += round(movimento.y)

        if self.rect.colliderect(jogador.rect):
            jogador.receber_dano(self.dano)
            self.ativa = False

    def desenhar(self, tela):
        if self.ativa:
            tela.blit(self.imagem, self.rect)