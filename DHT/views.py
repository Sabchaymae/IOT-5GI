from django.utils import timezone
from django.http import JsonResponse
from .models import Dht11, Alerte
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django import forms
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from .forms import SignupForm
import json
from django.http import JsonResponse
from .models import Alerte
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Dht11, Alerte
import pandas as pd
#
# --- 1. Gardez CETTE version (L'aiguilleur) ---
@login_required
def dashboard(request):
    role = request.user.first_name  # Le rôle stocké à l'inscription

    if role == 'admin':
        return redirect('adashboard')
    elif role == 'technicien':
        return redirect('tech_dash')
    elif role == 'responsable':
        return redirect('resp_dash')
    elif role == 'direction':
        return redirect('dir_dash')

    # Si aucun rôle match, page par défaut
    return render(request, "dashboard.html")

# --- 2. Vues spécifiques (Vérifiez les fichiers HTML) ---
@login_required
def tech_view(request):
    return render(request, "tech_dash.html")

@login_required
def resp_view(request):
    return render(request, "resp_dash.html")

@login_required
def dir_view(request):
    return render(request, "dir_dash.html")

@login_required
def admin_view(request):
    # ATTENTION: Vous aviez mis dashboard.html ici, vérifiez si c'est bien adashboard.html
    return render(request, "dashboard.html")

# --- 3. SUPPRIMEZ cette partie plus bas dans votre fichier ---
# def dashboard(request):  <-- À SUPPRIMER
#    return render(request, "dashboard.html") <-- À SUPPRIMER
def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role')
            # On stocke le rôle dans 'first_name' pour l'utiliser dans le HTML
            user.first_name = role
            if role == 'admin':
                user.is_staff = True # Donne accès à l'interface admin Django si besoin
            user.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, "signup.html", {'form': form})
# Dashboard principal
#def dashboard(request):
    return render(request, "dashboard.html")

# Graphique température
def graph_temp(request):
    return render(request, "graph_temp.html")

# Graphique humidité
def graph_hum(request):
    return render(request, "graph_hum.html")


def latest_json(request):
    last_measure = Dht11.objects.last()
    active_alerte = Alerte.objects.filter(est_resolue=False).last()

    data = {
        'temperature': last_measure.temp if last_measure else 0,
        'humidity': last_measure.hum if last_measure else 0,
        'timestamp': last_measure.dt if last_measure else None,
        'incident_start': active_alerte.date_debut if active_alerte else None,
        'severite': active_alerte.severite if active_alerte else "NORMAL",

        # AJOUT : On envoie les commentaires stockés en base
        'comments': {
            'n1': active_alerte.commentaire_n1 if active_alerte else "",
            'n2': active_alerte.commentaire_n2 if active_alerte else "",
            'n3': active_alerte.commentaire_n3 if active_alerte else "",
        }
    }
    return JsonResponse(data)

# Historique pour charts
def chart_history(request):
    start = request.GET.get('start')
    end = request.GET.get('end')

    if not start or not end:
        today = timezone.localdate()
        start_dt = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.min.time()))
        end_dt = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.max.time()))
    else:
        start_dt = timezone.make_aware(timezone.datetime.fromisoformat(start))
        end_dt = timezone.make_aware(timezone.datetime.fromisoformat(end))

    qs = Dht11.objects.filter(dt__range=(start_dt, end_dt)).order_by('dt')
    data = [{"temperature": d.temp, "humidity": d.hum, "timestamp": d.dt.isoformat()} for d in qs]
    return JsonResponse(data, safe=False)


# Exemple de ce que doit faire votre vue de validation


def valider_intervention(request):
    if request.method == "POST":
        data = json.loads(request.body)
        niveau = data.get("niveau")
        commentaire = data.get("commentaire")

        # Récupérer la dernière alerte active (non résolue)
        try:
            alerte = Alerte.objects.filter(est_resolue=False).latest('date_debut')
        except Alerte.DoesNotExist:
            return JsonResponse({"error": "Aucune alerte active"}, status=404)

        # Sauvegarder le commentaire selon le niveau
        if niveau == 1:
            alerte.commentaire_n1 = commentaire
        elif niveau == 2:
            alerte.commentaire_n2 = commentaire
        elif niveau == 3:
            alerte.commentaire_n3 = commentaire
        else:
            return JsonResponse({"error": "Niveau invalide"}, status=400)

        alerte.accuse_reception = True
        alerte.save()

        return JsonResponse({"status": "ok", "message": "Commentaire enregistré"})

    return JsonResponse({"error": "Méthode non autorisée"}, status=405)
   
   # ------------------------
# Page incidents
@login_required
def incidents_page(request):
    """
    Affiche la page des incidents, avec filtre par date
    """
    return render(request, "incidents.html")


# ------------------------
# API incidents
@login_required
def api_incidents(request):
    """
    Renvoie les incidents en JSON.
    Possibilité de filtrer par date via GET parameters : start & end (format YYYY-MM-DD)
    """
    start = request.GET.get("start")
    end = request.GET.get("end")

    alerts = Alerte.objects.all().order_by('-date_debut')

    if start and end:
        alerts = alerts.filter(date_debut__date__gte=start, date_debut__date__lte=end)

    data = []
    for a in alerts:
        data.append({
            "temperature": a.temperature_valeur,
            "humidity": getattr(a, 'humidity_valeur', None),  # si tu n'as pas d'humidité, ça renvoie None
            "timestamp": a.date_debut.isoformat(),
            "incident_start": a.date_debut.isoformat() if not a.est_resolue else None,
            "severite": a.severite,
            "comments": {
                "n1": a.commentaire_n1 or "",
                "n2": a.commentaire_n2 or "",
                "n3": a.commentaire_n3 or ""
            }
        })

    return JsonResponse({"data": data})
    #



@login_required
def export_incidents_excel(request):
    # On récupère les champs existants dans votre modèle Alerte
    alerts = Alerte.objects.all().values(
        'date_debut', 'temperature_valeur', 'severite', 
        'commentaire_n1', 'commentaire_n2', 'commentaire_n3', 'est_resolue'
    )
    
    df = pd.DataFrame(list(alerts))
    
    if df.empty:
        return HttpResponse("Aucune donnée à exporter", status=204)

    # On renomme pour que ce soit joli dans Excel
    df.columns = ['Date', 'Température', 'Sévérité', 'Tech (N1)', 'Resp (N2)', 'Dir (N3)', 'Résolue']
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="rapport_alertes.xlsx"'
    
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Historique')
    
    return response

    #
    # --- Fin des fonctions précédentes ---

def modifier_seuils(request):  # <--- Vérifiez qu'il n'y a pas d'espace ici
    if request.user.first_name != 'admin':
        return JsonResponse({"status": "error", "message": "Accès refusé"}, status=403)

    if request.method == "POST":
        data = json.loads(request.body)
        config, created = SeuilTemperature.objects.get_or_create(id=1)
        
        config.danger_bas = float(data.get('dbas', 8.0))
        config.normal_bas = float(data.get('nbas', 10.0))
        config.normal_haut = float(data.get('nhaut', 25.0))
        config.danger_haut = float(data.get('dhaut', 27.0))
        config.save()
        
        return JsonResponse({"status": "ok", "message": "Seuils mis à jour !"})