import os
import sys
import pygame
from sistema_menu.tela import Tela
from sistema_dialogos.falas.historia import PAGINAS


#Classe filha
#TelaHistoria herda de Tela: mostra a história em páginas, com o texto aparecendo letra por letra.
#ENTER/ESPAÇO completa o texto e passa a página, ESC pula tudo.
class TelaHistoria(Tela):
    CAMINHO_CAPA = os.path.join("assets", "telas", "capa.png")
    LETRAS_POR_SEGUNDO = 40

    def __init__(self, tela_pygame, relogio, largura, altura):
        super().__init__(tela_pygame, relogio, largura, altura, caminho_fundo=self.CAMINHO_CAPA)

        self.paginas = PAGINAS
        self.fonte = pygame.font.SysFont("arial", max(22, altura // 28))
        self.fonte_dica = pygame.font.SysFont("arial", max(14, altura // 55))

        #escurece a capa pro texto ficar legível
        self.sombra = pygame.Surface((largura, altura))
        self.sombra.fill((0, 0, 0))
        self.sombra.set_alpha(215)

    def processar_evento_botao(self, evento):
        #a história não usa botões do pygame_gui, o controle é pelo teclado
        pass

    def avancar(self):
        texto = self.paginas[self.pagina]

        #primeiro aperto: mostra a página inteira
        if self.letras_visiveis() < len(texto):
            self.inicio_pagina = pygame.time.get_ticks() - int(len(texto) / self.LETRAS_POR_SEGUNDO * 1000) - 1
            return

        self.pagina += 1
        self.inicio_pagina = pygame.time.get_ticks()

        if self.pagina >= len(self.paginas):
            self.resultado = "fim"
            self.rodando = False

    def letras_visiveis(self):
        return int((pygame.time.get_ticks() - self.inicio_pagina) / 1000.0 * self.LETRAS_POR_SEGUNDO)

    def desenhar_pagina(self):
        texto = self.paginas[self.pagina]
        restante = self.letras_visiveis()

        linhas = texto.split("\n")
        altura_linha = self.fonte.get_linesize() + 10
        y = self.altura // 2 - (len(linhas) * altura_linha) // 2

        for linha in linhas:
            parte = linha[:max(0, restante)]
            restante -= len(linha) + 1

            if parte:
                imagem = self.fonte.render(parte, True, (235, 230, 245))
                self.tela.blit(imagem, imagem.get_rect(midtop=(self.largura // 2, y)))

            y += altura_linha

        dica = self.fonte_dica.render("ENTER / ESPAÇO: continuar     ESC: pular", True, (140, 135, 155))
        self.tela.blit(dica, dica.get_rect(midbottom=(self.largura // 2, self.altura - 30)))

    def executar(self):
        self.rodando = True
        self.resultado = None
        self.pagina = 0
        self.inicio_pagina = pygame.time.get_ticks()

        while self.rodando:
            self.relogio.tick(self.fps)

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self.resultado = "pulou"
                        self.rodando = False

                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        self.avancar()

            if not self.rodando:
                break

            self.desenhar_fundo()
            self.tela.blit(self.sombra, (0, 0))
            self.desenhar_pagina()
            pygame.display.flip()

        return self.resultado