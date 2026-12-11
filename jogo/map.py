import pygame
import pytmx
import os
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Map:
    def __init__(self, sala_secreta=False):
        self.sala_secreta = sala_secreta

        if sala_secreta:
            nome_mapa = "sala_secreta.tmx"
            nome_fundo = "sala_secreta.jpeg"
        else:
            nome_mapa = "laboratorio-tiled.tmx"
            nome_fundo = "mapa.png"

        pasta = os.path.join(BASE_DIR, "assets", "cenario", "laboratorio")
        caminho_tmx = os.path.join(pasta, nome_mapa)
        caminho_fundo = os.path.join(pasta, nome_fundo)
        
        self.tmx = pytmx.load_pygame(caminho_tmx)

        #tamanho do mundo agora vem direto do próprio mapa (tiles x tamanho do tile)
        self.largura = self.tmx.width * self.tmx.tilewidth
        self.altura = self.tmx.height * self.tmx.tileheight

        self.fundo = pygame.image.load(caminho_fundo).convert()
        self.fundo = pygame.transform.scale(self.fundo, (self.largura, self.altura))

        self.itens = []
        self.estranheza = []
        self.cogumelos = []
        self.alcapao = []
        self.bancada = None

        nomes_camadas = [camada.name for camada in self.tmx.layers]
        if "itens" in nomes_camadas:
            for obj in self.tmx.get_layer_by_name("itens"):
                self.itens.append((obj.name, obj.x, obj.y))

        if "estranheza" in nomes_camadas:
            for obj in self.tmx.get_layer_by_name("estranheza"):
                self.estranheza.append((obj.x, obj.y))

        if "cogumelo" in nomes_camadas:
            for obj in self.tmx.get_layer_by_name("cogumelo"):
                self.cogumelos.append((obj.x, obj.y))

        if "alcapao" in nomes_camadas:
            for obj in self.tmx.get_layer_by_name("alcapao"):
                self.alcapao.append((int(obj.x), int(obj.y), int(obj.width), int(obj.height)))

        #bancada de trabalho: camada de objetos "bancada" com UM objeto (ponto ou retângulo).
        #a posição usada é o centro da base do objeto
        if "bancada" in nomes_camadas:
            for obj in self.tmx.get_layer_by_name("bancada"):
                largura_obj = getattr(obj, "width", 0) or 0
                altura_obj = getattr(obj, "height", 0) or 0
                self.bancada = (int(obj.x + largura_obj / 2), int(obj.y + altura_obj))
                break

        self.saida = []
        if "saida" in nomes_camadas:
            camada_saida = self.tmx.get_layer_by_name("saida")
            for obj in camada_saida:
                self.saida.append(pygame.Rect(int(obj.x), int(obj.y), int(obj.width), int(obj.height)))

        self.escada = None
        if sala_secreta and self.saida:
            caminho_escada = os.path.join(BASE_DIR, "assets", "objetos", "escada.png")
            imagem = pygame.image.load(caminho_escada).convert_alpha()
            area = self.saida[0]

            self.escada = pygame.transform.smoothscale(imagem, (area.width, area.height))

        self.obstaculos = []

        if "colisoes" in nomes_camadas:
            self.obstaculos = [
                pygame.Rect(
                    int(obj.x),
                    int(obj.y),
                    int(obj.width),
                    int(obj.height)
                )
                for obj in self.tmx.get_layer_by_name("colisoes")
            ]

        self.tile_size = self.tmx.tilewidth
        colunas = self.largura // self.tile_size
        linhas = self.altura // self.tile_size

        self.grid = [[1 for _ in range(colunas)] for _ in range(linhas)]

        margem_x = 7
        margem_y = 5

        for obs in self.obstaculos:
            obstaculo = obs.inflate(margem_x * 2, margem_y * 2)
        
            for y in range(linhas):
                for x in range(colunas):
                    tile_rect = pygame.Rect(
                        x * self.tile_size,
                        y * self.tile_size,
                        self.tile_size,
                        self.tile_size
                    )
        
                    if tile_rect.colliderect(obstaculo):
                        self.grid[y][x] = 0

    def encontrar_posicao_livre(self, largura,altura):
        while True:
            x = random.randint(0, self.largura - largura)
            y = random.randint(0, self.altura - altura)
            rect = pygame.Rect(x, y, largura, altura)

            if not any(rect.colliderect(obs) for obs in self.obstaculos):
                return x, y

    def desenhar(self, tela):
        tela.blit(self.fundo, (0, 0))

        if self.escada:
            tela.blit(self.escada, self.saida[0].topleft)

    def desenhar_debug(self, tela):
        for obs in self.obstaculos:
            pygame.draw.rect(tela, (255, 0, 0), obs, 2)