import pygame
from sistema_personagens.player import Benício
from sistema_personagens.inimigo import Saulao
from map import Map
from hud import HUD
from camera import Camera
from sistema_itens_mistura.item import Item
from sistema_menu.tela_inicial import TelaInicial
from estado import Estado
import os
import pygame_gui
from sistema_itens_mistura.mesa_mistura import MesaMistura
from sistema_itens_mistura.bancada_trabalho import BancadaTrabalho
from sistema_itens_mistura.porta import Porta
from tema_ui import montar_tema
from sistema_diario.diario import Diario
from sistema_menu.tela_vitoria import TelaVitoria
from sistema_personagens.estado_benicio import EstadoBenicio
from sistema_menu.tela_derrota import TelaDerrota
from sistema_ambientacao.iluminacao import Iluminacao
from sistema_ambientacao.fendas_estranheza import FendasEstranheza
from sistema_menu.tela_estranha import TelaEstranha
from sistema_personagens.gnomo import Gnomo
from sistema_ambientacao.cogumelo import Cogumelos
from sistema_personagens.zumbi import Zumbi
from sistema_personagens.fogueira_aranha import FogueiraAranha
from sistema_personagens.morcego_vampiro import MorcegoVampiroGigante
from sistema_personagens.billy_matanca import BillyMatanca
from sistema_itens_mistura.alcapao import Alcapao
from sistema_dialogos.dialogo import Dialogo
from sistema_dialogos.falas.diario import DIALOGO_DESCOBERTA
from sala_secreta import SalaSecreta
from sistema_menu.tela_historia import TelaHistoria
from sistema_dialogos.falas.eventos import (
    DIALOGO_INICIO,
    DIALOGO_PRIMEIRO_ESTRANHESAULON,
    DIALOGO_SALA_SECRETA,
)
from sistema_dialogos.falas.objetos import (
    DIALOGO_TERMINAL,
    DIALOGO_ZODIACO_APAGADO,
    DIALOGO_RITUAL_INICIO,
    DIALOGO_MESA_PRIMEIRA_VEZ,
    DIALOGO_INVENTARIO_CHEIO,
    DIALOGO_BANCADA_PRIMEIRA_VEZ,
    DIALOGO_BANCADA_SEM_PISTA,
    FALAS_CRAFT
)
from sistema_dialogos.falas.personagens import DIALOGO_SAULAO_ENCONTRO
from sistema_dialogos.falas.eventos import DIALOGO_JOJO_INVOCADO, DIALOGO_JOJO_ARMADO, DIALOGO_SAULAO_MORTE
from ritual import (
    NOME_ACIDO,
    NOME_ROMERITANA,
    NOME_ARMA,
    NOME_ACIDO_ESTRANHEZA,
    POSICAO_BANCADA,
    SAULAO_VIDA,
    DANO_PROJETIL,
    Ritual,
    SuperJojo,
    CenaImagem,
)

#tamanho da janela que o jogador vê (viewport), não é mais o tamanho do mapa
LARGURA_VIEWPORT = 800
ALTURA_VIEWPORT = 600

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Game:
    def __init__(self):
        #tela e configurações
        pygame.mixer.init()

        self.tela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.largura_tela, self.altura_tela = self.tela.get_size()

        pygame.display.set_caption("Fuja do Saulão")

        self.som_gameplay = os.path.join(BASE_DIR, "assets", "sounds", "som_jogo.wav")
        pygame.mixer.music.load(self.som_gameplay)
        pygame.mixer.music.set_volume(0.6)

        self.clock = pygame.time.Clock()
        self.FPS = 60

        #interface
        caminho_tema = montar_tema(BASE_DIR)
        self.gerente_ui = pygame_gui.UIManager((self.largura_tela, self.altura_tela), caminho_tema)
        self.gerente_ui.preload_fonts([
            {'name': 'arial', 'point_size': 18, 'style': 'bold', 'antialiased': '1'}
        ])

        #mapa
        self.mapa = Map()

        #a sala secreta é um mapa à parte: guardamos os dois e trocamos entre eles
        self.mapa_laboratorio = self.mapa
        self.sala_secreta = None
        self.na_sala_secreta = False
        self.posicao_laboratorio = (0, 0)
        self.primeiro_estranhesaulon_visto = False

        self.alcapoes = [Alcapao(x, y, largura, altura) for x, y, largura, altura in self.mapa.alcapao]

        self.fendas_estranheza = FendasEstranheza(self.mapa.estranheza)
        self.cogumelos = Cogumelos(self.mapa.cogumelos)

        #sistemas do mapa
        self.mesa_mistura = MesaMistura(464, 800)
        self.porta = Porta(446, 870)
        self.mapa.obstaculos.append(self.mesa_mistura.rect_colisao)

        #segunda mesa de craft: a bancada de trabalho (Romeritana-67)
        #posição vem da camada "bancada" do Tiled; se não existir, usa POSICAO_BANCADA (ritual.py)
        self.bancada = BancadaTrabalho(*(self.mapa.bancada or POSICAO_BANCADA))
        self.mapa.obstaculos.append(self.bancada.rect_colisao)

        #superficies do jogo
        #tela_base = viewport (o que realmente aparece na tela, antes de escalar pra fullscreen)
        self.tela_base = pygame.Surface((LARGURA_VIEWPORT, ALTURA_VIEWPORT))
        self.mundo = pygame.Surface((self.mapa.largura, self.mapa.altura))

        #tela do estranhesaulon
        self.tela_estranha = TelaEstranha((LARGURA_VIEWPORT, ALTURA_VIEWPORT))

        #personagens
        x,y = self.mapa.encontrar_posicao_livre(16, 18)
        self.player = Benício(x,y, 1.3)
        self.saulao = Saulao(200, 200, velocidade=1.0)

        self.gnomos = []
        for _ in range(3):
            x, y = self.mapa.encontrar_posicao_livre(8, 6)
            self.gnomos.append(Gnomo(x, y))

        self.zumbis = []
        for _ in range(3):
            x, y = self.mapa.encontrar_posicao_livre(10, 7)
            self.zumbis.append(Zumbi(x, y))

        self.fogueiras = []
        for _ in range(2):
            x, y = self.mapa.encontrar_posicao_livre(18, 12)
            self.fogueiras.append(FogueiraAranha(x, y))

        x_morcego, y_morcego = self.mapa.encontrar_posicao_livre(18, 12)
        self.morcego = MorcegoVampiroGigante(x_morcego, y_morcego)

        x_billy, y_billy = self.mapa.encontrar_posicao_livre(16, 18)
        self.billy = BillyMatanca(x_billy, y_billy, velocidade=0.9)

        #ciclo estranhesaulon
        self.estranhesaulon_ativo = False
        self.tempo_ciclo_estranhesaulon = 0
        self.duracao_normal = 120
        self.duracao_estranhesaulon = 90
        self.primeira_fase_normal = True

        #controle da entrada dos inimigos
        self.tempo_fase_estranhesaulon = 0
        self.tempo_entrada_zumbis= 20
        self.tempo_entrada_fogueiras = 40
        self.tempo_entrada_billy = 60
        self.zumbis_ativos = False
        self.fogueiras_ativas = False
        self.billy_ativo = False
        self.gnomos_ativos = False

        #telas de resultado
        #cena de vitoria
        self.tela_vitoria = TelaVitoria(self.tela, self.clock, self.largura_tela, self.altura_tela)
        #cena de derrota
        self.tela_derrota = TelaDerrota(self.tela, self.clock, self.largura_tela, self.altura_tela)

        #interface do jogo
        self.hud = HUD()

        self.diario = Diario(self.tela_base, self.clock)
        self.diario_aberto = False
        self.dialogo = Dialogo()
        self.diario_encontrado = False

        #câmera
        ZOOM = 2.6

        self.camera = Camera(
            LARGURA_VIEWPORT, ALTURA_VIEWPORT,
            self.mapa.largura, self.mapa.altura,
            zoom=ZOOM
        )

        #superfície reutilizada todo frame pra guardar o recorte do mundo
        #antes de ampliar (evita recriar a Surface a cada desenhar())
        self.recorte = pygame.Surface(
            (self.camera.largura_captura, self.camera.altura_captura)
        )

        #itens (só os que estão no mapa do Tiled; arma, tênis, cabeça de gnomo e Romeritana são craftados)
        self.itens = [
            Item(nome, x, y, tamanho=24 if nome.lower() == "diario" else 48)
            for nome,x,y in self.mapa.itens
        ]

        #SuperJojo e luta contra o Saulão
        self.superjojo = None
        self.saulao_vida = SAULAO_VIDA
        self.saulao_morto = False
        self.saulao_congelado = 0
        self.saulao_velocidade_base = self.saulao.velocidade
        self.tinta_gelo = pygame.Surface((24, 46), pygame.SRCALPHA)
        self.tinta_gelo.fill((120, 220, 255, 90))
        self.fonte_barra = pygame.font.SysFont("arial", 13, bold=True)
        self.cena = None

        #falas que só acontecem uma vez
        self.mesa_vista = False
        self.saulao_encontro_visto = False

        self.bancada_vista = False
        self.terminal_lido = False

        #dicas de próximo passo que esperam a mesa de craft fechar pra aparecer
        self.falas_pendentes = []    

        #ambientação
        self.iluminacao = Iluminacao()

        #estado do jogo
        self.rodando = True
        self.DEBUG = False
        self.estado = Estado.JOGANDO
        self.tempo_restante = 12 * 60

        self.fonte_dica = pygame.font.SysFont("arial", 15, bold=True)

    def tratar_eventos(self):
        for evento in pygame.event.get():
            #cena em tela cheia (SuperJojo): E, Enter, Espaço ou Esc pulam
            if self.cena is not None:
                if evento.type == pygame.QUIT:
                    self.rodando = False

                elif evento.type == pygame.KEYDOWN and evento.key in (pygame.K_e, pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                    self.cena.pular()

                continue

            if self.diario_aberto:
                if evento.type == pygame.QUIT:
                    self.rodando = False

                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self.diario_aberto = False

                    elif evento.key == pygame.K_RIGHT:
                        if self.diario.pagina_atual + 2 < len(self.diario.paginas):
                            self.diario.pagina_atual += 2

                    elif evento.key == pygame.K_LEFT:
                        if self.diario.pagina_atual - 2 >= 0:
                            self.diario.pagina_atual -= 2
                continue

            if self.dialogo.ativo:
                if evento.type == pygame.QUIT:
                    self.rodando = False

                else:
                    self.dialogo.tratar_evento(evento)

                continue

            self.gerente_ui.process_events(evento)
            self.mesa_mistura.processar_evento(evento)
            self.bancada.processar_evento(evento)

            if evento.type == pygame.QUIT:
                self.rodando = False
                continue

            if evento.type != pygame.KEYDOWN:
                continue

            if evento.key == pygame.K_ESCAPE:
                self.rodando = False

            elif evento.key == pygame.K_F2:
                #mostra as colisões (vermelho) e a hitbox do benicio (verde)
                self.DEBUG = not self.DEBUG

            elif evento.key == pygame.K_F1:
                if self.estado == Estado.JOGANDO and self.diario_encontrado:
                    self.diario_aberto = True

            elif evento.key == pygame.K_e:
                if self.estado != Estado.JOGANDO:
                    continue

                #entregar a arma ao SuperJojo (só age se ele estiver perto e o benicio tiver a arma)
                if self.tentar_armar_superjojo():
                    continue

                #dentro da sala secreta só valem os objetos da própria sala
                if self.na_sala_secreta:
                    self.interagir_sala_secreta()
                    continue

                if self.mesa_mistura.jogador_proximo(self.player):
                    if not self.mesa_vista:
                        #primeira vez na mesa: fala do Benício (aperte E de novo pra abrir)
                        self.mesa_vista = True
                        self.dialogo.iniciar(DIALOGO_MESA_PRIMEIRA_VEZ)
                    else:
                        self.mesa_mistura.interagir(self.player, self)

                elif self.bancada.jogador_proximo(self.player):
                    if not self.bancada_vista:
                        #primeira vez: o Benício comenta o que dá pra fazer aqui (aperte E de novo pra abrir)
                        self.bancada_vista = True
                        self.dialogo.iniciar(DIALOGO_BANCADA_PRIMEIRA_VEZ if self.terminal_lido else DIALOGO_BANCADA_SEM_PISTA)
                    else:
                        self.bancada.interagir(self.player, self)

                elif self.porta.jogador_proximo(self.player):
                    self.porta.interagir(self.player, self)

                else:
                    alcapao_proximo = next((alcapao for alcapao in self.alcapoes if alcapao.jogador_proximo(self.player)), None)

                    if alcapao_proximo:
                        alcapao_proximo.interagir(self.player, self)
                    else:
                        if not self.interagir_diario():
                            self.coletar_item()

            elif evento.key == pygame.K_q:
                if self.estado == Estado.JOGANDO and not self.na_sala_secreta:
                    self.dropar_item()

    def atualizar(self, dt):
        self.gerente_ui.update(dt)

        if self.diario_aberto:
            return

        if self.cena is not None:
            self.cena.atualizar(dt)

            if self.cena.terminou:
                depois = self.cena.depois
                self.cena = None

                if depois:
                    depois()

            return

        if self.dialogo.ativo:
            return

        if self.estado != Estado.JOGANDO:
            return

        #invocação do SuperJojo: a câmara descongela e o resto do jogo espera
        if self.sala_secreta is not None and self.sala_secreta.ritual.invocando:
            if self.sala_secreta.ritual.atualizar(dt):
                self.concluir_invocacao()

            return

        self.tempo_restante -= dt

        self.atualizar_ciclo_estranhesaulon(dt)
        self.atualizar_entrada_inimigos(dt)

        self.fendas_estranheza.atualizar(dt)
        self.cogumelos.atualizar(dt)

        if self.tempo_restante <= 0:
            self.tempo_restante = 0
            self.iniciar_derrota()
            return

        if self.mesa_mistura.aberta or self.bancada.aberta:
            return

        #dica do próximo passo depois de craftar (só aparece com a mesa fechada)
        if self.falas_pendentes:
            self.dialogo.iniciar(self.falas_pendentes.pop(0))
            return

        self.player.controlar(
            self.mapa.obstaculos,
            self.mapa.largura,
            self.mapa.altura
        )
        self.player.atualizar_estado()

        if self.player.estado == EstadoBenicio.MORTO:
            self.iniciar_derrota()
            return

        self.atualizar_superjojo(dt)

        #sala secreta = sala segura: Saulão e as criaturas esperam lá fora
        if self.na_sala_secreta:
            self.tela_estranha.atualizar(dt)
            return

        if not self.saulao_morto:
            #tiro do Jojo congela o Saulão por um instante (ele anda bem mais devagar)
            if self.saulao_congelado > 0:
                self.saulao_congelado -= 1
                self.saulao.velocidade = self.saulao_velocidade_base * 0.3
            else:
                self.saulao.velocidade = self.saulao_velocidade_base

            self.saulao.atualizar_ia(self.player, self.mapa)
            self.saulao.atualizar_animacao(self.player)
            self.saulao.atualizar_flutuacao(dt)

            #primeira vez que o Saulão chega perto
            if not self.saulao_encontro_visto:
                distancia = pygame.Vector2(self.saulao.rect.center).distance_to(self.player.rect.center)

                if distancia < 90:
                    self.saulao_encontro_visto = True
                    self.dialogo.iniciar(DIALOGO_SAULAO_ENCONTRO)

        self.tela_estranha.atualizar(dt)

        if self.estranhesaulon_ativo:
            if self.gnomos_ativos:
                for gnomo in self.gnomos:
                    gnomo.atualizar(self.player, self.mapa)

            if self.zumbis_ativos:
                for zumbi in self.zumbis:
                    zumbi.atualizar(self.player, self.mapa)

            if self.fogueiras_ativas:
                for fogueira in self.fogueiras:
                    fogueira.atualizar(self.player, self.mapa)

            #morcego permanece durante toda a fase
            self.morcego.atualizar(self.player, self.mapa)

            if self.billy_ativo:
                self.billy.atualizar(self.player, self.mapa)

    def desenhar(self):
        #mundo
        self.mundo.fill((0, 0, 0))
        self.mapa.desenhar(self.mundo)

        if not self.na_sala_secreta:
            for alcapao in self.alcapoes:
                alcapao.desenhar(self.mundo)

            for item in self.itens:
                item.desenhar(self.mundo)

            self.mesa_mistura.desenhar(self.mundo)
            self.bancada.desenhar(self.mundo)

            self.fendas_estranheza.desenhar(self.mundo)
            self.cogumelos.desenhar(self.mundo)

        personagens = [self.player]

        if self.superjojo is not None:
            personagens.append(self.superjojo)

        if self.na_sala_secreta:
            personagens.extend(self.sala_secreta.objetos_ordenaveis())
        elif not self.saulao_morto:
            personagens.append(self.saulao)

        if self.estranhesaulon_ativo and not self.na_sala_secreta:
            if self.gnomos_ativos:
                personagens.extend(self.gnomos)

            if self.zumbis_ativos:
                personagens.extend(self.zumbis)

            if self.fogueiras_ativas:
                personagens.extend(self.fogueiras)

            personagens.append(self.morcego)

            if self.billy_ativo:
                personagens.append(self.billy)

        personagens.sort(key=lambda personagem: personagem.rect.bottom)
        for personagem in personagens:
            personagem.desenhar(self.mundo)

        if self.saulao_congelado > 0 and not self.na_sala_secreta and not self.saulao_morto:
            self.mundo.blit(self.tinta_gelo, self.tinta_gelo.get_rect(midbottom=self.saulao.rect.midbottom))

        if self.superjojo is not None:
            self.superjojo.desenhar_efeitos(self.mundo)

        if self.estranhesaulon_ativo and not self.na_sala_secreta:
            self.morcego.ia.desenhar_laser(self.mundo)

            if self.billy_ativo:
                self.billy.ia.desenhar_fendas(self.mundo)

        #debug
        if self.DEBUG:
            self.mapa.desenhar_debug(self.mundo)
            pygame.draw.rect(self.mundo, (0, 255, 0), self.player.rect, 1)

        #câmera
        #atualiza a câmera, recorta a área capturada e amplia pra caber na viewport
        self.camera.atualizar(self.player.rect)

        #se o mapa é menor que a área da câmera (sala secreta), a parte de fora fica preta
        area = self.camera.area_visivel()
        self.recorte.fill((0, 0, 0))
        origem = area.clip(self.mundo.get_rect())
        self.recorte.blit(self.mundo, (origem.x - area.x, origem.y - area.y), origem)

        recorte_escalado = pygame.transform.scale(
            self.recorte, (LARGURA_VIEWPORT, ALTURA_VIEWPORT)
        )
        self.tela_base.blit(recorte_escalado, (0, 0))

        #HUD e ambientação
        # HUD e lanterna só aparecem durante o jogo normal
        if self.estado != Estado.VITORIA:
            self.hud.desenhar(self.tela_base, self.player, self.tempo_restante, self.diario_encontrado)
            self.desenhar_barra_saulao()

            px_tela, py_tela = self.camera.mundo_para_tela(
                self.player.rect.centerx, self.player.rect.centery
            )

            self.iluminacao.aplicar(self.tela_base, px_tela, py_tela)
            self.desenhar_dica_interacao()

        self.tela_estranha.desenhar(self.tela_base)
        self.dialogo.desenhar(self.tela_base)

        #tela fullscreen
        tela_escalada = pygame.transform.scale(self.tela_base, (self.largura_tela, self.altura_tela))
        self.tela.blit(tela_escalada, (0, 0))

        #interfaces sobre a tela
        if self.diario_aberto:
            fundo = self.tela.copy()
            self.diario.desenhar(self.tela, fundo)
        else:
            self.gerente_ui.draw_ui(self.tela)

        if self.cena is not None:
            self.cena.desenhar(self.tela)

        pygame.display.flip()

    def coletar_item(self):
        for item in self.itens:
            if item.coletado:
                continue

            if item.rect.colliderect(self.player.rect):
                if self.player.inventario.adicionar_item(item):
                    item.coletado = True
                else:
                    self.dialogo.iniciar(DIALOGO_INVENTARIO_CHEIO)
                return

    def dropar_item(self):
        if not self.player.inventario.itens:
            return

        item = self.player.inventario.itens[-1]
        self.player.inventario.remover_item(item)

        if not isinstance(item, Item):
            #item criado na mesa de mistura ainda não tem posição nem imagem no mapa
            item = Item(item.nome, *self.player.rect.center)
            self.itens.append(item)

        item.coletado = False
        item.rect.center = self.player.rect.center

    def iniciar_vitoria(self):
        self.estado = Estado.VITORIA
        self.rodando = False
        pygame.mixer.music.fadeout(1000)

    def iniciar_derrota(self):
        self.estado = Estado.DERROTA
        self.rodando = False
        pygame.mixer.music.fadeout(1000)

    def ativar_estranhesaulon(self):
        self.estranhesaulon_ativo = True
        self.saulao.estranhesaulon = True
        self.tela_estranha.ativar()

        self.tempo_fase_estranhesaulon = 0
        self.gnomos_ativos = True
        self.zumbis_ativos = False
        self.fogueiras_ativas = False
        self.billy_ativo = False

        if not self.primeiro_estranhesaulon_visto:
            self.primeiro_estranhesaulon_visto = True
            self.dialogo.iniciar(DIALOGO_PRIMEIRO_ESTRANHESAULON)

    def desativar_estranhesaulon(self):
        self.estranhesaulon_ativo = False
        self.saulao.estranhesaulon = False
        self.tempo_fase_estranhesaulon = 0
        self.gnomos_ativos = False
        self.zumbis_ativos = False
        self.fogueiras_ativas = False
        self.billy_ativo = False

        #remove a petrificacao quando termina o estranhesaulon
        self.player.petrificado = False
        self.player.tempo_petrificado = 0
        self.player.frame_pedra = 0
        self.player.tempo_frame_pedra = 0

    def atualizar_entrada_inimigos(self, dt):
        if not self.estranhesaulon_ativo:
            return

        self.tempo_fase_estranhesaulon += dt
        tempo = self.tempo_fase_estranhesaulon

        #cada grupo substitui o anterior
        self.gnomos_ativos = tempo < self.tempo_entrada_zumbis
        self.zumbis_ativos = (self.tempo_entrada_zumbis <= tempo < self.tempo_entrada_fogueiras)
        self.fogueiras_ativas = (self.tempo_entrada_fogueiras <= tempo < self.tempo_entrada_billy)
        self.billy_ativo = tempo >= self.tempo_entrada_billy

    def atualizar_ciclo_estranhesaulon(self, dt):
        self.tempo_ciclo_estranhesaulon += dt

        if not self.estranhesaulon_ativo:
            if self.tempo_ciclo_estranhesaulon >= self.duracao_normal:
                self.tempo_ciclo_estranhesaulon = 0
                self.ativar_estranhesaulon()

                #depois dos primeiros 2 minutos, as fases normais passam a durar 1 minuto e 30
                self.duracao_normal = 90

        else:
            if self.tempo_ciclo_estranhesaulon >= self.duracao_estranhesaulon:
                self.tempo_ciclo_estranhesaulon = 0
                self.desativar_estranhesaulon()

    def trocar_mapa(self, novo_mapa, zoom=2.6):
        #troca o mapa ativo e refaz tudo que depende do tamanho dele
        self.mapa = novo_mapa
        self.mundo = pygame.Surface((self.mapa.largura, self.mapa.altura))
        self.camera = Camera(LARGURA_VIEWPORT, ALTURA_VIEWPORT, self.mapa.largura, self.mapa.altura, zoom=zoom)
        self.recorte = pygame.Surface((self.camera.largura_captura, self.camera.altura_captura))

    def posicionar_jogador(self, x, y):
        #o Personagem move pelo pos_x/pos_y (float); mexer só no rect faz ele voltar pro lugar antigo
        self.player.pos_x = float(x)
        self.player.pos_y = float(y)
        self.player.atualizar_posicao_rect()

    def entrar_sala_secreta(self):
        if self.na_sala_secreta:
            return

        #guarda onde o benicio estava no laboratório
        self.posicao_laboratorio = (self.player.pos_x, self.player.pos_y)

        if self.sala_secreta is None:
            self.sala_secreta = SalaSecreta()

        self.trocar_mapa(self.sala_secreta, zoom=self.sala_secreta.zoom_para(LARGURA_VIEWPORT, ALTURA_VIEWPORT))
        self.na_sala_secreta = True
        self.player.definir_escala(self.sala_secreta.ESCALA_JOGADOR)
        self.posicionar_jogador(*self.sala_secreta.spawn)
        self.reposicionar_superjojo()

        if not self.sala_secreta.visitada:
            self.sala_secreta.visitada = True
            self.dialogo.iniciar(DIALOGO_SALA_SECRETA)

    def voltar_laboratorio(self):
        if not self.na_sala_secreta:
            return

        self.trocar_mapa(self.mapa_laboratorio)
        self.na_sala_secreta = False
        self.player.definir_escala(1.0)
        self.posicionar_jogador(*self.posicao_laboratorio)
        self.reposicionar_superjojo()

        #libera o alçapão pra poder entrar de novo depois
        for alcapao in self.alcapoes:
            alcapao.aberto = False

    def interagir_sala_secreta(self):
        if self.sala_secreta.jogador_na_saida(self.player):
            self.voltar_laboratorio()

        elif self.sala_secreta.jogador_no_terminal(self.player):
            self.terminal_lido = True
            self.dialogo.iniciar(DIALOGO_TERMINAL)

        elif self.sala_secreta.jogador_no_zodiaco(self.player):
            self.interagir_zodiaco()

    def interagir_zodiaco(self):
        ritual = self.sala_secreta.ritual

        if ritual.estado == Ritual.INVOCANDO:
            return

        if ritual.estado == Ritual.CONCLUIDO:
            self.dialogo.iniciar(DIALOGO_ZODIACO_APAGADO)
            return

        inventario = self.player.inventario
        faltando = [nome for nome in (NOME_ACIDO, NOME_ROMERITANA) if not inventario.tem_item(nome)]

        if faltando:
            self.dialogo.iniciar([("Benício", "O zodíaco pede uma oferenda... Falta: " + " e ".join(faltando) + ".")])
            return

        #as duas oferendas são consumidas
        for nome in (NOME_ACIDO, NOME_ROMERITANA):
            item = next(i for i in inventario.itens if i.nome == nome)
            inventario.remover_item(item)

        ritual.iniciar()
        self.dialogo.iniciar(DIALOGO_RITUAL_INICIO)

    def concluir_invocacao(self):
        #o Jojo sai da câmara, ainda fraco (sem a arma ele só segue o benicio)
        camara = self.sala_secreta.camara
        escala = self.player.escala_visual

        self.superjojo = SuperJojo(camara.rect.centerx, camara.rect.bottom + 35)
        self.superjojo.definir_escala(escala)
        self.superjojo.colocar_pe(camara.rect.centerx, camara.rect.bottom + 35)

        self.dialogo.iniciar(DIALOGO_JOJO_INVOCADO)

    def reposicionar_superjojo(self):
        #ao trocar de mapa o Jojo vai junto, com o mesmo tamanho do benicio
        if self.superjojo is None:
            return

        escala = self.player.escala_visual
        self.superjojo.definir_escala(escala)
        self.superjojo.colocar_pe(self.player.rect.centerx - 26 * escala, self.player.rect.bottom)

    def tentar_armar_superjojo(self):
        jojo = self.superjojo

        if jojo is None or jojo.armado:
            return False

        inventario = self.player.inventario

        if not inventario.tem_item(NOME_ARMA) or not jojo.perto_de(self.player.rect):
            return False

        arma = next(i for i in inventario.itens if i.nome == NOME_ARMA)
        inventario.remover_item(arma)
        jojo.armar()

        #cena "SUPER JOJO" e, quando acabar, a fala dele
        caminho = os.path.join(BASE_DIR, "assets", "telas", "tela_superjojo.jpeg")
        self.cena = CenaImagem(caminho, 3.0, depois=lambda: self.dialogo.iniciar(DIALOGO_JOJO_ARMADO))
        return True

    def saulao_hitbox(self):
        #área do corpo do Saulão (o rect dele é só o pé)
        caixa = pygame.Rect(0, 0, 24, 46)
        caixa.midbottom = self.saulao.rect.midbottom
        return caixa

    def atualizar_superjojo(self, dt):
        if self.superjojo is None:
            return

        alvo = None

        if not self.na_sala_secreta and not self.saulao_morto:
            alvo = self.saulao_hitbox()

        acertos = self.superjojo.atualizar(
            self.player, self.mapa.obstaculos, self.mapa.largura, self.mapa.altura, alvo, dt
        )

        if acertos:
            self.machucar_saulao(acertos)

    def machucar_saulao(self, acertos):
        self.saulao_vida -= acertos * DANO_PROJETIL
        self.saulao_congelado = 45

        if self.saulao_vida <= 0 and not self.saulao_morto:
            self.matar_saulao()

    def matar_saulao(self):
        self.saulao_morto = True

        #o Saulão deixa cair o ácido que abre a porta
        x, y = self.saulao.rect.center
        self.itens.append(Item(NOME_ACIDO_ESTRANHEZA, x, y))
        self.dialogo.iniciar(DIALOGO_SAULAO_MORTE)

    def desenhar_barra_saulao(self):
        #barra de vida aparece quando o Jojo está armado e o Saulão ainda está vivo
        if self.superjojo is None or not self.superjojo.armado:
            return

        if self.saulao_morto or self.na_sala_secreta:
            return

        largura = 260
        x = (LARGURA_VIEWPORT - largura) // 2
        y = 30
        fundo = pygame.Rect(x, y, largura, 10)
        cheio = int(largura * max(0, self.saulao_vida) / SAULAO_VIDA)

        pygame.draw.rect(self.tela_base, (30, 10, 30), fundo, border_radius=4)
        pygame.draw.rect(self.tela_base, (200, 60, 90), (x, y, cheio, 10), border_radius=4)
        pygame.draw.rect(self.tela_base, (230, 230, 240), fundo, 1, border_radius=4)

        nome = self.fonte_barra.render("Saulão", True, (255, 255, 255))
        self.tela_base.blit(nome, nome.get_rect(midbottom=(LARGURA_VIEWPORT // 2, y - 2)))

    def ao_craftar(self, nome):
        #chamado pela mesa/bancada quando um item é criado: guarda a dica do próximo passo
        if nome == NOME_ARMA and self.superjojo is not None:
            chave = "Arma do SuperJojo (Jojo acordado)"
        else:
            chave = nome

        falas = FALAS_CRAFT.get(chave)

        if falas:
            self.falas_pendentes.append(falas)

    def dica_interacao_atual(self):
        #devolve (retângulo, texto) do que o jogador pode usar agora com a tecla E, ou None.
        #a ordem é a mesma da tecla E em tratar_eventos, então a dica sempre mostra o que vai acontecer
        if self.estado != Estado.JOGANDO or self.dialogo.ativo or self.cena is not None:
            return None

        if self.mesa_mistura.aberta or self.bancada.aberta:
            return None

        if self.sala_secreta is not None and self.sala_secreta.ritual.invocando:
            return None

        jojo = self.superjojo

        if jojo is not None and not jojo.armado and self.player.inventario.tem_item(NOME_ARMA) and jojo.perto_de(self.player.rect):
            return jojo.rect_visual(), "[E] Dar a arma ao Jojo"

        if self.na_sala_secreta:
            return self.sala_secreta.dica_atual(self.player)

        if self.mesa_mistura.jogador_proximo(self.player):
            return self.mesa_mistura.imagem_rect, "[E] Mesa de mistura"

        if self.bancada.jogador_proximo(self.player):
            return self.bancada.imagem_rect, "[E] Bancada de trabalho"

        if self.porta.jogador_proximo(self.player):
            return self.porta.rect, "[E] Abrir a porta"

        for alcapao in self.alcapoes:
            if alcapao.jogador_proximo(self.player):
                return alcapao.rect, "[E] Descer pelo alçapão"

        for item in self.itens:
            if not item.coletado and item.rect.colliderect(self.player.rect):
                nome = "diário" if str(item.nome).lower() in ("diario", "diário") else item.nome
                return item.rect, "[E] Pegar " + nome

        return None

    def desenhar_dica_interacao(self):
        dica = self.dica_interacao_atual()

        if dica is None:
            return

        rect, texto = dica
        x, y = self.camera.mundo_para_tela(rect.centerx, rect.top)

        imagem = self.fonte_dica.render(texto, True, (255, 255, 255))
        caixa = imagem.get_rect(midbottom=(x, y - 6)).inflate(14, 8)
        caixa.clamp_ip(self.tela_base.get_rect().inflate(-8, -8))

        pygame.draw.rect(self.tela_base, (15, 12, 28), caixa, border_radius=6)
        pygame.draw.rect(self.tela_base, (130, 100, 180), caixa, 1, border_radius=6)
        self.tela_base.blit(imagem, imagem.get_rect(center=caixa.center))

    def interagir_diario(self):
        for item in self.itens:
            if item.coletado:
                continue

            if str(item.nome).lower() not in ("diario", "diário"):
                continue

            if item.rect.colliderect(self.player.rect):
                item.coletado = True
                self.diario_encontrado = True

                self.dialogo.iniciar(DIALOGO_DESCOBERTA)

                return True

        return False

    def rodar(self):
        tela_inicial = TelaInicial(
            self.tela,
            self.clock,
            self.largura_tela,
            self.altura_tela
        )

        resultado = tela_inicial.executar()

        if resultado != "jogar":
            return

        #mostra a história ao apertar Jogar (a não ser que já tenha visto pela opção do menu)
        if not tela_inicial.historia_vista:
            TelaHistoria(self.tela, self.clock, self.largura_tela, self.altura_tela).executar()

        self.dialogo.iniciar(DIALOGO_INICIO)

        pygame.mixer.music.stop()
        pygame.mixer.music.load(self.som_gameplay)
        pygame.mixer.music.play(loops=-1)#-1 = repete pra sempre

        while self.rodando:
            dt = self.clock.tick(self.FPS) / 1000.0
            self.tratar_eventos()
            self.atualizar(dt)
            self.desenhar()

        if self.estado == Estado.VITORIA:
            self.tela_vitoria.executar()

        if self.estado == Estado.DERROTA:
            self.tela_derrota.executar(self.tela.copy())