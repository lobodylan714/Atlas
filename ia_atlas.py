
from openai import OpenAI
import os


_cliente = None
_chave_utilizada = None


def obter_chave_api():
    chave = os.environ.get("OPENAI_API_KEY")

    if not chave and os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                "Environment"
            ) as chave_registro:
                chave, _ = winreg.QueryValueEx(
                    chave_registro,
                    "OPENAI_API_KEY"
                )
        except FileNotFoundError:
            chave = None

    return chave


def obter_cliente():
    global _cliente, _chave_utilizada

    chave = obter_chave_api()

    if not chave:
        return None

    if _cliente is None or chave != _chave_utilizada:
        _cliente = OpenAI(
            api_key=chave,
            timeout=20.0,
            max_retries=1
        )
        _chave_utilizada = chave

    return _cliente


def perguntar_ia(pergunta, historico=None):

    cliente = obter_cliente()

    if not cliente:
        return (
            "Não encontrei a chave da OpenAI. "
            "Meus outros recursos continuam funcionando."
        )

    try:
        mensagens = []

        # Mantém apenas as últimas 6 mensagens
        if historico:
            for papel, texto in historico[-6:]:
                mensagens.append({
                    "role": papel,
                    "content": texto
                })

        mensagens.append({
            "role": "user",
            "content": pergunta
        })

        resposta = cliente.responses.create(
            model="gpt-4o-mini",
            instructions=(
                "Você é Atlas, um assistente pessoal. "
                "Responda em português brasileiro. "
                "Seja natural, direto e objetivo. "
                "Evite introduções desnecessárias."
            ),
            input=mensagens,
            max_output_tokens=220
        )

        texto = resposta.output_text

        if not texto:
            return "Não consegui obter uma resposta."

        return texto.strip()

    except Exception as erro:
        mensagem_erro = str(erro).lower()

        print(f"Erro da IA: {erro}")

        if (
            "insufficient_quota" in mensagem_erro
            or "credit_balance_exhausted" in mensagem_erro
            or "quota" in mensagem_erro
            or "429" in mensagem_erro
        ):
            return (
                "Minha inteligência artificial está sem créditos. "
                "Meus comandos locais continuam funcionando."
            )

        if "401" in mensagem_erro or "authentication" in mensagem_erro:
            return (
                "Minha chave da OpenAI não foi aceita. "
                "Verifique a configuração da chave."
            )

        if "403" in mensagem_erro:
            return "Acesso à inteligência artificial não autorizado."

        if "timeout" in mensagem_erro:
            return (
                "A inteligência artificial demorou demais. "
                "Podemos tentar novamente."
            )

        return (
            "Não consegui acessar a inteligência artificial agora. "
            "Meus outros recursos continuam funcionando."
        )
