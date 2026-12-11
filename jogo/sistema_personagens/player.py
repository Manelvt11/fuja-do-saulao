import pygame
from sistema_personagens.personagens import Personagem
import os
from sistema_itens_mistura.inventario import Inventario
import random
from sistema_personagens.estado_benicio import EstadoBenicio

BASE_DIR = os.path.dirname(os.path.dirname((os.path.abspath(__file__))))

#classe filha
#A classe Benicio herda atributos e métodos da classe Personagem
#Além das características herdadas, Benício possui:
#sprites
#animação
#direção
#controle pelo teclado

#tamanho do sprite desenhado na tela
ESCALA_SPRITE = 0.19
SPRITE_LARGURA = int(155 * ESCALA_SPRITE)
SPRITE_ALTURA = int(246 * ESCALA_SPRITE)

class Benício(Personagem):
    def __init__(self, x, y, velocidade=float):
        super().__init__(x, y, 16, 18, velocidade)

        #escala_visual > 1 aumenta sprite, hitbox e velocidade juntos (usado na sala secreta)
        self.escala_visual = 1.0
        self.velocidade_base = velocidade

        spritesheet = os.path.join(BASE_DIR, "assets", "player", "spritesheet.png")
        self.spritesheet = pygame.image.load(spritesheet).convert_alpha()

        spritesheet_dano = os.path.join(BASE_DIR, "assets", "player", "benicio_dano.png")
        self.spritesheet_dano = pygame.image.load(spritesheet_dano).convert_alpha()

        caminho_pedra = os.path.join(BASE_DIR, "assets", "player", "benicio_pedra.png")
        self.spritesheet_pedra = pygame.image.load(caminho_pedra).convert_alpha()
        self.frame_pedra = 0
        self.tempo_frame_pedra = 0
        self.duracao_frame_pedra = 8

        #vida
        self.vida = 3
        self.cooldown_dano = 0

        self.petrificado = False
        self.tempo_petrificado = 0

        self.inventario = Inventario()

        #passos
        passos = os.path.join(BASE_DIR, "assets", "sounds", "passos")
        self.sons_passo = [
            pygame.mixer.Sound(os.path.join(passos, f"passo_benicio_{i}.wav"))
            for i in range(1, 5)
        ]
        for som in self.sons_passo:
            som.set_volume(0.5)

        self.intervalo_passo = 350
        self.tempo_ultimo_passo = 0

        self.distancia_desde_ultimo_passo = 0
        self.distancia_por_passo = 40 #pixels percorridos entre um passo e outro

        self.estado = EstadoBenicio.PARADO
        self.tempo_dano = 0
        self.duracao_dano = 32
        self.frame_dano = 0
        self.tempo_frame_dano = 0

    def definir_escala(self, escala):
        self.escala_visual = escala
        self.velocidade = self.velocidade_base * escala
        self.rect.size = (int(16 * escala), int(18 * escala))
        self.atualizar_rect_corpo()

    def sprite_largura(self):
        return int(SPRITE_LARGURA * self.escala_visual)

    def sprite_altura(self):
        return int(SPRITE_ALTURA * self.escala_visual)

    #movimentacao com teclado
    def controlar(self, obstaculos, largura_mapa=800, altura_mapa=600):
        if self.cooldown_dano > 0:
            self.cooldown_dano -= 1

        if self.petrificado:
            self.tempo_petrificado -= 1

            self.tempo_frame_pedra += 1
            if self.tempo_frame_pedra >= self.duracao_frame_pedra:
                self.tempo_frame_pedra = 0
                if self.frame_pedra < 7:
                    self.frame_pedra += 1

            if self.tempo_petrificado <= 0:
                self.petrificado = False
                self.frame_pedra = 0
                self.tempo_frame_pedra = 0

            else:
                return

        if self.estado == EstadoBenicio.DANO or self.estado == EstadoBenicio.MORTO:
            return

        teclas = pygame.key.get_pressed()
        movendo = False

        dx = 0
        dy = 0

        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            movendo = True
            dx -= self.velocidade
            self.direcao = "esquerda"

        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            movendo = True
            dx += self.velocidade
            self.direcao = "direita"

        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            movendo = True
            dy -= self.velocidade
            self.direcao = "cima"

        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            movendo = True
            dy += self.velocidade
            self.direcao = "baixo"

        if movendo:
            self.tocar_passo(self.velocidade)

        if dx != 0 and dy != 0:
            dx = int(dx * 0.92)
            dy = int(dy * 0.92)

        super().mover(dx, dy, obstaculos, largura_mapa, altura_mapa)
        if movendo:
            self.mudar_estado(EstadoBenicio.ANDANDO)
        else:
            self.mudar_estado(EstadoBenicio.PARADO)

        self.animar(dx != 0 or dy != 0)

    def receber_dano(self,dano=1):
        if self.cooldown_dano <= 0 and self.estado != EstadoBenicio.MORTO:
            self.vida -= dano
            self.cooldown_dano = 120 #2 segundos
            self.mudar_estado(EstadoBenicio.DANO)

            if self.vida <= 0:
                self.mudar_estado(EstadoBenicio.MORTO)

    def tocar_passo(self, distancia_percorrida):
        self.distancia_desde_ultimo_passo += distancia_percorrida

        if self.distancia_desde_ultimo_passo >= self.distancia_por_passo:
            som = random.choice(self.sons_passo)
            som.play()
            self.distancia_desde_ultimo_passo = 0

    def mudar_estado(self, novo_estado):
        if self.estado == novo_estado:
            return

        print(f"Benício: {self.estado.name} -> {novo_estado.name}")
        self.estado = novo_estado

        if novo_estado == EstadoBenicio.DANO:
            self.frame_dano = 0
            self.tempo_frame_dano = 0

    def atualizar_estado(self):
        if self.estado != EstadoBenicio.DANO:
            return

        self.tempo_frame_dano += 1

        duracoes = [5, 5, 6, 8, 10, 10, 7, 7]
        if self.tempo_frame_dano >= duracoes[self.frame_dano]:
            self.tempo_frame_dano = 0
            self.frame_dano += 1

        if self.frame_dano >= 8:
            self.frame_dano = 0
            self.mudar_estado(EstadoBenicio.PARADO)

    def desenhar(self, tela):
        if self.petrificado:
            linha = self.direcoes[self.direcao]
            x_frame = self.frame_pedra * 128
            y_frame = linha * 210
            frame = self.spritesheet_pedra.subsurface((x_frame, y_frame, 128, 210))
            imagem = pygame.transform.scale(frame, (self.sprite_largura(), self.sprite_altura()))
            imagem.set_alpha(230)
            imagem_rect = imagem.get_rect(midbottom=(self.rect.centerx + int(-5 * self.escala_visual), self.rect.bottom))
            tela.blit(imagem, imagem_rect)
            self.desenhar_sombra(tela, int(36 * self.escala_visual), int(14 * self.escala_visual))
            return

        if self.estado == EstadoBenicio.DANO:
            linha = self.direcoes[self.direcao]

            x_frame = self.frame_dano * self.frame_largura
            y_frame = linha * self.frame_altura
            frame = self.spritesheet_dano.subsurface((x_frame, y_frame, self.frame_largura, self.frame_altura))
            imagem = pygame.transform.scale(frame, (self.sprite_largura(), self.sprite_altura()))
            imagem.set_alpha(230)

            offset_x = int(-5 * self.escala_visual)
            imagem_rect = imagem.get_rect(midbottom=(self.rect.centerx + offset_x, self.rect.bottom))
            tela.blit(imagem, imagem_rect)

            self.desenhar_sombra(tela, int(36 * self.escala_visual), int(14 * self.escala_visual))
            return

        linha = self.direcoes[self.direcao]

        x_frame = self.frame_atual * self.frame_largura
        y_frame = linha * self.frame_altura

        frame = self.spritesheet.subsurface(
            (x_frame, y_frame, self.frame_largura, self.frame_altura)
        )

        #sprite
        imagem = pygame.transform.scale(frame, (self.sprite_largura(), self.sprite_altura()))

        imagem.set_alpha(230)

        offset_x = int(-5 * self.escala_visual)
        imagem_rect = imagem.get_rect(
            midbottom=(self.rect.centerx + offset_x, self.rect.bottom)
        )

        tela.blit(imagem, imagem_rect)

        #sombra
        self.desenhar_sombra(tela, int(36 * self.escala_visual), int(14 * self.escala_visual))

        #debug da hitbox
        #pygame.draw.rect(tela, (0, 255, 0), self.rect, 2)