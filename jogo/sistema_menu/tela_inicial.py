import os
import pygame
import pygame_gui
from sistema_menu.tela import Tela
from sistema_menu.tela_creditos import TelaCreditos
from sistema_menu.tela_historia import TelaHistoria

#Classe filha
#TelaInicial herda de Tela. É o menu principal: Jogar, História, Créditos, Sair
class TelaInicial(Tela):
    CAMINHO_CAPA = os.path.join("assets", "telas", "capa.png")
    CAMINHO_MUSICA = os.path.join("assets", "sounds", "tela_inicial_som.wav")

    def __init__(self, tela_pygame, relogio, largura, altura):
        super().__init__(tela_pygame, relogio, largura, altura, caminho_fundo=self.CAMINHO_CAPA)

        pygame.mixer.music.load(self.CAMINHO_MUSICA)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)

        largura_botao = 160
        altura_botao = 55
        espaco = 10
        largura_total = largura_botao * 4 + espaco * 3
        inicio_x = self.tela.get_rect().centerx - largura_total // 2 + 100
        inicio_y = self.tela.get_rect().centery + 260

        self.botao_jogar = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((inicio_x, inicio_y), (largura_botao, altura_botao)),
            text="Jogar",
            manager=self.gerenciador,
        )

        self.botao_historia = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((inicio_x + largura_botao + espaco, inicio_y), (largura_botao, altura_botao)),
            text="História",
            manager=self.gerenciador,
        )

        self.botao_creditos = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((inicio_x + 2 * (largura_botao + espaco), inicio_y), (largura_botao, altura_botao)),
            text="Créditos",
            manager=self.gerenciador,
        )

        self.botao_sair = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((inicio_x + 3 * (largura_botao + espaco), inicio_y), (largura_botao, altura_botao)),
            text="Sair",
            manager=self.gerenciador,
        )

        #a TelaInicial guarda uma TelaCreditos pronta pra abrir quando o jogador clicar
        self.tela_creditos = TelaCreditos(tela_pygame, relogio, largura, altura, self.CAMINHO_CAPA)

        #idem pra história; historia_vista evita mostrar de novo ao apertar Jogar
        self.tela_historia = TelaHistoria(tela_pygame, relogio, largura, altura)
        self.historia_vista = False


    def processar_evento_botao(self, evento):
        if evento.type == pygame_gui.UI_BUTTON_PRESSED:
            if evento.ui_element == self.botao_jogar:
                pygame.mixer.music.stop()
                self.resultado = "jogar"
                self.rodando = False

            elif evento.ui_element == self.botao_historia:
                self.tela_historia.executar()
                self.historia_vista = True

            elif evento.ui_element == self.botao_creditos:
                self.tela_creditos.executar()

            elif evento.ui_element == self.botao_sair:
                pygame.mixer.music.stop()
                self.resultado = "sair"
                self.rodando = False