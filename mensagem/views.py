from django.utils.dateparse import parse_date
from rest_framework import filters, generics
from rest_framework.exceptions import ValidationError

from common.permissions import IsOwnerOrAdmin

from .models import Mensagem, Servico
from .serializers import MensagemSerializer


class MensagemBaseMixin:
    serializer_class = MensagemSerializer
    permission_classes = [IsOwnerOrAdmin]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Mensagem.objects.none()
        qs = Mensagem.objects.all()
        if not self.request.user.eh_admin:
            qs = qs.filter(usuario=self.request.user)  # usuário comum só vê as suas
        return qs


class MensagemListCreateView(MensagemBaseMixin, generics.ListCreateAPIView):
    """Lista (só as suas; ADMIN vê todas) e envia mensagens. Filtros: servico, nome, data_inicio, data_fim."""

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "mensagem"]
    ordering_fields = ["nome", "criado_em", "servico"]

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("servico"):
            if p["servico"] not in Servico.values:
                raise ValidationError({"servico": [f"Valores aceitos: {', '.join(Servico.values)}."]})
            qs = qs.filter(servico=p["servico"])
        if p.get("nome"):
            qs = qs.filter(nome__icontains=p["nome"])
        for chave, filtro in (("data_inicio", "criado_em__date__gte"), ("data_fim", "criado_em__date__lte")):
            if p.get(chave):
                data = parse_date(p[chave])
                if data is None:
                    raise ValidationError({chave: ["Use o formato AAAA-MM-DD."]})
                qs = qs.filter(**{filtro: data})
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        nome = serializer.validated_data.get("nome") or user.nome
        serializer.save(usuario=user, nome=nome[:100])


class MensagemDetailView(MensagemBaseMixin, generics.RetrieveUpdateDestroyAPIView):
    pass
