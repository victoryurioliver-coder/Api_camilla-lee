from rest_framework import generics
from .models import Depoimento
from .serializers import DepoimentoSerializer


class DepoimentoListCreateView(generics.ListCreateAPIView):
    queryset = Depoimento.objects.all()
    serializer_class = DepoimentoSerializer


class DepoimentoDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Depoimento.objects.all()
    serializer_class = DepoimentoSerializer