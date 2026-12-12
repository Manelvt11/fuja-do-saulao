import math
import os
import pygame
from sistema_personagens.personagens import Personagem

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#nomes dos itens do ritual (têm que ser iguais em todo o jogo)
NOME_ACIDO = "Ácido Sulfúrico"
NOME_ROMERITANA = "Romeritana-67"
NOME_ARMA = "Arma do SuperJojo"
NOME_ACIDO_ESTRANHEZA = "Ácido de Estranheza"

#bancada de trabalho (onde se faz a Romeritana-67): centro da base dela no mapa, em (x, y).
#o Tiled tem prioridade: se existir a camada "bancada", esta posição não é usada
POSICAO_BANCADA = (400, 845)

SPRITESHEET_JOJO = ("superJojo", "superjojo.png")
JOJO_COLUNAS = 6
JOJO_LINHAS = 4

#luta contra o Saulão
SAULAO_VIDA = 12          #quantos tiros ele aguenta
DANO_PROJETIL = 1


def caminho_asset(*partes):
    return os.path.join(BASE_DIR, "assets", *partes)


def escalar(imagem, altura=None, largura=None):
    if altura is not None:
        largura = max(1, int(imagem.get_width() * altura / imagem.get_height()))
    elif largura is not None:
        altura = max(1, int(imagem.get_height() * largura / imagem.get_width()))

    return pygame.transform.smoothscale(imagem, (max(1, int(largura)), max(1, int(altura))))


def carregar_recortado(caminho):
    #carrega a imagem e corta as margens transparentes
    imagem = pygame.image.load(caminho).convert_alpha()
    return imagem.subsurface(imagem.get_bounding_rect()).copy()


class Ritual:
    #estado do ritual do zodíaco
    AGUARDANDO = 0   #esperando as oferendas
    INVOCANDO = 1    #câmara descongelando
    CONCLUIDO = 2    #SuperJojo já foi invocado

    FRAMES = 16
    DURACAO_FRAME = 0.3   #segundos por frame da câmara

    def __init__(self):
        self.estado = Ritual.AGUARDANDO
        self.tempo = 0.0

    @property
    def invocando(self):
        return self.estado == Ritual.INVOCANDO

    @property
    def frame(self):
        return min(Ritual.FRAMES - 1, int(self.tempo / Ritual.DURACAO_FRAME))

    def iniciar(self):
        self.estado = Ritual.INVOCANDO
        self.tempo = 0.0

    def atualizar(self, dt):
        #devolve True no instante em que a invocação termina
        self.tempo += dt

        if self.tempo >= Ritual.FRAMES * Ritual.DURACAO_FRAME:
            self.estado = Ritual.CONCLUIDO
            return True

        return False


class Zodiaco:
    #círculo desenhado no chão da sala secreta
    def __init__(self, centro, ritual, largura=250):
        self.centro = centro
        self.ritual = ritual

        imagem = pygame.image.load(caminho_asset("estranhesaulon", "zodiaco", "zodiaco.png")).convert_alpha()
        self.imagem = escalar(imagem, largura=largura)

        #área em que o benicio precisa estar pra usar o zodíaco
        self.area = pygame.Rect(0, 0, self.imagem.get_width(), self.imagem.get_height())
        self.area.center = centro

    def desenhar(self, tela):
        estado = self.ritual.estado

        if estado == Ritual.INVOCANDO:
            t = self.ritual.tempo

            #gira devagar e pulsa enquanto a câmara descongela
            girado = pygame.transform.rotozoom(self.imagem, t * 35, 1.0)
            tela.blit(girado, girado.get_rect(center=self.centro))

            pulso = (math.sin(t * 6) + 1) / 2
            lado = 340
            brilho = pygame.Surface((lado, lado), pygame.SRCALPHA)
            raio = int(self.imagem.get_width() / 2 * (0.65 + 0.45 * pulso))
            pygame.draw.circle(brilho, (190, 70, 255, int(70 + 90 * pulso)), (lado // 2, lado // 2), raio, 6)
            tela.blit(brilho, brilho.get_rect(center=self.centro))
            return

        #apagado até receber as oferendas; depois de usado fica mais escuro ainda
        self.imagem.set_alpha(150 if estado == Ritual.AGUARDANDO else 80)
        tela.blit(self.imagem, self.imagem.get_rect(center=self.centro))


class CamaraCriogenica:
    #câmara onde o Jojo está congelado. o rect é a base (colisão) e também serve pra ordenar o desenho
    ALTURA = 210

    def __init__(self, centro_x, base_y, ritual):
        self.ritual = ritual
        self.rect = pygame.Rect(0, 0, 100, 45)
        self.rect.midbottom = (centro_x, base_y)

        pasta = caminho_asset("superJojo", "camara")
        self.imagem_parada = escalar(carregar_recortado(os.path.join(pasta, "camara.png")), altura=self.ALTURA)

        #a folha de descongelamento tem 4x4 quadros
        folha = pygame.image.load(os.path.join(pasta, "camara_descongelando.png")).convert_alpha()
        larg = folha.get_width() // 4
        alt = folha.get_height() // 4

        quadros = [
            folha.subsurface((coluna * larg, linha * alt, larg, alt)).copy()
            for linha in range(4)
            for coluna in range(4)
        ]

        #corta todos os quadros pela mesma caixa, pra câmara não "pular" de lugar na animação
        caixa = quadros[0].get_bounding_rect().unionall([q.get_bounding_rect() for q in quadros[1:]])
        self.quadros = [escalar(q.subsurface(caixa).copy(), altura=self.ALTURA) for q in quadros]

    def desenhar(self, tela):
        estado = self.ritual.estado

        if estado == Ritual.AGUARDANDO:
            imagem = self.imagem_parada
        elif estado == Ritual.INVOCANDO:
            imagem = self.quadros[self.ritual.frame]
        else:
            imagem = self.quadros[-1]   #câmara aberta e vazia

        tela.blit(imagem, imagem.get_rect(midbottom=self.rect.midbottom))


class Projetil:
    VELOCIDADE = 3.4

    def __init__(self, origem, destino, imagem_base):
        self.pos = pygame.Vector2(origem)
        direcao = pygame.Vector2(destino) - self.pos

        if direcao.length() == 0:
            direcao = pygame.Vector2(1, 0)

        self.direcao = direcao.normalize()

        #a imagem aponta pra direita; rotate gira no sentido anti-horário e o y da tela desce
        angulo = -math.degrees(math.atan2(self.direcao.y, self.direcao.x))
        self.imagem = pygame.transform.rotate(imagem_base, angulo)

        self.vida = 150
        self.ativo = True

    @property
    def rect(self):
        return self.imagem.get_rect(center=(int(self.pos.x), int(self.pos.y)))

    def atualizar(self):
        self.pos += self.direcao * Projetil.VELOCIDADE
        self.vida -= 1

        if self.vida <= 0:
            self.ativo = False

    def desenhar(self, tela):
        tela.blit(self.imagem, self.rect)


class SuperJojo(Personagem):
    ALTURA_SPRITE = 54
    ALCANCE_TIRO = 190
    INTERVALO_TIRO = 45   #frames entre um tiro e outro

    def __init__(self, x, y):
        super().__init__(x, y, 12, 10, 1.4)

        self.velocidade_base = 1.4
        self.escala = 1.0
        self.armado = False
        self.recarga = 0
        self.tempo = 0.0

        self.projeteis = []
        self.impactos = []   #[posição, frames restantes]

        #spritesheet animada; se não existir, usa a imagem dele congelado
        caminho_sheet = caminho_asset(*SPRITESHEET_JOJO)
        self.spritesheet = None
        self.sprite_original = None

        if os.path.exists(caminho_sheet):
            self.spritesheet = pygame.image.load(caminho_sheet).convert_alpha()
            self.frames_por_linha = JOJO_COLUNAS
            self.frame_largura = self.spritesheet.get_width() // JOJO_COLUNAS
            self.frame_altura = self.spritesheet.get_height() // JOJO_LINHAS
        else:
            self.sprite_original = carregar_recortado(caminho_asset("superJojo", "jojo_congelado.png"))

        self.frames_escalados = []
        self.arma_original = carregar_recortado(caminho_asset("superJojo", "armas", "arma_superjojo.png"))
        self.projetil_imagem = escalar(
            carregar_recortado(caminho_asset("superJojo", "armas", "projetil.png")), largura=26
        )
        self.impacto_imagem = escalar(
            carregar_recortado(caminho_asset("superJojo", "armas", "projetil_colisao.png")), largura=30
        )

        self.definir_escala(1.0)
        self.colocar_pe(x, y)

    def definir_escala(self, escala):
        #muda sprite, hitbox e velocidade juntos (a sala secreta usa o mesmo fator do benicio)
        self.escala = escala
        self.velocidade = self.velocidade_base * escala
        self.rect.size = (int(12 * escala), int(10 * escala))

        if self.spritesheet is not None:
            #todos os quadros já na escala certa (assim não reduz imagem a cada frame)
            altura = self.ALTURA_SPRITE * escala
            self.frames_escalados = [
                [
                    escalar(
                        self.spritesheet.subsurface(
                            (coluna * self.frame_largura, linha * self.frame_altura, self.frame_largura, self.frame_altura)
                        ).copy(),
                        altura=altura
                    )
                    for coluna in range(JOJO_COLUNAS)
                ]
                for linha in range(JOJO_LINHAS)
            ]
        else:
            self.sprite = escalar(self.sprite_original, altura=self.ALTURA_SPRITE * escala)

        self.arma_imagem = escalar(self.arma_original, largura=24 * escala)
        self.atualizar_rect_corpo()

    def sprite_atual(self):
        if self.spritesheet is not None:
            linha = self.direcoes[self.direcao]
            return self.frames_escalados[linha][self.frame_atual % JOJO_COLUNAS]

        return self.sprite

    def rect_visual(self):
        #retângulo do desenho inteiro (o rect do Personagem é só o pé)
        return self.sprite_atual().get_rect(midbottom=(self.rect.centerx, self.rect.bottom))

    def colocar_pe(self, x, y):
        #posiciona pelo centro dos pés
        self.rect.midbottom = (int(x), int(y))
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.atualizar_rect_corpo()

    def perto_de(self, rect):
        distancia = pygame.Vector2(self.rect.center).distance_to(rect.center)
        return distancia <= 55 * self.escala

    def armar(self):
        self.armado = True

    def seguir(self, jogador, obstaculos, largura_mapa, altura_mapa):
        #se por algum motivo ficou dentro de um obstáculo, volta pro lado do benicio
        if any(self.rect.colliderect(obstaculo) for obstaculo in obstaculos):
            self.colocar_pe(jogador.rect.centerx, jogador.rect.bottom)
            self.animar(False)
            return

        #fica um pouco atrás do benicio
        alvo = pygame.Vector2(jogador.rect.centerx - 26 * self.escala, jogador.rect.bottom)
        pes = pygame.Vector2(self.rect.midbottom)
        diferenca = alvo - pes
        distancia = diferenca.length()

        if distancia > 320 * self.escala:
            self.colocar_pe(alvo.x, alvo.y)
            self.animar(False)
            return

        if distancia <= 6 * self.escala:
            self.animar(False)
            return

        passo = min(self.velocidade, distancia)
        direcao = diferenca / distancia
        self.atualizar_direcao(direcao.x, direcao.y)
        self.mover(direcao.x * passo, direcao.y * passo, obstaculos, largura_mapa, altura_mapa)
        self.animar(True)

    def atirar(self, alvo):
        if self.recarga > 0:
            self.recarga -= 1
            return

        if not self.armado or alvo is None:
            return

        origem = (self.rect.centerx, self.rect.bottom - int(self.sprite_atual().get_height() * 0.55))

        if pygame.Vector2(origem).distance_to(alvo.center) > self.ALCANCE_TIRO:
            return

        #vira pra onde está atirando
        self.atualizar_direcao(alvo.centerx - origem[0], alvo.centery - origem[1])

        self.projeteis.append(Projetil(origem, alvo.center, self.projetil_imagem))
        self.recarga = self.INTERVALO_TIRO

    def atualizar(self, jogador, obstaculos, largura_mapa, altura_mapa, alvo, dt):
        #devolve quantos tiros acertaram o alvo neste frame
        self.tempo += dt
        self.seguir(jogador, obstaculos, largura_mapa, altura_mapa)
        self.atirar(alvo)

        acertos = 0

        for projetil in self.projeteis:
            projetil.atualizar()

            if alvo is not None and projetil.ativo and projetil.rect.colliderect(alvo):
                projetil.ativo = False
                acertos += 1
                self.impactos.append([projetil.rect.center, 14])

        self.projeteis = [p for p in self.projeteis if p.ativo]

        for impacto in self.impactos:
            impacto[1] -= 1

        self.impactos = [i for i in self.impactos if i[1] > 0]

        return acertos

    def desenhar(self, tela):
        #aura azul no chão quando está armado
        if self.armado:
            pulso = (math.sin(self.tempo * 5) + 1) / 2
            largura = int(46 * self.escala)
            altura = int(18 * self.escala)
            aura = pygame.Surface((largura, altura), pygame.SRCALPHA)
            pygame.draw.ellipse(aura, (90, 200, 255, int(70 + 70 * pulso)), aura.get_rect())
            tela.blit(aura, aura.get_rect(center=(self.rect.centerx, self.rect.bottom - 2)))

        self.desenhar_sombra(tela, int(30 * self.escala), int(11 * self.escala))

        sprite = self.sprite_atual()
        posicao = sprite.get_rect(midbottom=(self.rect.centerx, self.rect.bottom))
        tela.blit(sprite, posicao)

        if self.armado:
            tela.blit(self.arma_imagem, self.arma_imagem.get_rect(
                midleft=(posicao.centerx + int(4 * self.escala), posicao.centery + int(6 * self.escala))
            ))

    def desenhar_efeitos(self, tela):
        #tiros e impactos ficam por cima de todo mundo
        for projetil in self.projeteis:
            projetil.desenhar(tela)

        for posicao, restante in self.impactos:
            imagem = self.impacto_imagem
            imagem.set_alpha(int(255 * restante / 14))
            tela.blit(imagem, imagem.get_rect(center=posicao))


class CenaImagem:
    #mostra uma imagem em tela cheia por alguns segundos (aparece e some suavemente)
    def __init__(self, caminho, duracao=3.0, depois=None):
        self.imagem = pygame.image.load(caminho).convert()
        self.duracao = duracao
        self.depois = depois
        self.tempo = 0.0
        self.terminou = False
        self.cache = None

    def atualizar(self, dt):
        self.tempo += dt

        if self.tempo >= self.duracao:
            self.terminou = True

    def pular(self):
        if self.tempo > 0.8:
            self.terminou = True

    def desenhar(self, tela):
        largura, altura = tela.get_size()

        if self.cache is None or self.cache.get_height() > altura or self.cache.get_width() > largura:
            fator = min(largura / self.imagem.get_width(), altura / self.imagem.get_height())
            self.cache = pygame.transform.smoothscale(
                self.imagem,
                (int(self.imagem.get_width() * fator), int(self.imagem.get_height() * fator))
            )

        fade = min(1.0, self.tempo / 0.35, (self.duracao - self.tempo) / 0.35)
        self.cache.set_alpha(int(255 * max(0.0, fade)))

        tela.fill((0, 0, 0))
        tela.blit(self.cache, self.cache.get_rect(center=tela.get_rect().center))