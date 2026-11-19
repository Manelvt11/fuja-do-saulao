import pygame
from map import Map

class SalaSecreta(Map):
    def __init__(self):
        super().__init__(sala_secreta=True)
        print("CLASSE SALA SECRETA CARREGADA")
        print("Tamanho do fundo:", self.fundo.get_size())
        print("Escala:", self.escala_cenario)

        self.escala_cenario = 0.75

        largura = int(self.largura * self.escala_cenario)
        altura = int(self.altura * self.escala_cenario)

        imagem_reduzida = pygame.transform.smoothscale(self.fundo, (largura, altura))

        self.fundo = pygame.Surface((self.largura, self.altura))

        self.fundo.fill((0, 0, 0))

        self.offset_x = (self.largura - largura) // 2
        self.offset_y = (self.altura - altura) // 2

        self.fundo.blit(imagem_reduzida, (self.offset_x, self.offset_y))

        self.saida = [
            pygame.Rect(
                int(rect.x * self.escala_cenario + self.offset_x),
                int(rect.y * self.escala_cenario + self.offset_y),
                int(rect.width * self.escala_cenario),
                int(rect.height * self.escala_cenario)
            )
            for rect in self.saida
        ]

        if self.escada and self.saida:
            self.escada = pygame.transform.smoothscale(self.escada, self.saida[0].size)

    def desenhar(self, tela):
        tela.blit(self.fundo, (0, 0))
        print("DESENHANDO SALA SECRETA")

        if self.escada and self.saida:
            tela.blit(self.escada, self.saida[0].topleft)
