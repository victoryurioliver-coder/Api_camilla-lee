import re


def obter_ip(request):
    encaminhado = request.META.get("HTTP_X_FORWARDED_FOR")
    ip = encaminhado.split(",")[0].strip() if encaminhado else request.META.get("REMOTE_ADDR", "")
    return ip[:45]


def analisar_user_agent(ua):
    """Extrai sistema operacional, navegador e tipo de dispositivo do User-Agent."""
    ua = ua or ""
    if "Windows" in ua:
        so = "Windows"
    elif "Android" in ua:
        so = "Android"
    elif "iPhone" in ua or "iPad" in ua or "iPod" in ua:
        so = "iOS"
    elif "Mac OS X" in ua or "Macintosh" in ua:
        so = "macOS"
    elif "Linux" in ua:
        so = "Linux"
    else:
        so = "Desconhecido"

    if re.search(r"Edg(e|A|iOS)?/", ua):
        navegador = "Edge"
    elif "OPR/" in ua or "Opera" in ua:
        navegador = "Opera"
    elif "Firefox/" in ua or "FxiOS" in ua:
        navegador = "Firefox"
    elif "Chrome/" in ua or "CriOS" in ua:
        navegador = "Chrome"
    elif "Safari/" in ua:
        navegador = "Safari"
    else:
        navegador = "Desconhecido"

    if "iPad" in ua or "Tablet" in ua:
        dispositivo = "Tablet"
    elif "Mobile" in ua or "Android" in ua or "iPhone" in ua:
        dispositivo = "Celular"
    else:
        dispositivo = "Computador"
    return so, navegador, dispositivo


def registrar_login(request, status, usuario=None, email=""):
    from .models import HistoricoLogin

    so, navegador, dispositivo = analisar_user_agent(request.META.get("HTTP_USER_AGENT", ""))
    HistoricoLogin.objects.create(
        usuario=usuario,
        email_tentativa=email[:180],
        ip=obter_ip(request),
        sistema_operacional=so,
        navegador=navegador,
        dispositivo=dispositivo,
        status=status,
    )
