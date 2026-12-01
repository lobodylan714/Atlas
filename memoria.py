
import json
from pathlib import Path

ARQUIVO_MEMORIA = Path(__file__).with_name("memoria_atlas.json")


def carregar_memoria():
    if not ARQUIVO_MEMORIA.exists():
        return {
            "nome": "",
            "preferencias": {},
            "informacoes": {},
            "outras": []
        }

    try:
        with ARQUIVO_MEMORIA.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        # Compatibilidade com a memória antiga, que era uma lista.
        if isinstance(dados, list):
            nova_memoria = {
                "nome": "",
                "preferencias": {},
                "informacoes": {},
                "outras": dados
            }
            salvar_memoria(nova_memoria)
            return nova_memoria

        if not isinstance(dados, dict):
            raise ValueError("Formato de memória inválido.")

        return {
            "nome": dados.get("nome", ""),
            "preferencias": dados.get("preferencias", {}),
            "informacoes": dados.get("informacoes", {}),
            "outras": dados.get("outras", [])
        }

    except (json.JSONDecodeError, OSError, ValueError):
        return {
            "nome": "",
            "preferencias": {},
            "informacoes": {},
            "outras": []
        }


def salvar_memoria(memoria):
    with ARQUIVO_MEMORIA.open("w", encoding="utf-8") as arquivo:
        json.dump(memoria, arquivo, ensure_ascii=False, indent=4)


def lembrar(informacao):
    informacao = informacao.strip().rstrip(".!?")

    if not informacao:
        return "Você precisa me dizer o que devo lembrar."

    memoria = carregar_memoria()
    texto = informacao.casefold()

    # Guardar o nome.
    for prefixo in ("meu nome é ", "meu nome e "):
        if texto.startswith(prefixo):
            nome = informacao[len(prefixo):].strip()
            if nome:
                memoria["nome"] = nome
                salvar_memoria(memoria)
                return f"Pronto! Vou lembrar que seu nome é {nome}."

    # Guardar informações no formato "minha cor favorita é azul".
    if " é " in texto or " e " in texto:
        separador = " é " if " é " in texto else " e "
        posicao = texto.index(separador)
        chave = informacao[:posicao].strip()
        valor = informacao[posicao + len(separador):].strip()

        if chave and valor:
            if any(p in chave.casefold() for p in
                   ("favorit", "gosto", "prefiro", "minha música",
                    "minha musica", "meu estilo")):
                categoria = "preferencias"
            else:
                categoria = "informacoes"

            memoria[categoria][chave] = valor
            salvar_memoria(memoria)
            return f"Pronto! Guardei {chave}: {valor}."

    # Guardar outras informações como frases.
    if informacao not in memoria["outras"]:
        memoria["outras"].append(informacao)
        salvar_memoria(memoria)
        return "Pronto! Guardei essa informação."

    return "Essa informação já está guardada."


def consultar_memoria():
    memoria = carregar_memoria()
    partes = []

    if memoria["nome"]:
        partes.append(f"Nome: {memoria['nome']}")

    for categoria, titulo in (
        ("preferencias", "Preferências"),
        ("informacoes", "Outras informações")
    ):
        dados = memoria[categoria]
        if dados:
            itens = "; ".join(
                f"{chave}: {valor}" for chave, valor in dados.items()
            )
            partes.append(f"{titulo}: {itens}")

    if memoria["outras"]:
        partes.append("Lembretes: " + "; ".join(memoria["outras"]))

    if not partes:
        return "Minha memória ainda está vazia."

    return "Aqui está o que lembro. " + ". ".join(partes)


def consultar_nome():
    memoria = carregar_memoria()
    if memoria["nome"]:
        return f"Seu nome é {memoria['nome']}."
    return "Ainda não sei seu nome. Como você se chama?"


def esquecer_informacao(termo):
    termo = termo.strip().casefold()
    memoria = carregar_memoria()

    if not termo:
        return "Diga qual informação devo esquecer."

    if memoria["nome"] and termo in memoria["nome"].casefold():
        memoria["nome"] = ""
        salvar_memoria(memoria)
        return "Apaguei essa informação da memória."

    for categoria in ("preferencias", "informacoes"):
        for chave, valor in list(memoria[categoria].items()):
            if termo in chave.casefold() or termo in str(valor).casefold():
                del memoria[categoria][chave]
                salvar_memoria(memoria)
                return "Apaguei essa informação da memória."

    for item in memoria["outras"][:]:
        if termo in item.casefold():
            memoria["outras"].remove(item)
            salvar_memoria(memoria)
            return "Apaguei esse lembrete da memória."

    return "Não encontrei essa informação na memória."


def esquecer_memoria():
    memoria = {
        "nome": "",
        "preferencias": {},
        "informacoes": {},
        "outras": []
    }
    salvar_memoria(memoria)
    return "Apaguei todas as informações da minha memória."
