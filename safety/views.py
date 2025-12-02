from django.shortcuts import render, redirect
from .models import SafetyTip, UserIncidentReport
from django.contrib.auth.decorators import login_required

def safety_tips(request):
    tips = SafetyTip.objects.order_by('-priority')
    return render(request, 'safety/tips.html', {'tips': tips})

@login_required
def report_incident(request):
    if request.method == 'POST':
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')
        type = request.POST.get('type')
        desc = request.POST.get('description')
        UserIncidentReport.objects.create(
            user=request.user,
            lat=lat,
            lng=lng,
            type=type,
            description=desc
        )
        return redirect('home') # Should redirect to a success page or show message
    return render(request, 'safety/report.html')
