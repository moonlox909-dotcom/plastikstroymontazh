from django.http import HttpResponse
def lockout_response(request, credentials, *args, **kwargs):
    return HttpResponse(
        "<h1>Вход временно заблокирован</h1><p>Слишком много неудачных попыток. "
        "Попробуйте снова позже.</p>", status=429
    )
