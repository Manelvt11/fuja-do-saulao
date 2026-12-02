from sistema_itens_mistura.objeto_mapa import ObjetoMapa
from sistema_itens_mistura.receitas import ITEM_PORTA
from sistema_dialogos.falas.objetos import DIALOGO_PORTA_TRANCADA

class Porta(ObjetoMapa):
    def __init__(self, x, y):
        super().__init__(x, y, 48, 64)
        self.trancada = True

    def interagir(self, jogador, game):
        tem_item_final = any(item.nome == ITEM_PORTA for item in jogador.inventario.itens)

        if tem_item_final:
            self.trancada = False
            game.iniciar_vitoria()
        else:
            game.dialogo.iniciar(DIALOGO_PORTA_TRANCADA)

    def desenhar(self, tela):
        import pygame
        cor = (60, 60, 70) if self.trancada else (40, 200, 90)
        pygame.draw.rect(tela, cor, self.rect)