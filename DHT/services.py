from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from .models import Alerte, Operateur


def get_severite(temp):
    """Détermine le niveau d'alerte selon la température."""
    if 10 <= temp <= 25:
        return 'NORMAL'
    elif (8 <= temp < 10) or (25 < temp <= 27):
        return 'CRITIQUE'
    else:  # < 8 ou > 27
        return 'DANGER'


def traiter_mesure_dht(instance):
    """Gère la cascade d'emails et la création d'alertes."""
    temp = instance.temp
    severite = get_severite(temp)

    if severite == 'NORMAL':
        # Résolution automatique si la température revient à la normale
        Alerte.objects.filter(est_resolue=False).update(est_resolue=True)
        return

    # 1. Récupérer l'alerte active ou en créer une nouvelle
    alerte, created = Alerte.objects.get_or_create(
        est_resolue=False,
        defaults={'temperature_valeur': temp, 'severite': severite}
    )

    # 2. Calcul du temps écoulé pour choisir l'opérateur (Cascade 20 min)
    duree = timezone.now() - alerte.date_debut
    minutes = duree.total_seconds() / 60

    if minutes >= 40:
        niveau_requis = 3
    elif minutes >= 20:
        niveau_requis = 2
    else:
        niveau_requis = 1

    # 3. Récupérer l'opérateur en base et envoyer l'email
    try:
        op = Operateur.objects.get(role=niveau_requis)
        alerte.op_actuel = op
        alerte.save()

        # Envoi d'email seulement si l'opérateur n'a pas encore validé
        if not alerte.accuse_reception:
            sujet = f"⚠️ ALERTE {severite} - Niveau {niveau_requis}"
            message = (f"Bonjour {op.nom},\n\n"
                       f"Une température de {temp}°C (Statut: {severite}) a été détectée.\n"
                       f"L'incident a débuté le {alerte.date_debut.strftime('%d/%m %H:%M')}.\n\n"
                       f"Merci de valider l'accusé de réception sur le dashboard.")

            send_mail(
                sujet, message, settings.EMAIL_HOST_USER,
                [op.email], fail_silently=False
            )
            print(f"Email envoyé à {op.nom} ({op.email})")

    except Operateur.DoesNotExist:
        print(f"ERREUR : Aucun opérateur de niveau {niveau_requis} trouvé en base !")