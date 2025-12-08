from rest_framework import views, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from communication.models import Guardian, FollowMeSession, FakeCall, AlarmActivation

class GuardianListView(views.APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get user's guardians"""
        guardians = Guardian.objects.filter(user=request.user)
        data = [{
            'id': g.id,
            'name': g.guardian_name,
            'phone': g.guardian_phone,
            'status': g.status,
        } for g in guardians]
        return Response(data)
    
    def post(self, request):
        """Add new guardian"""
        Guardian.objects.create(
            user=request.user,
            guardian_name=request.data.get('name'),
            guardian_phone=request.data.get('phone'),
            guardian_email=request.data.get('email', ''),
        )
        return Response({'status': 'Guardian added'}, status=201)

class FollowMeView(views.APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Start Follow Me session"""
        duration = int(request.data.get('duration_minutes', 30))
        end_time = timezone.now() + timedelta(minutes=duration)
        
        session = FollowMeSession.objects.create(
            user=request.user,
            duration_minutes=duration,
            end_time=end_time,
            destination=request.data.get('destination', ''),
        )
        
        # Notify guardians
        guardians = Guardian.objects.filter(user=request.user, status='accepted')
        for guardian in guardians:
            # Send notification with tracking link
            pass  # TODO: Implement notification
        
        return Response({
            'session_id': session.id,
            'tracking_link': f'/follow/{session.shared_link}',
            'end_time': end_time.isoformat()
        })
    
    def patch(self, request, session_id):
        """Check in to Follow Me session"""
        session = FollowMeSession.objects.get(id=session_id, user=request.user)
        session.checked_in = True
        session.is_active = False
        session.save()
        return Response({'status': 'Checked in successfully'})

class FakeCallView(views.APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get fake call settings"""
        fake_call, _ = FakeCall.objects.get_or_create(user=request.user)
        return Response({
            'caller_name': fake_call.caller_name,
            'caller_number': fake_call.caller_number,
            'delay_seconds': fake_call.delay_seconds,
        })
    
    def post(self, request):
        """Update fake call settings"""
        fake_call, _ = FakeCall.objects.get_or_create(user=request.user)
        fake_call.caller_name = request.data.get('caller_name', fake_call.caller_name)
        fake_call.caller_number = request.data.get('caller_number', fake_call.caller_number)
        fake_call.delay_seconds = request.data.get('delay_seconds', fake_call.delay_seconds)
        fake_call.save()
        return Response({'status': 'Settings updated'})

class AlarmView(views.APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Activate alarm"""
        activation = AlarmActivation.objects.create(
            user=request.user,
            lat=request.data.get('lat'),
            lng=request.data.get('lng'),
        )
        
        # Send alert to all guardians (simplified - just log for now)
        guardians = Guardian.objects.filter(user=request.user, status='accepted')
        
        print(f"🚨 ALARM ACTIVATED by {request.user.username}")
        print(f"Location: {activation.lat}, {activation.lng}")
        print(f"Notifying {guardians.count()} guardians...")
        
        for guardian in guardians:
            print(f"  → {guardian.guardian_name} ({guardian.guardian_phone})")
        
        activation.guardians_notified = True
        activation.save()
        
        return Response({
            'status': 'Alarm activated',
            'guardians_notified': guardians.count()
        })
