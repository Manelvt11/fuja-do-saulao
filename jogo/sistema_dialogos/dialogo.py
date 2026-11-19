import pygame

class Dialogo:
    def __init__(self):
        self.ativo = False
        self.falas = []
        self.indice_atual = 0

        self.fonte = pygame.font.SysFont("arial", 20)
        self.fonte_instrucao = pygame.font.SysFont("arial", 14)

    def iniciar(self, falas):
        self.falas = falas
        self.indice_atual = 0
        self.ativo = True

    def avancar(self):
        self.indice_atual += 1

        if self.indice_atual >= len(self.falas):
            self.ativo = False

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_e:
                self.avancar()

    def desenhar(self, tela):
        if not self.ativo:
            return

        largura, altura = tela.get_size()

        caixa = pygame.Rect(40, altura - 145, largura - 80, 115)

        pygame.draw.rect(tela, (15, 12, 28), caixa, border_radius=10)
        pygame.draw.rect(tela, (130, 100, 180), caixa, 2, border_radius=10)

        fala = self.falas[self.indice_atual]

        palavras = fala.split()
        linhas = []
        linha_atual = ""

        for palavra in palavras:
            teste = linha_atual + palavra + " "

            if self.fonte.size(teste)[0] > caixa.width - 40:
                linhas.append(linha_atual)
                linha_atual = palavra + " "
            else:
                linha_atual = teste

        if linha_atual:
            linhas.append(linha_atual)

        for i, linha in enumerate(linhas):
            texto = self.fonte.render(linha, True, (255, 255, 255))
            tela.blit(texto, (caixa.x + 20, caixa.y + 20 + i * 25))

        instrucao = self.fonte_instrucao.render(
            "Pressione E para continuar",
            True,
            (180, 180, 190)
        )

        tela.blit(
            instrucao,
            (caixa.right - instrucao.get_width() - 20, caixa.bottom - 25)
        )
