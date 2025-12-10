from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import UserIncidentReport, IncidentHotspot, SafeZone
import json

# ... (omitted code)

def get_map_layers(request):
    """
    Return distinct layers for map: Safe Zones, Hotspots
    """
    safe_zones = SafeZone.objects.all()
    hotspots = IncidentHotspot.objects.all()
    
    return JsonResponse({
        'safe_zones': [{
            'id': s.id, 'name': s.name, 'type': s.type, 
            'lat': s.lat, 'lng': s.lng, 'desc': s.description
        } for s in safe_zones],
        'hotspots': [{
            'id': h.id, 'type': h.type, 'severity': h.severity,
            'lat': h.lat, 'lng': h.lng, 'desc': h.description
        } for h in hotspots]
    })

@login_required
def report_incident(request):
    if request.method == 'POST':
        try:
            # Handle standard form submission or multipart/form-data
            # If Content-Type is application/json (legacy), use json load
            if request.content_type == 'application/json':
                 data = json.loads(request.body)
            else:
                 data = request.POST

            image = request.FILES.get('image')
            
            UserIncidentReport.objects.create(
                user=request.user,
                lat=data.get('lat'),
                lng=data.get('lng'),
                type=data.get('type'),
                description=data.get('description', ''),
                image=image
            )
            return JsonResponse({'status': 'success', 'message': 'Report submitted successfully'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return render(request, 'safety/report.html')

def get_heatmap_data(request):
    """
    Return combined data from verified hotspots and user reports
    """
    hotspots = IncidentHotspot.objects.all()
    user_reports = UserIncidentReport.objects.filter(status='Verified')
    
    data = []
    
    # Add official hotspots
    for h in hotspots:
        intensity = 0.5
        if h.severity == 'High': intensity = 0.8
        if h.severity == 'Critical': intensity = 1.0
        
        data.append([h.lat, h.lng, intensity])
        
    # Add verified user reports
    for r in user_reports:
        data.append([r.lat, r.lng, 0.6]) # Default intensity for user reports
        
    return JsonResponse({'heatmap_data': data})

@login_required
def verify_list(request):
    # Only allow users with high reputation or staff to verify
    # For demo: allow all logged in users, or check current user reputation
    reports = UserIncidentReport.objects.filter(status='Pending').order_by('-created_at')
    return render(request, 'safety/verify_list.html', {'reports': reports})

@login_required
def verify_action(request, report_id, action):
    report = get_object_or_404(UserIncidentReport, id=report_id)
    
    if action == 'approve':
        report.status = 'Verified'
        report.save()
        
        # Gamification: Reputation
        if report.user and hasattr(report.user, 'profile'):
            report.user.profile.reputation_score += 5
            report.user.profile.save()
            
    elif action == 'reject':
        report.status = 'Rejected'
        report.save()
        
    return redirect('verify_list')


def safety_tips(request):
    return render(request, 'safety/tips.html')
