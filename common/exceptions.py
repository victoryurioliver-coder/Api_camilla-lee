from rest_framework import exceptions
from rest_framework.views import exception_handler

TITULOS = {
    400: "Requisição inválida",
    401: "Não autenticado",
    403: "Acesso negado",
    404: "Não encontrado",
    405: "Método não permitido",
    409: "Conflito",
    415: "Tipo de conteúdo não suportado",
    429: "Muitas requisições",
}


def tratador_de_erros(exc, context):
    """Todo erro da API sai no mesmo formato JSON."""
    response = exception_handler(exc, context)
    if response is None:
        return None
    status = response.status_code
    dados = response.data
    detalhes = None
    if isinstance(exc, exceptions.ValidationError):
        mensagem = "Os dados enviados são inválidos."
        detalhes = dados
    elif isinstance(dados, dict) and "detail" in dados:
        mensagem = str(dados["detail"])
    else:
        mensagem = str(dados)
    corpo = {
        "status": status,
        "erro": TITULOS.get(status, "Erro"),
        "mensagem": mensagem,
    }
    if detalhes is not None:
        corpo["detalhes"] = detalhes
    response.data = corpo
    return response
