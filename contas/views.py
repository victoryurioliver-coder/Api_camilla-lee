import secrets
from datetime import timedelta

from django.core.mail import send_mail
from django.db.models import Count
from django.utils import timezone
from django.utils.dateparse import parse_date
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import filters, generics, mixins, permissions, status, viewsets
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from common.permissions import IsAdminPerfil

from .models import CodigoRedefinicaoSenha, HistoricoLogin, Usuario
from .serializers import (
    AdminUsuarioSerializer,
    CadastroSerializer,
    EsqueciSenhaSerializer,
    HistoricoLoginSerializer,
    LoginSerializer,
    LogoutSerializer,
    RedefinirSenhaSerializer,
    UsuarioSerializer,
)
from .utils import registrar_login

VALIDADE_CODIGO_MIN = 15


class CadastroView(generics.CreateAPIView):
    serializer_class = CadastroSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "cadastro"


class LoginView(TokenObtainPairView):
    """Login por e-mail e senha. Registra cada tentativa no histórico de logins."""

    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request, *args, **kwargs):
        email = request.data.get("email", "") if isinstance(request.data, dict) else ""
        email = email.strip().lower() if isinstance(email, str) else ""
        try:
            resposta = super().post(request, *args, **kwargs)
        except APIException:
            if email:
                registrar_login(
                    request, HistoricoLogin.Status.FALHA,
                    usuario=Usuario.objects.filter(email=email).first(), email=email,
                )
            raise
        usuario = Usuario.objects.filter(email=email).first()
        registrar_login(request, HistoricoLogin.Status.SUCESSO, usuario=usuario, email=email)
        return resposta


class RenovarTokenView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []


class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer

    @extend_schema(responses={204: None})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            RefreshToken(serializer.validated_data["refresh"]).blacklist()
        except TokenError:
            raise ValidationError({"refresh": ["Token inválido ou expirado."]})
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UsuarioSerializer

    def get_object(self):
        return self.request.user


class EsqueciSenhaView(generics.GenericAPIView):
    """Envia um código de 6 dígitos por e-mail. A resposta é sempre a mesma (não revela se o e-mail existe)."""

    serializer_class = EsqueciSenhaSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "recuperacao"

    @extend_schema(responses={200: {"type": "object", "properties": {"mensagem": {"type": "string"}}}})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower()
        if Usuario.objects.filter(email=email, is_active=True).exists():
            CodigoRedefinicaoSenha.objects.filter(email=email, utilizado=False).update(utilizado=True)
            codigo = f"{secrets.randbelow(10**6):06d}"
            CodigoRedefinicaoSenha.objects.create(
                email=email, codigo=codigo,
                expira_em=timezone.now() + timedelta(minutes=VALIDADE_CODIGO_MIN),
            )
            send_mail(
                "Código de recuperação de senha - Camila Lee",
                f"Seu código de recuperação é: {codigo}\n"
                f"Ele vale por {VALIDADE_CODIGO_MIN} minutos. Se não foi você, ignore este e-mail.",
                None, [email],
            )
        return Response({"mensagem": "Se o e-mail estiver cadastrado, enviamos um código de 6 dígitos."})


class RedefinirSenhaView(generics.GenericAPIView):
    serializer_class = RedefinirSenhaSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "recuperacao"

    @extend_schema(responses={200: {"type": "object", "properties": {"mensagem": {"type": "string"}}}})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        email = d["email"].lower()
        registro = (
            CodigoRedefinicaoSenha.objects.filter(email=email, utilizado=False, expira_em__gt=timezone.now())
            .order_by("-id").first()
        )
        usuario = Usuario.objects.filter(email=email, is_active=True).first()
        if not registro or not usuario or not secrets.compare_digest(registro.codigo, d["codigo"]):
            raise ValidationError({"codigo": ["Código inválido ou expirado."]})
        usuario.set_password(d["nova_senha"])
        usuario.save(update_fields=["password"])
        registro.utilizado = True
        registro.save(update_fields=["utilizado"])
        # encerra as sessões antigas: invalida todos os refresh tokens do usuário
        for token in OutstandingToken.objects.filter(user=usuario):
            BlacklistedToken.objects.get_or_create(token=token)
        return Response({"mensagem": "Senha redefinida com sucesso."})


class AdminUsuarioViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin,
    mixins.DestroyModelMixin, viewsets.GenericViewSet,
):
    """Gestão de usuários (somente ADMIN). Filtros: perfil, is_active, search, ordering."""

    serializer_class = AdminUsuarioSerializer
    permission_classes = [IsAdminPerfil]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "email", "telefone"]
    ordering_fields = ["nome", "email", "criado_em"]
    ordering = ["id"]

    def get_queryset(self):
        qs = Usuario.objects.select_related("perfil")
        p = self.request.query_params
        if p.get("perfil"):
            qs = qs.filter(perfil__nome=p["perfil"].upper())
        if p.get("is_active") in ("true", "false"):
            qs = qs.filter(is_active=p["is_active"] == "true")
        return qs

    def perform_destroy(self, instance):
        if instance.pk == self.request.user.pk:
            raise PermissionDenied("Você não pode excluir a própria conta por aqui.")
        instance.delete()


def _filtrar_periodo(qs, params):
    for chave, filtro in (("data_inicio", "data_hora__date__gte"), ("data_fim", "data_hora__date__lte")):
        if params.get(chave):
            data = parse_date(params[chave])
            if data is None:
                raise ValidationError({chave: ["Use o formato AAAA-MM-DD."]})
            qs = qs.filter(**{filtro: data})
    return qs


class HistoricoLoginViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """Histórico de logins (somente ADMIN). Filtros: status, search, data_inicio, data_fim."""

    serializer_class = HistoricoLoginSerializer
    permission_classes = [IsAdminPerfil]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["usuario__nome", "usuario__email", "email_tentativa", "ip", "navegador"]
    ordering_fields = ["data_hora", "status"]

    def get_queryset(self):
        qs = HistoricoLogin.objects.select_related("usuario")
        p = self.request.query_params
        if p.get("status"):
            if p["status"].upper() not in HistoricoLogin.Status.values:
                raise ValidationError({"status": ["Valores aceitos: SUCESSO, FALHA."]})
            qs = qs.filter(status=p["status"].upper())
        return _filtrar_periodo(qs, p)


class ResumoLoginsView(APIView):
    """Indicadores de acesso (padrão: últimos 30 dias)."""

    permission_classes = [IsAdminPerfil]

    @extend_schema(
        parameters=[OpenApiParameter("dias", int, description="Janela em dias (1 a 365). Padrão 30.")],
        responses={200: {"type": "object"}},
    )
    def get(self, request):
        try:
            dias = int(request.query_params.get("dias", 30))
        except ValueError:
            raise ValidationError({"dias": ["Informe um número inteiro."]})
        if not 1 <= dias <= 365:
            raise ValidationError({"dias": ["Use um valor entre 1 e 365."]})
        qs = HistoricoLogin.objects.filter(data_hora__gte=timezone.now() - timedelta(days=dias))
        sucessos = qs.filter(status=HistoricoLogin.Status.SUCESSO)
        return Response({
            "periodo_dias": dias,
            "total_logins": qs.count(),
            "sucessos": sucessos.count(),
            "falhas": qs.filter(status=HistoricoLogin.Status.FALHA).count(),
            "usuarios_distintos": sucessos.exclude(usuario=None).values("usuario").distinct().count(),
            "total_usuarios": Usuario.objects.count(),
            "por_navegador": list(sucessos.values("navegador").annotate(total=Count("id")).order_by("-total")),
            "por_dispositivo": list(sucessos.values("dispositivo").annotate(total=Count("id")).order_by("-total")),
            "por_sistema_operacional": list(
                sucessos.values("sistema_operacional").annotate(total=Count("id")).order_by("-total")
            ),
        })
