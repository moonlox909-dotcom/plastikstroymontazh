
from django.shortcuts import render


def lockout_response(request, credentials, *args, **kwargs):
    return render(
        request,
        "lockout.html",
        status=429
    )
