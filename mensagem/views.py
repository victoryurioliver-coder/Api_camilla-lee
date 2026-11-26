
from rest_framework import generics, filters 
from .permissions import IsAdminOrReadOnly

from .models import Mensagem
from .serializers import MensagemSerializer


class mensagemListCreateView(generics.ListCreateAPIView):
    queryset = Mensagem.objects.all()
    serializer_class = MensagemSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]

    search_fields = ['nome', 'mensagem']
    ordering_fields = ['nome', 'criado_em']

    def get_queryset(self):
        queryset = Mensagem.objects.all()

        nome = self.request.query_params.get('nome')

        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        return queryset


class mensagemDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Mensagem.objects.all()
    serializer_class = MensagemSerializer
    permission_classes = [IsAdminOrReadOnly]