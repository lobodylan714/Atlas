
import os
import subprocess
import webbrowser
import urllib.parse
import shutil
import unicodedata


SITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "you tube": "https://www.youtube.com",
    "yt": "https://www.youtube.com",
    "whatsapp": "https://web.whatsapp.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
}

PROGRAMAS = {
    "calculadora": ["calc.exe"],
    "bloco de notas": ["notepad.exe"],
    "bloco notas": ["notepad.exe"],
    "notepad": ["notepad.exe"],
    "explorador": ["explorer.exe"],
    "explorador de arquivos": ["explorer.exe"],
    "paint": ["mspaint.exe"],
    "chrome": ["cmd", "/c", "start", "", "chrome"],
    "edge": ["cmd", "/c", "start", "", "msedge"],
}

NOMES_VS_CODE = {
    "code",
    "vs code",
    "vscode",
    "visual studio code",
}


def _normalizar(texto):
    texto = texto.lower().strip()
    return "".join(
        caractere
        for caractere in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caractere) != "Mn"
    )


def _localizar_vs_code():
    for nome in ("code", "code.cmd"):
        caminho = shutil.which(nome)
        if caminho:
            return caminho

    for variavel in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
        pasta = os.environ.get(variavel)
        if not pasta:
            continue

        caminho = os.path.join(
            pasta,
            "Programs" if variavel == "LOCALAPPDATA" else "",
            "Microsoft VS Code",
            "Code.exe"
        )
        if os.path.isfile(caminho):
            return caminho

    return None


def pesquisar_google(pesquisa):
    pesquisa = urllib.parse.quote_plus(pesquisa)

    url = f"https://www.google.com/search?q={pesquisa}"

    webbrowser.open_new_tab(url)
    return True


def pesquisar_youtube(pesquisa):
    pesquisa = urllib.parse.quote_plus(pesquisa)

    url = f"https://www.youtube.com/results?search_query={pesquisa}"

    return webbrowser.open_new_tab(url)


def abrir_site(site):
    site = _normalizar(site)
    if site in SITES:
        return bool(webbrowser.open_new_tab(SITES[site]))

    return False


def abrir_programa(programa):
    programa = _normalizar(programa)

    if programa in NOMES_VS_CODE:
        caminho = _localizar_vs_code()
        if caminho:
            try:
                if caminho.lower().endswith((".bat", ".cmd")):
                    subprocess.Popen(["cmd.exe", "/c", caminho, "--new-window"])
                else:
                    subprocess.Popen([caminho, "--new-window"])
                return True
            except OSError:
                return False

        return False

    if programa in PROGRAMAS:
        try:
            opcoes = {}
            if programa in ("chrome", "edge") and os.name == "nt":
                opcoes["creationflags"] = subprocess.CREATE_NO_WINDOW
            subprocess.Popen(PROGRAMAS[programa], **opcoes)
            return True
        except OSError:
            return False

    return False


def executar_comando(comando):
    comando = _normalizar(comando)

    prefixos_youtube = (
        "pesquise no youtube",
        "pesquisar no youtube",
        "pesquisa no youtube",
        "procure no youtube",
        "busque no youtube",
    )
    for prefixo in prefixos_youtube:
        if comando == prefixo or comando.startswith(prefixo + " "):
            pesquisa = comando[len(prefixo):].strip()
            if pesquisa.startswith(("por ", "sobre ")):
                pesquisa = pesquisa.split(" ", 1)[1].strip()
            if pesquisa:
                if pesquisar_youtube(pesquisa):
                    return f"Pesquisando {pesquisa} no YouTube."
                return "Não consegui abrir o navegador para pesquisar no YouTube."
            return "Diga o que você quer pesquisar no YouTube."

    prefixos_google = (
        "pesquise no google",
        "pesquisar no google",
        "pesquisa no google",
        "procure no google",
        "busque no google",
        "pesquise na internet",
        "pesquisar na internet",
        "pesquisa na internet",
        "procure na internet",
        "busque na internet",
        "pesquise na web",
        "pesquisar na web",
        "pesquisa na web",
        "procure na web",
        "busque na web",
        "pesquise",
        "pesquisar",
        "pesquisa",
        "procure",
        "procura",
        "busque",
    )
    for prefixo in prefixos_google:
        if comando == prefixo or comando.startswith(prefixo + " "):
            pesquisa = comando[len(prefixo):].strip()
            if pesquisa.startswith(("por ", "sobre ")):
                pesquisa = pesquisa.split(" ", 1)[1].strip()
            if pesquisa:
                if pesquisar_google(pesquisa):
                    return f"Pesquisando {pesquisa} no Google."
                return "Não consegui abrir o navegador para pesquisar no Google."
            return "Diga o que você quer pesquisar."

    for verbo in ("abra ", "abrir ", "abre "):
        if comando.startswith(verbo):
            nome = comando[len(verbo):].strip()
            for artigo in ("o ", "a ", "os ", "as "):
                if nome.startswith(artigo):
                    nome = nome[len(artigo):].strip()
                    break
            if nome.startswith("site do "):
                nome = nome[len("site do "):].strip()
            elif nome.startswith("site "):
                nome = nome[len("site "):].strip()

            if abrir_site(nome):
                return f"Abrindo {nome}."

            if abrir_programa(nome):
                nome_exibicao = (
                    "VS Code" if _normalizar(nome) in NOMES_VS_CODE else nome
                )
                return f"Abrindo {nome_exibicao}."

            if _normalizar(nome) in SITES:
                return "Não consegui abrir o site. Verifique se há um navegador configurado."

            if _normalizar(nome) in NOMES_VS_CODE:
                return "Não encontrei o VS Code. Verifique se está instalado."

    return None
