from rest_framework import filters, generics

from common.permissions import IsAdminOrReadOnly

from .models import Depoimento
from .serializers import DepoimentoSerializer


class DepoimentoListCreateView(generics.ListCreateAPIView):
    """Leitura pública; criar/editar/excluir somente ADMIN."""

    queryset = Depoimento.objects.all()
    serializer_class = DepoimentoSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "profissao", "mensagem"]
    ordering_fields = ["nome", "criado_em"]


class DepoimentoDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Depoimento.objects.all()
    serializer_class = DepoimentoSerializer
    permission_classes = [IsAdminOrReadOnly]
