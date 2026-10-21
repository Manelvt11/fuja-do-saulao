import random
import pygame
from sistema_personagens.ia_inimigo import InimigoIA
from sistema_personagens.estado_billy import EstadoBilly
from sistema_personagens.fenda_estranheza import FendaEstranheza

class BillyIA(InimigoIA):
    def __init__(self, billy):
        super().__init__(billy)
        self.cooldown_teletransporte = 60
        self.tempo_teletransporte = 0
        self.cooldown_ataque = 0
        self.tempo_ataque = 0
        self.alcance_ataque = 100
        self.intervalo_teletransporte = 150
        self.duracao_teletransporte = 20
        self.duracao_ataque = 48
        self.intervalo_fendas = 12
        self.tempo_proxima_fenda = 0
        self.jogador = None
        self.fendas = []

    def mudar_estado(self, novo_estado):
        if self.inimigo.estado != novo_estado:
            self.inimigo.estado = novo_estado

    def atualizar(self, jogador, mapa):
        self.jogador = jogador
        self.atualizar_fendas(jogador)

        if self.cooldown_teletransporte > 0:
            self.cooldown_teletransporte -= 1

        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        distancia = pygame.Vector2(self.inimigo.rect.center).distance_to(jogador.rect.center)

        if self.inimigo.estado == EstadoBilly.TELETRANSPORTANDO:
            self.tempo_teletransporte += 1

            if self.tempo_teletransporte >= self.duracao_teletransporte:
                self._teletransportar(jogador, mapa)

            return

        if self.inimigo.estado == EstadoBilly.ATACANDO:
            self.tempo_ataque += 1

            if self.tempo_ataque >= self.duracao_ataque:
                self.tempo_ataque = 0
                self.cooldown_ataque = 180
                self.mudar_estado(EstadoBilly.PERSEGUINDO)

            return

        if distancia <= self.alcance_ataque and self.cooldown_ataque == 0:
            self.tempo_ataque = 0
            self.criar_fenda(jogador)
            self.mudar_estado(EstadoBilly.ATACANDO)
            return

        if self.cooldown_teletransporte == 0:
            self.tempo_teletransporte = 0
            self.mudar_estado(EstadoBilly.TELETRANSPORTANDO)
            return

        self.mudar_estado(EstadoBilly.PERSEGUINDO)
        self.atualizar_perseguicao(jogador, mapa)

    def _teletransportar(self, jogador, mapa):
        billy = self.inimigo
        centro = pygame.Vector2(jogador.rect.center)

        direcoes = {
            "baixo": pygame.Vector2(0, 1),
            "cima": pygame.Vector2(0, -1),
            "direita": pygame.Vector2(1, 0),
            "esquerda": pygame.Vector2(-1, 0),
        }

        direcao = direcoes.get(jogador.direcao,pygame.Vector2(1, 0))

        distancia = 65
        lados = [-1, 1]
        random.shuffle(lados)

        posicao_escolhida = None

        for lado in lados:
            deslocamento = direcao * distancia * lado

            x = round(centro.x + deslocamento.x - billy.rect.width / 2)
            y = round(centro.y + deslocamento.y - billy.rect.height / 2)

            teste = billy.rect.copy()
            teste.topleft = (x, y)

            dentro_do_mapa = ( teste.left >= 0 and teste.top >= 0 and teste.right <= mapa.largura and teste.bottom <= mapa.altura)

            colide_com_obstaculo = any(
                teste.colliderect(obs)
                for obs in mapa.obstaculos
            )

            if (dentro_do_mapa and not teste.colliderect(jogador.rect) and not colide_com_obstaculo):
                posicao_escolhida = (x, y)
                break

        if posicao_escolhida is None:
            for distancia_teste in (50, 40, 80, 95):
                for lado in lados:
                    deslocamento = direcao * distancia_teste * lado

                    x = round(
                        centro.x + deslocamento.x - billy.rect.width / 2
                    )
                    y = round(
                        centro.y + deslocamento.y - billy.rect.height / 2
                    )

                    teste = billy.rect.copy()
                    teste.topleft = (x, y)

                    if (
                        teste.left >= 0
                        and teste.top >= 0
                        and teste.right <= mapa.largura
                        and teste.bottom <= mapa.altura
                        and not teste.colliderect(jogador.rect)
                        and not any(
                            teste.colliderect(obs)
                            for obs in mapa.obstaculos
                        )
                    ):
                        posicao_escolhida = (x, y)
                        break

                if posicao_escolhida is not None:
                    break

        if posicao_escolhida is not None:
            x, y = posicao_escolhida

            billy.pos_x = float(x)
            billy.pos_y = float(y)
            billy.rect.topleft = (x, y)
            billy.atualizar_rect_corpo()

        self.tempo_teletransporte = 0
        self.cooldown_teletransporte = self.intervalo_teletransporte
        self.mudar_estado(EstadoBilly.PERSEGUINDO)

    def criar_fenda(self, jogador):
        billy = self.inimigo

        x = billy.rect.centerx
        y = billy.rect.centery

        self.fendas.append(FendaEstranheza(x, y, jogador))

    def atualizar_fendas(self, jogador):
        for fenda in self.fendas:
            fenda.atualizar(jogador)

        self.fendas = [fenda for fenda in self.fendas if fenda.ativa]

    def desenhar_fendas(self, tela):
        for fenda in self.fendas:
            fenda.desenhar(tela)