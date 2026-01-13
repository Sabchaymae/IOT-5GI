from .models import Dht11
from .serializers import DHT11serialize
from rest_framework.decorators import api_view
from rest_framework import generics
from rest_framework.response import Response

from .models import Alerte
from django.utils import timezone

from django.core.mail import send_mail
from django.conf import settings
from .services import traiter_mesure_dht
from .utils import send_telegram
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from .models import SeuilTemperature

@api_view(['GET'])
def Dlist(request):
    all_data = Dht11.objects.all()
    data = DHT11serialize(all_data, many=True).data
    return Response({'data': data})

class Dhtviews(generics.CreateAPIView):
    queryset = Dht11.objects.all()
    serializer_class = DHT11serialize

    def perform_create(self, serializer):
        # Sauvegarde la mesure du capteur
        instance = serializer.save()
        # Déclenche la logique d'incident et de cascade d'emails
        traiter_mesure_dht(instance)

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def valider_alerte(request):
    niveau = request.data.get('niveau')
    comment = request.data.get('comment')

    # On récupère l'alerte en cours
    alerte = Alerte.objects.filter(est_resolue=False).last()

    if alerte:
        alerte.accuse_reception = True
        alerte.commentaire = f"Niveau {niveau}: {comment}"
        # On pourrait aussi enregistrer qui a validé
        alerte.save()
        return Response({"status": "success"})

    return Response({"status": "error", "message": "Aucune alerte active"}, status=400)

#
def get_severite(temp):
    # On récupère la config ou on prend des valeurs par défaut si vide
    config = SeuilTemperature.objects.first()
    
    # Valeurs par défaut au cas où l'admin n'a rien créé
    d_bas = config.danger_bas if config else 8.0
    n_bas = config.normal_bas if config else 10.0
    n_haut = config.normal_haut if config else 25.0
    d_haut = config.danger_haut if config else 27.0

    if n_bas <= temp <= n_haut:
        return 'NORMAL'
    elif (d_bas <= temp < n_bas) or (n_haut < temp <= d_haut):
        return 'CRITIQUE'
    else:
        return 'DANGER'