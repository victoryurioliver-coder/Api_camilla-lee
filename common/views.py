from django.http import JsonResponse
from drf_spectacular.utils import extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView


class SaudeView(APIView):
    """Health check para monitoramento da hospedagem."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    @extend_schema(responses={200: {"type": "object", "properties": {"status": {"type": "string"}}}})
    def get(self, request):
        return Response({"status": "ok"})


def erro_404(request, exception=None):
    return JsonResponse(
        {"status": 404, "erro": "Não encontrado", "mensagem": "Rota inexistente."}, status=404
    )


def erro_500(request):
    return JsonResponse(
        {"status": 500, "erro": "Erro interno", "mensagem": "Ocorreu um erro inesperado."},
        status=500,
    )
