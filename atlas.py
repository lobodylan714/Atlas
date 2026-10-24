
import speech_recognition as sr
import pyttsx3
import subprocess
import webbrowser
from datetime import datetime
import unicodedata
from memoria import (
    lembrar,
    consultar_memoria,
    esquecer_memoria,
    esquecer_informacao
)

def falar(texto):
    print(f"🐺 Atlas: {texto}")
    voz = pyttsx3.init("sapi5")
    voz.setProperty(
        "voice",
        r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_PT-BR_MARIA_11.0",
    )
    voz.setProperty("rate", 160)
    voz.setProperty("volume", 1.0)
    voz.say(texto)
    voz.runAndWait()
    voz.stop()
    print("🔊 Fala concluída!")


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


def responder(comando):
    if not comando:
        return True

    comando = comando.strip().lower()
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

    elif "horas" in comando_normalizado:
        hora = datetime.now().strftime("%H:%M")
        resposta = f"Agora são {hora}."

    elif "sair" in comando_normalizado or "desligar" in comando_normalizado:
        falar("Até mais! Encerrando o Atlas.")
        return False

    elif (
        comando_normalizado in ("pesquise", "pesquisar", "pesquisa", "procure")
        or comando_normalizado.startswith(
            ("pesquise ", "pesquisar ", "pesquisa ", "procure ")
        )
    ):
        resposta = pesquisar_internet(comando)
        if resposta is None:
            resposta = "Diga o que você quer pesquisar."

    elif ("abra" in comando_normalizado or "abrir" in comando_normalizado
          or "abre" in comando_normalizado):
        resposta = abrir_programa(comando)

        if resposta is None:
            resposta = (
                "Ainda não conheço esse programa. "
                "Posso abrir a calculadora, o Bloco de Notas, "
                "o Paint ou o navegador."
            )

    else:
        resposta = "Ainda não sei responder isso. Vamos me ensinar!"

    falar(resposta)
    return True

falar("Olá! Eu sou o Atlas e estou falando com você.")

while True:
    comando = ouvir()
    if not responder(comando):
        break
