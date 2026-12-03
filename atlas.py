
import speech_recognition as sr
import sounddevice as sd
import soundfile as sf
import threading
import tempfile
import sys
import time
import re
import subprocess
import webbrowser
import json
import os
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import unicodedata
from ia_atlas import perguntar_ia
from interface import InterfaceAtlas
from comandos import executar_comando
from memoria import (
    lembrar,
    consultar_memoria,
    consultar_nome,
    esquecer_memoria,
    esquecer_informacao
)

interface = InterfaceAtlas()


def falar(texto):
    interface.mostrar_resposta(texto)
    interface.mudar_estado("FALANDO")

    modelo = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "modelos",
        "pt_BR-faber-medium.onnx"
    )

    arquivo_audio = None
    monitor_thread = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav", delete=False
        ) as arquivo:
            arquivo_audio = arquivo.name

        subprocess.run(
            [
                sys.executable,
                "-m",
                "piper",
                "-m",
                modelo,
                "-f",
                arquivo_audio
            ],
            input=texto + "\n",
            text=True,
            capture_output=True,
            check=True
        )

        audio, frequencia = sf.read(
            arquivo_audio,
            dtype="float32"
        )

        palavras = texto.split()
        duracao = len(audio) / frequencia

        grupos = []
        grupo_atual = []

        for palavra in palavras:
            grupo_atual.append(palavra)

            if (
                len(grupo_atual) >= 4
                or palavra.endswith((".", "!", "?", ",", ";", ":"))
            ):
                grupos.append(" ".join(grupo_atual))
                grupo_atual = []

        if grupo_atual:
            grupos.append(" ".join(grupo_atual))

        pesos = [len(grupo) for grupo in grupos]
        peso_total = sum(pesos)

        # Monitoramento da intensidade real da voz
        def acompanhar_audio():
            tamanho_bloco = max(1, int(frequencia * 0.04))
            inicio_audio = time.perf_counter()

            for inicio in range(0, len(audio), tamanho_bloco):
                trecho = audio[inicio:inicio + tamanho_bloco]

                if len(trecho) == 0:
                    continue

                rms = float((trecho ** 2).mean()) ** 0.5
                nivel = min(1.0, rms * 5)

                interface.atualizar_audio(nivel)

                tempo_alvo = inicio / frequencia
                tempo_atual = time.perf_counter() - inicio_audio
                espera = tempo_alvo - tempo_atual

                if espera > 0:
                    time.sleep(espera)

            interface.atualizar_audio(0)

        print("🐺 Atlas: ", end="", flush=True)

        sd.play(audio, frequencia)

        monitor_thread = threading.Thread(
            target=acompanhar_audio,
            daemon=True
        )
        monitor_thread.start()

        for i, grupo in enumerate(grupos):
            print(grupo, end=" ", flush=True)

            tempo_grupo = duracao * pesos[i] / peso_total
            time.sleep(tempo_grupo)

        sd.wait()

        if monitor_thread:
            monitor_thread.join(timeout=1)

        print("\n🔊 Fala concluída!")

    except Exception as erro:
        print("\nErro na reprodução da voz:", erro)

        if isinstance(erro, subprocess.CalledProcessError):
            print(erro.stderr)

    finally:
        interface.atualizar_audio(0)

        if arquivo_audio and os.path.exists(arquivo_audio):
            os.remove(arquivo_audio)

        interface.mudar_estado("PRONTO")


def ouvir():
    reconhecedor = sr.Recognizer()

    try:
        with sr.Microphone(device_index=1) as microfone:
            print("\n🎤 Atlas está ouvindo...")
            reconhecedor.adjust_for_ambient_noise(
                microfone, duration=0.5
            )
            audio = reconhecedor.listen(
                microfone, timeout=8, phrase_time_limit=8
            )

        texto = reconhecedor.recognize_google(
            audio, language="pt-BR"
        )
        print(f"Você: {texto}")
        return texto.lower()

    except sr.WaitTimeoutError:
        return ""

    except sr.UnknownValueError:
        falar("Não consegui entender. Pode repetir?")
        return ""

    except sr.RequestError:
        falar("Estou com problemas de conexão com a internet.")
        return ""

    except Exception as erro:
        print("Erro:", erro)
        falar("Ocorreu um problema ao usar o microfone.")
        return ""


def abrir_programa(comando):
    if "calculadora" in comando:
        subprocess.Popen(["calc.exe"])
        return "Abrindo a calculadora."

    elif "bloco de notas" in comando or "bloco notas" in comando:
        subprocess.Popen(["notepad.exe"])
        return "Abrindo o Bloco de Notas."

    elif "paint" in comando:
        subprocess.Popen(["mspaint.exe"])
        return "Abrindo o Paint."

    elif "navegador" in comando or "internet" in comando:
        webbrowser.open("https://www.google.com")
        return "Abrindo o navegador."

    return None


def pesquisar_internet(comando):
    prefixos = [
        "pesquise na internet",
        "pesquise na web",
        "pesquisar na internet",
        "pesquisar na web",
        "procure na internet",
        "procure na web",
        "pesquise",
        "pesquisar",
        "pesquisa",
        "procure"
    ]

    for prefixo in prefixos:
        if comando.startswith(prefixo) and (
            len(comando) == len(prefixo)
            or comando[len(prefixo)].isspace()
        ):
            pesquisa = comando[len(prefixo):].strip()

            if not pesquisa:
                return "Diga o que você quer pesquisar."

            from urllib.parse import quote_plus

            url = "https://www.google.com/search?q=" + quote_plus(pesquisa)
            webbrowser.open(url)
            return f"Pesquisando na internet por {pesquisa}."

    return None


historico_conversa = []


def conversar_com_openai(comando):
    resposta = perguntar_ia(
        comando,
        historico=historico_conversa
    )
    if resposta and not resposta.startswith("Não consegui"):
        historico_conversa.extend([
            ("user", comando),
            ("assistant", resposta)
        ])
        del historico_conversa[:-20]
    return resposta


def responder(comando):
    if not comando:
        return True

    comando = comando.strip().lower()
    if comando.startswith("atlas"):
        restante = comando[5:]
        if not restante or restante[0].isspace() or restante[0] in ",:;.!?-":
            comando = restante.lstrip(" ,:;.!?-")
    if not comando:
        return True

    comando_normalizado = "".join(
        caractere
        for caractere in unicodedata.normalize("NFD", comando)
        if unicodedata.category(caractere) != "Mn"
    )

    if ("esqueca tudo que voce lembra" in comando_normalizado
            or "apague toda a memoria" in comando_normalizado):
        resposta = esquecer_memoria()

    elif (comando_normalizado.startswith("esqueca ")
          or comando_normalizado.startswith("apague ")):
        termo = comando.split(" ", 1)[1]
        if termo.startswith("de "):
            termo = termo[3:]
        elif termo.startswith("que "):
            termo = termo[4:]
        resposta = esquecer_informacao(termo)

    elif ("o que voce lembra" in comando_normalizado
          or "o que voce recorda" in comando_normalizado):
        resposta = consultar_memoria()

    elif any(
        frase in comando_normalizado
        for frase in ("lembre que ", "lembre de que ", "lembra que ",
                      "guarde que ", "anote que ")
    ):
        frase_normalizada = next(
            frase
            for frase in ("lembre de que ", "lembre que ", "lembra que ",
                          "guarde que ", "anote que ")
            if frase in comando_normalizado
        )
        posicao = comando_normalizado.index(frase_normalizada)
        informacao = comando[posicao + len(frase_normalizada):].strip()
        resposta = lembrar(informacao)

    elif (comando_normalizado.startswith("meu nome e ")
          or comando_normalizado.startswith("me chamo ")):
        resposta = lembrar(comando)

    elif ("ola" in comando_normalizado
          or comando == "oi" or comando.startswith("oi ")):
        resposta = "Olá! Estou aqui. Como posso ajudar?"

    elif "seu nome" in comando_normalizado:
        resposta = "Meu nome é Atlas, seu assistente pessoal."

    elif any(frase in comando_normalizado for frase in (
        "qual e meu nome",
        "qual meu nome",
        "voce sabe meu nome",
        "como eu me chamo"
    )):
        resposta = consultar_nome()

    elif "horas" in comando_normalizado:
        hora = datetime.now().strftime("%H:%M")
        resposta = f"Agora são {hora}."

    elif "sair" in comando_normalizado or "desligar" in comando_normalizado:
        falar("Até mais! Encerrando o Atlas.")
        return False

    # Pesquisas no Google e YouTube
    elif comando_normalizado.startswith((
        "pesquise ", "pesquisar ", "pesquisa ",
        "procure ", "procura ", "busque "
    )):
        resposta = executar_comando(comando)

        if resposta is None:
            resposta = pesquisar_internet(comando)

        if resposta is None:
            resposta = "Diga o que você quer pesquisar."

    # Abrir sites e programas
    elif comando_normalizado.startswith(("abra ", "abrir ", "abre ")):
        resposta = executar_comando(comando)

        if resposta is None:
            resposta = abrir_programa(comando)

        if resposta is None:
            resposta = (
                "Ainda não conheço esse programa. "
                "Posso abrir a calculadora, o Bloco de Notas, "
                "o Paint ou o navegador."
            )

    else:
        resposta = conversar_com_openai(comando)

    falar(resposta)
    return True

def executar_atlas():
    falar("Olá! Atlas iniciado. Como posso ajudar?")
    while True:
        interface.mudar_estado("OUVINDO")
        comando = ouvir()
        if not comando:
            continue
        interface.mudar_estado("PROCESSANDO")
        if not responder(comando):
            break


threading.Thread(
    target=executar_atlas,
    daemon=True
).start()
interface.iniciar()
