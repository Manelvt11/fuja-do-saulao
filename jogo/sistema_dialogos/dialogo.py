import pygame

#cores do nome de cada personagem na caixa de fala
CORES_NOME = {
    "Benício": (120, 200, 255),
    "Saulão": (255, 110, 110),
    "Terminal": (150, 255, 170),
    "SuperJojo": (110, 220, 255),
    "???": (200, 160, 255),
}


class Dialogo:
    #cada fala pode ser só um texto ("Olá") ou uma dupla ("Benício", "Olá").
    #o texto aparece letra por letra; apertar E completa a fala, apertar E de novo passa pra próxima.
    LETRAS_POR_SEGUNDO = 45

    def __init__(self):
        self.ativo = False
        self.falas = []
        self.indice_atual = 0
        self.inicio_fala = 0

        self.fonte = pygame.font.SysFont("arial", 20)
        self.fonte_nome = pygame.font.SysFont("arial", 16, bold=True)
        self.fonte_instrucao = pygame.font.SysFont("arial", 14)

    def iniciar(self, falas):
        self.falas = falas
        self.indice_atual = 0
        self.inicio_fala = pygame.time.get_ticks()
        self.ativo = True

    def separar_fala(self, fala):
        if isinstance(fala, (tuple, list)):
            return fala[0], fala[1]
        return None, fala

    def letras_visiveis(self, texto):
        decorrido = (pygame.time.get_ticks() - self.inicio_fala) / 1000.0
        return int(decorrido * self.LETRAS_POR_SEGUNDO)

    def avancar(self):
        _, texto = self.separar_fala(self.falas[self.indice_atual])

        #primeiro E: mostra a fala inteira de uma vez
        if self.letras_visiveis(texto) < len(texto):
            self.inicio_fala = pygame.time.get_ticks() - int(len(texto) / self.LETRAS_POR_SEGUNDO * 1000) - 1
            return

        self.indice_atual += 1
        self.inicio_fala = pygame.time.get_ticks()

        if self.indice_atual >= len(self.falas):
            self.ativo = False

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_e:
                self.avancar()

    def quebrar_linhas(self, texto, largura_max):
        linhas = []
        linha_atual = ""

        for palavra in texto.split():
            teste = linha_atual + palavra + " "

            if self.fonte.size(teste)[0] > largura_max:
                linhas.append(linha_atual)
                linha_atual = palavra + " "
            else:
                linha_atual = teste

        if linha_atual:
            linhas.append(linha_atual)

        return linhas

    def desenhar(self, tela):
        if not self.ativo:
            return

        largura, altura = tela.get_size()
        caixa = pygame.Rect(40, altura - 145, largura - 80, 115)

        nome, texto = self.separar_fala(self.falas[self.indice_atual])

        #etiqueta com o nome de quem fala
        if nome:
            cor = CORES_NOME.get(nome, (255, 255, 255))
            img_nome = self.fonte_nome.render(nome, True, cor)
            etiqueta = pygame.Rect(caixa.x + 16, caixa.y - 14, img_nome.get_width() + 24, 28)
            pygame.draw.rect(tela, (15, 12, 28), etiqueta, border_radius=8)
            pygame.draw.rect(tela, cor, etiqueta, 2, border_radius=8)
            tela.blit(img_nome, img_nome.get_rect(center=etiqueta.center))

        pygame.draw.rect(tela, (15, 12, 28), caixa, border_radius=10)
        pygame.draw.rect(tela, (130, 100, 180), caixa, 2, border_radius=10)

        #o layout usa a fala inteira (as linhas não "pulam" enquanto digita)
        linhas = self.quebrar_linhas(texto, caixa.width - 40)
        restante = self.letras_visiveis(texto)

        for i, linha in enumerate(linhas):
            parte = linha[:max(0, restante)]
            restante -= len(linha)

            if parte:
                img = self.fonte.render(parte, True, (255, 255, 255))
                tela.blit(img, (caixa.x + 20, caixa.y + 22 + i * 25))

        instrucao = self.fonte_instrucao.render("Pressione E para continuar", True, (180, 180, 190))
        tela.blit(instrucao, (caixa.right - instrucao.get_width() - 20, caixa.bottom - 25))