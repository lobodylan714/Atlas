import queue
import tkinter as tk
import math
import time
import datetime
import platform
import random


class InterfaceAtlas:

    def __init__(self):
        self.root = tk.Tk()

        self.root.title("ATLAS")
        self.root.geometry("1200x750")
        self.root.minsize(950, 650)

        self.root.configure(bg="#030303")

        self.canvas = tk.Canvas(
            self.root,
            bg="#030303",
            highlightthickness=0
        )

        self.canvas.pack(fill="both", expand=True)

        self.angulo = 0
        self.pulso = 0

        self.estado = "PRONTO"
        self.fila = queue.Queue()
        self.resposta_atual = "Olá. Estou pronto para ajudar."
        self.nivel_audio = 0.0

        self.iniciar_interface()

        self.animar()
        self.processar_fila()

    # =====================================================
    # INTERFACE PRINCIPAL
    # =====================================================

    def iniciar_interface(self):

        self.canvas.bind(
            "<Configure>",
            lambda event: self.desenhar()
        )

    # =====================================================
    # DESENHO
    # =====================================================

    def desenhar(self):

        self.canvas.delete("all")

        largura = self.root.winfo_width()
        altura = self.root.winfo_height()

        cx = largura / 2
        cy = altura / 2 + 15

        # -----------------------------------------------
        # DATA E HORA
        # -----------------------------------------------

        agora = datetime.datetime.now()

        hora = agora.strftime("%H:%M:%S")

        data = agora.strftime("%d/%m/%Y")

        dias = [
            "SEGUNDA-FEIRA",
            "TERÇA-FEIRA",
            "QUARTA-FEIRA",
            "QUINTA-FEIRA",
            "SEXTA-FEIRA",
            "SÁBADO",
            "DOMINGO"
        ]

        dia = dias[agora.weekday()]

        # -----------------------------------------------
        # CABEÇALHO
        # -----------------------------------------------

        self.texto(
            largura / 2,
            30,
            "ATLAS",
            24,
            "white",
            bold=True
        )

        self.texto(
            largura / 2,
            58,
            "PERSONAL AI ASSISTANT",
            9,
            "#777777"
        )

        self.texto(
            largura - 80,
            30,
            hora,
            15,
            "white",
            bold=True
        )

        self.texto(
            largura - 80,
            55,
            dia,
            8,
            "#777777"
        )

        # -----------------------------------------------
        # LINHA SUPERIOR
        # -----------------------------------------------

        self.canvas.create_line(
            30,
            85,
            largura - 30,
            85,
            fill="#222222",
            width=1
        )

        # -----------------------------------------------
        # PAINEL ESQUERDO
        # -----------------------------------------------

        self.painel(
            35,
            125,
            245,
            330
        )

        self.texto(
            55,
            150,
            "SYSTEM STATUS",
            10,
            "white",
            anchor="w",
            bold=True
        )

        self.texto(
            55,
            180,
            "PROCESSOR",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            220,
            180,
            "ONLINE",
            9,
            "white",
            anchor="e"
        )

        self.texto(
            55,
            215,
            "MEMORY",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            220,
            215,
            "ACTIVE",
            9,
            "white",
            anchor="e"
        )

        self.texto(
            55,
            250,
            "VOICE ENGINE",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            220,
            250,
            "PIPER",
            9,
            "white",
            anchor="e"
        )

        self.texto(
            55,
            285,
            "MEMORY",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            220,
            285,
            "ONLINE",
            9,
            "white",
            anchor="e"
        )

        # Barras
        self.barra(55, 315, 220, 0.42)
        self.barra(55, 350, 220, 0.67)
        self.barra(55, 385, 220, 0.28)

        self.texto(
            55,
            425,
            "ATLAS CORE",
            8,
            "#555555",
            anchor="w"
        )

        self.texto(
            220,
            425,
            "STABLE",
            8,
            "white",
            anchor="e"
        )

        # -----------------------------------------------
        # PAINEL DIREITO
        # -----------------------------------------------

        self.painel(
            largura - 280,
            125,
            245,
            330
        )

        rx = largura - 260

        self.texto(
            rx,
            150,
            "ENVIRONMENT",
            10,
            "white",
            anchor="w",
            bold=True
        )

        self.texto(
            rx,
            190,
            "TEMPERATURE",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            largura - 55,
            215,
            "-- °C",
            27,
            "white",
            anchor="e",
            bold=True
        )

        self.texto(
            rx,
            250,
            "CONDITION",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            largura - 55,
            275,
            "CARREGANDO",
            10,
            "white",
            anchor="e"
        )

        self.texto(
            rx,
            315,
            "DATE",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            largura - 55,
            335,
            data,
            10,
            "white",
            anchor="e"
        )

        self.texto(
            rx,
            370,
            "LOCATION",
            8,
            "#777777",
            anchor="w"
        )

        self.texto(
            largura - 55,
            390,
            "ONLINE",
            9,
            "white",
            anchor="e"
        )

        # -----------------------------------------------
        # NÚCLEO CENTRAL
        # -----------------------------------------------

        self.desenhar_nucleo(cx, cy)

        # -----------------------------------------------
        # STATUS
        # -----------------------------------------------

        self.texto(
            cx,
            altura - 95,
            f"●  {self.estado}",
            10,
            "white"
        )

        # -----------------------------------------------
        # RESPOSTA
        # -----------------------------------------------

        self.texto(
            cx,
            altura - 55,
            self.resposta_atual,
            15,
            "white"
        )

        # -----------------------------------------------
        # RODAPÉ
        # -----------------------------------------------

        self.texto(
            cx,
            altura - 20,
            "ATLAS • VOICE ASSISTANT • SYSTEM ONLINE",
            7,
            "#444444"
        )

    # =====================================================
    # NÚCLEO
    # =====================================================

    def desenhar_nucleo(self, cx, cy):

        pulso = math.sin(self.pulso) * 5

        # Anéis externos

        for i in range(5):

            raio = 145 + (i * 25) + pulso

            self.canvas.create_oval(
                cx - raio,
                cy - raio,
                cx + raio,
                cy + raio,
                outline="#181818",
                width=1
            )

        # Anéis principais

        raio = 135 + pulso

        self.canvas.create_oval(
            cx - raio,
            cy - raio,
            cx + raio,
            cy + raio,
            outline="#777777",
            width=1
        )

        raio2 = 118 + pulso

        self.canvas.create_oval(
            cx - raio2,
            cy - raio2,
            cx + raio2,
            cy + raio2,
            outline="white",
            width=2
        )

        # ---------------------------------------------
        # ONDAS CIRCULARES
        # ---------------------------------------------

        quantidade = 48

        for i in range(quantidade):

            angulo = (
                2 * math.pi / quantidade
            ) * i

            movimento = math.sin(
                self.angulo * 0.08 + i * 0.7
            )

            if self.estado == "FALANDO":
                tamanho = (
                    5
                    + self.nivel_audio * 48
                    + movimento * (2 + self.nivel_audio * 10)
                )

            elif self.estado == "OUVINDO":
                tamanho = 10 + movimento * 8

            elif self.estado == "PROCESSANDO":
                tamanho = 12 + movimento * 5

            else:
                tamanho = 7 + movimento * 3

            r1 = 142

            r2 = r1 + tamanho

            x1 = cx + math.cos(angulo) * r1
            y1 = cy + math.sin(angulo) * r1

            x2 = cx + math.cos(angulo) * r2
            y2 = cy + math.sin(angulo) * r2

            self.canvas.create_line(
                x1,
                y1,
                x2,
                y2,
                fill="white",
                width=2
            )

        # ---------------------------------------------
        # CÍRCULO INTERNO
        # ---------------------------------------------

        raio3 = 78 + pulso / 2

        self.canvas.create_oval(
            cx - raio3,
            cy - raio3,
            cx + raio3,
            cy + raio3,
            outline="#333333",
            width=2
        )

        self.canvas.create_oval(
            cx - 4,
            cy - 4,
            cx + 4,
            cy + 4,
            fill="white",
            outline=""
        )

        # ---------------------------------------------
        # TEXTO
        # ---------------------------------------------

        self.texto(
            cx,
            cy - 25,
            "ATLAS",
            21,
            "white",
            bold=True
        )

        self.texto(
            cx,
            cy + 8,
            self.estado,
            8,
            "#888888"
        )

        # ---------------------------------------------
        # PEQUENOS PONTOS
        # ---------------------------------------------

        for i in range(8):

            angulo = (
                2 * math.pi / 8
            ) * i + self.angulo * 0.002

            raio = 175

            x = cx + math.cos(angulo) * raio
            y = cy + math.sin(angulo) * raio

            self.canvas.create_oval(
                x - 3,
                y - 3,
                x + 3,
                y + 3,
                fill="white",
                outline=""
            )

    # =====================================================
    # PAINEL
    # =====================================================

    def painel(self, x, y, largura, altura):

        self.canvas.create_rectangle(
            x,
            y,
            x + largura,
            y + altura,
            outline="#222222",
            width=1
        )

        # detalhes nos cantos

        tamanho = 12

        self.canvas.create_line(
            x,
            y,
            x + tamanho,
            y,
            fill="white"
        )

        self.canvas.create_line(
            x,
            y,
            x,
            y + tamanho,
            fill="white"
        )

        self.canvas.create_line(
            x + largura,
            y + altura,
            x + largura - tamanho,
            y + altura,
            fill="white"
        )

        self.canvas.create_line(
            x + largura,
            y + altura,
            x + largura,
            y + altura - tamanho,
            fill="white"
        )

    # =====================================================
    # BARRAS
    # =====================================================

    def barra(self, x, y, largura, valor):

        self.canvas.create_rectangle(
            x,
            y,
            x + largura,
            y + 2,
            fill="#222222",
            outline=""
        )

        self.canvas.create_rectangle(
            x,
            y,
            x + largura * valor,
            y + 2,
            fill="white",
            outline=""
        )

    # =====================================================
    # TEXTO
    # =====================================================

    def texto(
        self,
        x,
        y,
        texto,
        tamanho,
        cor,
        anchor="center",
        bold=False
    ):

        fonte = "Segoe UI"

        if bold:
            fonte += " Bold"

        self.canvas.create_text(
            x,
            y,
            text=texto,
            fill=cor,
            font=(fonte, tamanho),
            anchor=anchor
        )

    # =====================================================
    # ANIMAÇÃO
    # =====================================================

    def animar(self):

        self.angulo += 1
        self.pulso += 0.05

        self.desenhar()

        self.root.after(
            40,
            self.animar
        )

    # =====================================================
    # CONTROLE DO ATLAS
    # =====================================================

    def mudar_estado(self, estado):
        estados = [
            "PRONTO",
            "OUVINDO",
            "PROCESSANDO",
            "FALANDO"
        ]
        if estado in estados:
            self.fila.put(("estado", estado))

    def mostrar_resposta(self, texto):
        self.fila.put(("resposta", texto))

    def atualizar_audio(self, nivel):
        self.nivel_audio = max(0.0, min(1.0, nivel))

    def processar_fila(self):
        while not self.fila.empty():
            tipo, valor = self.fila.get()
            if tipo == "estado":
                self.estado = valor
            elif tipo == "resposta":
                self.resposta_atual = valor
        self.root.after(50, self.processar_fila)

    def iniciar(self):
        self.root.mainloop()


# =========================================================
# TESTE
# =========================================================

if __name__ == "__main__":

    app = InterfaceAtlas()

    app.iniciar()