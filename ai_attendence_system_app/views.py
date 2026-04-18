from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import json
import numpy as np
import cv2
import base64
from .models import UserProfile, Attendance
from ai_module.recognition import FaceRecognizer
from ai_module.face_encoing import FaceEncoder

def home(request):
    return render(request, 'home.html')

@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        face_data = data.get('face_data')
        
        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'message': 'Username already exists'})
        
        if User.objects.filter(email=email).exists():
            return JsonResponse({'success': False, 'message': 'Email already exists'})
        
        user = User.objects.create_user(username=username, email=email, password=password)
        
        recognizer = FaceRecognizer()
        encoder = FaceEncoder()
        
        if face_data:
            face_img = encoder.decode_from_base64(face_data.split(',')[1])
            encoding, message = recognizer.register_face(face_img)
            
            if encoding:
                UserProfile.objects.create(
                    user=user,
                    face_encoding=json.dumps(encoding)
                )
                return JsonResponse({'success': True, 'message': 'Registration successful'})
            else:
                user.delete()
                return JsonResponse({'success': False, 'message': message})
        
        return JsonResponse({'success': False, 'message': 'Face data required'})
    
    return render(request, 'register.html')

def login_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        login_type = data.get('login_type')
        face_data = data.get('face_data')
        
        if login_type == 'face':
            if not face_data:
                return JsonResponse({'success': False, 'message': 'Face data required'})
            
            recognizer = FaceRecognizer()
            encoder = FaceEncoder()
            
            face_img = encoder.decode_from_base64(face_data.split(',')[1])
            
            known_encodings = {}
            for profile in UserProfile.objects.exclude(face_encoding__isnull=True):
                try:
                    known_encodings[profile.user.id] = json.loads(profile.face_encoding)
                except:
                    pass
            
            if not known_encodings:
                return JsonResponse({'success': False, 'message': 'No registered users found'})
            
            user_id, message = recognizer.recognize_face(face_img, known_encodings)
            
            if user_id:
                try:
                    user = User.objects.get(id=user_id)
                    login(request, user)
                    return JsonResponse({'success': True, 'message': 'Login successful', 'redirect_url': '/dashboard/'})
                except User.DoesNotExist:
                    return JsonResponse({'success': False, 'message': 'User not found'})
            else:
                return JsonResponse({'success': False, 'message': message})
        
        elif login_type == 'password':
            username = data.get('username')
            password = data.get('password')
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                return JsonResponse({'success': True, 'message': 'Login successful', 'redirect_url': '/dashboard/'})
            else:
                return JsonResponse({'success': False, 'message': 'Invalid credentials'})
    
    return render(request, 'login.html')

def logout_user(request):
    logout(request)
    return redirect('home')

@login_required
def dashboard(request):
    total_users = User.objects.count()
    today_attendance = Attendance.objects.filter(date=timezone.now().date()).count()
    user_attendance = Attendance.objects.filter(user=request.user).order_by('-date')[:10]
    
    context = {
        'total_users': total_users,
        'today_attendance': today_attendance,
        'user_attendance': user_attendance
    }
    return render(request, 'dashboard.html', context)

@login_required
@csrf_exempt
def attendance(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        action = data.get('action')
        face_data = data.get('face_data')
        
        recognizer = FaceRecognizer()
        encoder = FaceEncoder()
        
        if face_data:
            face_img = encoder.decode_from_base64(face_data.split(',')[1])
            
            known_encodings = {}
            for profile in UserProfile.objects.exclude(face_encoding__isnull=True):
                try:
                    known_encodings[profile.user.id] = json.loads(profile.face_encoding)
                except:
                    pass
            
            user_id, message = recognizer.recognize_face(face_img, known_encodings)
            
            if user_id and user_id == request.user.id:
                today = timezone.now().date()
                
                if action == 'checkin':
                    attendance, created = Attendance.objects.get_or_create(
                        user=request.user,
                        date=today,
                        defaults={'status': 'present'}
                    )
                    if created:
                        return JsonResponse({'success': True, 'message': 'Checked in successfully'})
                    else:
                        return JsonResponse({'success': False, 'message': 'Already checked in today'})
                
                elif action == 'checkout':
                    try:
                        attendance = Attendance.objects.get(user=request.user, date=today)
                        if attendance.check_out_time:
                            return JsonResponse({'success': False, 'message': 'Already checked out today'})
                        attendance.check_out_time = timezone.now()
                        attendance.save()
                        return JsonResponse({'success': True, 'message': 'Checked out successfully'})
                    except Attendance.DoesNotExist:
                        return JsonResponse({'success': False, 'message': 'Check in first'})
            else:
                return JsonResponse({'success': False, 'message': 'Face not recognized or not matching'})
        
        return JsonResponse({'success': False, 'message': 'Face data required'})
    
    today_attendance = Attendance.objects.filter(user=request.user, date=timezone.now().date()).first()
    context = {
        'today_attendance': today_attendance
    }
    return render(request, 'attendence.html', context)
