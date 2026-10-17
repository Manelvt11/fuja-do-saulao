import pygame
from sistema_personagens.ia_inimigo import InimigoIA
from sistema_personagens.estado_morcego import EstadoMorcego
import random
import math

class MorcegoIA(InimigoIA):
    def __init__(self, morcego):
        super().__init__(morcego)
        self.cooldown_ataque = 0
        self.tempo_ataque = 0
        self.alcance_ataque = 100

    def mudar_estado(self, novo_estado):
        if self.inimigo.estado != novo_estado:
            self.inimigo.estado = novo_estado

    def atualizar(self, jogador, mapa):
        self.jogador = jogador

        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        distancia = pygame.Vector2(self.inimigo.rect.center).distance_to(jogador.rect.center)

        if self.inimigo.estado == EstadoMorcego.ATACANDO:
            self.tempo_ataque += 1

            if self.tempo_ataque >= 48:
                jogador.receber_dano(1.5)
                jogador.petrificado = True
                jogador.tempo_petrificado = 180
                jogador.frame_pedra = 0
                jogador.tempo_frame_pedra = 0
                self.tempo_ataque = 0
                self.cooldown_ataque = 180
                self.mudar_estado(EstadoMorcego.VOANDO)
            return

        if distancia <= self.alcance_ataque and self.cooldown_ataque == 0:
            self.tempo_ataque = 0
            self.mudar_estado(EstadoMorcego.ATACANDO)
            return

        self.mudar_estado(EstadoMorcego.VOANDO)
        self.atualizar_perseguicao(jogador, mapa)

    def desenhar_laser(self, tela):
        if self.inimigo.estado != EstadoMorcego.ATACANDO:
            return

        inicio = pygame.Vector2(self.inimigo.rect.center)
        fim = pygame.Vector2(self.jogador.rect.center)
        direcao = fim - inicio
        distancia = direcao.length()

        if distancia == 0:
            return

        perpendicular = pygame.Vector2(-direcao.y, direcao.x).normalize()
        tempo = pygame.time.get_ticks() / 100

        pontos = [inicio]
        segmentos = max(8, int(distancia / 9))

        for i in range(1, segmentos):
            progresso = i / segmentos
            centro = inicio.lerp(fim, progresso)
            tremor = random.uniform(-9, 9) + math.sin(tempo + i * 1.7) * 5
            pontos.append(centro + perpendicular * tremor)

        pontos.append(fim)
        pontos = [(int(p.x), int(p.y)) for p in pontos]

        pygame.draw.lines(tela, (35, 0, 55), False, pontos, 18)
        pygame.draw.lines(tela, (90, 0, 150), False, pontos, 11)
        pygame.draw.lines(tela, (180, 35, 255), False, pontos, 5)
        pygame.draw.lines(tela, (235, 190, 255), False, pontos, 2)

        for lado in (-1, 1):
            for _ in range(3):
                indice = random.randint(1, len(pontos) - 2)
                origem = pygame.Vector2(pontos[indice])
                fim_raio = origem + perpendicular * lado * random.randint(8, 24)
                meio = origem.lerp(fim_raio, 0.5)
                meio += pygame.Vector2(random.randint(-8, 8), random.randint(-8, 8))
                raio = [
                    (int(origem.x), int(origem.y)),
                    (int(meio.x), int(meio.y)),
                    (int(fim_raio.x), int(fim_raio.y))                
                ]
                pygame.draw.lines(tela, (115, 20, 190), False, raio, 3)
                pygame.draw.lines(tela, (220, 160, 255), False, raio, 1)

        for _ in range(12):
            posicao = inicio.lerp(fim, random.random())
            posicao += perpendicular * random.uniform(-13, 13)
            raio = random.randint(1, 3)
            cor = random.choice([
                (120, 0, 200),
                (190, 70, 255),
                (235, 210, 255)
            ])
            pygame.draw.circle(tela, cor, (int(posicao.x), int(posicao.y)), raio)