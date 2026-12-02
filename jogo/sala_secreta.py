import os
import pygame
from map import Map
from ritual import Ritual, Zodiaco, CamaraCriogenica

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class SalaSecreta(Map):
    #None = mostra a sala inteira na tela (sem zoom, sem câmera seguindo).
    #se quiser mais perto, coloque um número (1.0 = câmera seguindo o benicio, sem ampliar)
    ZOOM = None

    #quanto o benicio é ampliado dentro da sala (sprite, hitbox e velocidade juntos)
    ESCALA_JOGADOR = 2.0

    #o sala_secreta.tmx só tem a imagem de fundo (sem camadas de objetos),
    #então a saída, as colisões e o terminal são definidos aqui, em coordenadas da imagem (1376x768)
    def __init__(self):
        super().__init__(sala_secreta=True)

        self.visitada = False

        #onde o benicio aparece quando desce o alçapão (embaixo da escada)
        self.spawn = (1052, 235)

        #área da escada: perto dela, apertar E sobe de volta pro laboratório
        self.saida = [pygame.Rect(1019, 100, 80, 115)]

        #computador roxo da parede de cima: apertar E mostra o registro do Saulão
        self.terminal = pygame.Rect(490, 105, 125, 55)

        #paredes e móveis (valores aproximados da arte; aperte F2 no jogo pra ver e ajustar)
        self.obstaculos = [
            pygame.Rect(0, 0, 1376, 130),      #parede de cima (com os computadores e armários)
            pygame.Rect(0, 0, 52, 768),        #parede esquerda
            pygame.Rect(1326, 0, 50, 768),     #parede direita
            pygame.Rect(0, 730, 1376, 38),     #parede de baixo
            pygame.Rect(48, 105, 60, 160),     #armários da esquerda
            pygame.Rect(50, 485, 270, 250),    #pilha de computadores velhos
            pygame.Rect(295, 655, 305, 80),    #máquinas embaixo
            pygame.Rect(785, 650, 365, 85),    #armários e console embaixo à direita
            pygame.Rect(1255, 465, 75, 155),   #terminal da direita
        ]

        #ritual: zodíaco no centro do chão e a câmara onde o Jojo está congelado, logo acima dele
        self.ritual = Ritual()
        self.zodiaco = Zodiaco((690, 480), self.ritual)
        self.camara = CamaraCriogenica(690, 345, self.ritual)
        self.obstaculos.append(self.camara.rect)

        self.escada = self.carregar_escada()
        self.fonte_dica = None

    def carregar_escada(self):
        caminho = os.path.join(BASE_DIR, "assets", "objetos", "escada.png")
        imagem = pygame.image.load(caminho).convert_alpha()

        #recorta as margens transparentes, igual ao alçapão
        imagem = imagem.subsurface(imagem.get_bounding_rect()).copy()

        altura = 105
        largura = max(1, int(imagem.get_width() * altura / imagem.get_height()))
        return pygame.transform.smoothscale(imagem, (largura, altura))

    def zoom_para(self, largura_viewport, altura_viewport):
        if self.ZOOM is not None:
            return self.ZOOM

        #zoom que faz a sala caber inteira na janela
        return min(largura_viewport / self.largura, altura_viewport / self.altura)

    def jogador_na_saida(self, jogador):
        return self.saida[0].inflate(20, 20).colliderect(jogador.rect)

    def jogador_no_terminal(self, jogador):
        return self.terminal.inflate(20, 20).colliderect(jogador.rect)

    def jogador_no_zodiaco(self, jogador):
        return self.zodiaco.area.colliderect(jogador.rect)

    def objetos_ordenaveis(self):
        #objetos que precisam ser desenhados junto com os personagens (pra ficar na frente/atrás certo)
        return [self.camara]

    def desenhar(self, tela):
        tela.blit(self.fundo, (0, 0))
        self.zodiaco.desenhar(tela)
        area = self.saida[0]
        tela.blit(self.escada, self.escada.get_rect(midtop=(area.centerx, area.top)))

    def desenhar_debug(self, tela):
        super().desenhar_debug(tela)
        pygame.draw.rect(tela, (0, 255, 0), self.saida[0], 2)
        pygame.draw.rect(tela, (0, 200, 255), self.terminal, 2)
        pygame.draw.rect(tela, (255, 0, 255), self.zodiaco.area, 2)

    def desenhar_dica(self, tela, jogador):
        #mostra um [E] em cima do benicio quando ele está perto de algo que dá pra usar
        no_zodiaco = self.ritual.estado == Ritual.AGUARDANDO and self.jogador_no_zodiaco(jogador)

        if not (self.jogador_na_saida(jogador) or self.jogador_no_terminal(jogador) or no_zodiaco):
            return

        if self.fonte_dica is None:
            self.fonte_dica = pygame.font.SysFont("arial", 16, bold=True)

        texto = self.fonte_dica.render("[E]", True, (255, 255, 255))
        fundo = texto.get_rect(midbottom=(jogador.rect.centerx, jogador.rect.bottom - jogador.sprite_altura() - 6)).inflate(6, 4)
        pygame.draw.rect(tela, (15, 12, 28), fundo, border_radius=3)
        pygame.draw.rect(tela, (130, 100, 180), fundo, 1, border_radius=3)
        tela.blit(texto, texto.get_rect(center=fundo.center))