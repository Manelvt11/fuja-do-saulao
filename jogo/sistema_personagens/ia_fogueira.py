import pygame
from sistema_personagens.estado_fogueira import EstadoFogueira
from sistema_personagens.ia_inimigo import InimigoIA

class FogueiraIA(InimigoIA):
    def __init__(self, fogueira):
        super().__init__(fogueira)
        self.cooldown_ataque = 0
        self.tempo_ataque = 0

    def mudar_estado(self, novo_estado):
        if self.inimigo.estado != novo_estado:
            print(f"fogueira: {self.inimigo.estado.name} -> {novo_estado.name}")
            self.inimigo.estado = novo_estado

    def atualizar(self, jogador, mapa):
        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        distancia = pygame.Vector2(self.inimigo.rect.center).distance_to(jogador.rect.center)

        if self.inimigo.estado == EstadoFogueira.ATACANDO:
            self.tempo_ataque += 1

            if self.tempo_ataque >= 48:
                jogador.receber_dano(0.5)
                self.tempo_ataque = 0
                self.cooldown_ataque = 90
                self.mudar_estado(EstadoFogueira.PARADA)
            return

        if distancia <= 30 and self.cooldown_ataque == 0:
            self.tempo_ataque = 0
            self.mudar_estado(EstadoFogueira.ATACANDO)
            return

        self.mudar_estado(EstadoFogueira.PARADA)
        self.atualizar_perseguicao(jogador, mapa)