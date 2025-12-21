from django.shortcuts import render
from django.http import JsonResponse
from .models import Dht11
from django.utils import timezone


def chart_history(request):
    """
    Retourne les mesures filtrées par start/end (ISO) ou par défaut le jour actuel
    ?start=YYYY-MM-DDTHH:MM:SS&end=YYYY-MM-DDTHH:MM:SS
    """
    start = request.GET.get('start')
    end = request.GET.get('end')

    if not start or not end:
        # Filtrer par le jour actuel
        today = timezone.localdate()  # date locale
        start_dt = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.min.time()))
        end_dt = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.max.time()))
    else:
        start_dt = timezone.make_aware(timezone.datetime.fromisoformat(start))
        end_dt = timezone.make_aware(timezone.datetime.fromisoformat(end))

    qs = Dht11.objects.filter(dt__range=(start_dt, end_dt)).order_by('dt')
    data = [{"temperature": d.temp, "humidity": d.hum, "timestamp": d.dt.isoformat()} for d in qs]
    return JsonResponse(data, safe=False)

def chart_view(request):
    return render(request, 'chart.html')  # ou 'myapp/chart.html' selon l'emplacement


def dashboard(request):
    # Rend juste la page; les données sont chargées via JS
    return render(request, "dashboard.html")

def latest_json(request):
    # Fournit la dernière mesure en JSON (sans passer par api.py)
    last = Dht11.objects.order_by('-dt').values('temp', 'hum', 'dt').first()
    if not last:
        return JsonResponse({"detail": "no data"}, status=404)
    return JsonResponse({
        "temperature": last["temp"],
        "humidity":    last["hum"],
        "timestamp":   last["dt"].isoformat()
    })