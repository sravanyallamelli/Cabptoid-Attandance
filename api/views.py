from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
import logging

from .models import User, Attendance, Leave, Holiday, Payslip
from .serializers import (
    UserSerializer, AttendanceSerializer, LeaveSerializer, 
    HolidaySerializer, PayslipSerializer
)

logger = logging.getLogger(__name__)

def check_admin(request):
    requester_id = request.headers.get('x-requester-id') or request.headers.get('X-Requester-Id')
    if not requester_id:
        return False
    try:
        user = User.objects.get(id=requester_id)
        if user.role == 'admin':
            return True
    except User.DoesNotExist:
        pass
    return False


@api_view(['POST'])
def login_view(request):
    mobile = request.data.get('mobile')
    password = request.data.get('password')
    print(f"Login attempt: mobile={mobile}, password={password}")
    try:
        user = User.objects.get(mobile=mobile, status='active')
        print(f"User found: {user.name}, password_in_db={user.password}")
        if user.password == password:
            serializer = UserSerializer(user)
            return Response(serializer.data)
        else:
            print(f"Password mismatch: received '{password}', expected '{user.password}'")
            return Response({"detail": f"Invalid password for {mobile}"}, status=status.HTTP_401_UNAUTHORIZED)
    except User.DoesNotExist:
        print(f"User not found: {mobile}")
        return Response({"detail": f"User {mobile} not found or inactive"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET', 'POST'])
def admin_staff(request):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        staff = User.objects.filter(role='staff')
        serializer = UserSerializer(staff, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data.copy()
        data['role'] = 'staff'
        serializer = UserSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": True})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'DELETE'])
def admin_staff_detail(request, staff_id):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        staff = User.objects.get(id=staff_id, role='staff')
    except User.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = UserSerializer(staff, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": True})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        # the previous code cascade deleted attendance, leaves, payslips.
        # Django models with on_delete=models.CASCADE handle this.
        staff.delete()
        return Response({"success": True})

@api_view(['PATCH'])
def admin_staff_status(request, staff_id):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        staff = User.objects.get(id=staff_id)
        staff.status = request.data.get('status')
        staff.save()
        return Response({"success": True})
    except User.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
def attendance_punch(request):
    mobile = request.data.get('mobile')
    try:
        user = User.objects.get(mobile=mobile)
        Attendance.objects.create(
            user=user,
            type=request.data.get('type'),
            lat=request.data.get('lat'),
            lng=request.data.get('lng'),
            photo=request.data.get('photo')
        )
        return Response({"success": True})
    except User.DoesNotExist:
        return Response({"detail": "User not found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def user_attendance(request, type, user_id):
    today = timezone.localtime().date()
    target_date = today if type == 'today' else today - timedelta(days=1)
    
    attendances = Attendance.objects.filter(
        user_id=user_id,
        timestamp__date=target_date
    ).order_by('-timestamp')
    serializer = AttendanceSerializer(attendances, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def admin_reports(request):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)

    staff_id = request.query_params.get('staffId', 'all')
    filter_type = request.query_params.get('filter', '30days')

    queryset = Attendance.objects.select_related('user').order_by('-timestamp')

    if staff_id != 'all':
        queryset = queryset.filter(user_id=staff_id)

    today = timezone.localtime().date()
    if filter_type == 'today':
        queryset = queryset.filter(timestamp__date=today)
    elif filter_type == 'month':
        start_of_month = today.replace(day=1)
        queryset = queryset.filter(timestamp__date__gte=start_of_month)
    else: # 30days
        queryset = queryset.filter(timestamp__date__gte=today - timedelta(days=30))

    data = []
    for a in queryset:
        data.append({
            "id": a.id,
            "type": a.type,
            "timestamp": a.timestamp,
            "lat": a.lat,
            "lng": a.lng,
            "photo": a.photo,
            "name": a.user.name,
            "mobile": a.user.mobile
        })
    return Response(data)

@api_view(['GET', 'POST'])
def user_leaves(request, user_id=None):
    if request.method == 'GET':
        leaves = Leave.objects.filter(user_id=user_id).order_by('-created_at')
        return Response(LeaveSerializer(leaves, many=True).data)
    
    elif request.method == 'POST':
        serializer = LeaveSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": True})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def admin_leaves(request):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    
    leaves = Leave.objects.select_related('user').order_by('-created_at')
    data = []
    for l in leaves:
        ld = LeaveSerializer(l).data
        ld['name'] = l.user.name
        ld['mobile'] = l.user.mobile
        data.append(ld)
    return Response(data)

@api_view(['PATCH'])
def admin_leaves_detail(request, leave_id):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    try:
        leave = Leave.objects.get(id=leave_id)
        leave.status = request.data.get('status')
        leave.save()
        return Response({"success": True})
    except Leave.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

@api_view(['GET', 'POST'])
def holidays_view(request):
    if request.method == 'GET':
        holidays = Holiday.objects.all().order_by('date')
        return Response(HolidaySerializer(holidays, many=True).data)
    
    elif request.method == 'POST':
        if not check_admin(request):
            return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
        serializer = HolidaySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": True})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def admin_holiday_detail(request, holiday_id):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    Holiday.objects.filter(id=holiday_id).delete()
    return Response({"success": True})

@api_view(['GET'])
def admin_summary(request):
    if not check_admin(request):
        return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
    
    all_staff = User.objects.filter(role='staff', status='active')
    today = timezone.localtime().date()
    
    present_today = Attendance.objects.filter(
        timestamp__date=today, type='IN'
    ).values_list('user_id', flat=True).distinct()
    
    on_leave_today = Leave.objects.filter(
        status='approved',
        start_date__lte=today,
        end_date__gte=today
    ).values_list('user_id', flat=True).distinct()

    present_ids = set(present_today)
    leave_ids = set(on_leave_today)

    staff_data = UserSerializer(all_staff, many=True).data

    present_list = [s for s in staff_data if s['id'] in present_ids]
    on_leave_list = [s for s in staff_data if s['id'] in leave_ids]
    absent_list = [s for s in staff_data if s['id'] not in present_ids and s['id'] not in leave_ids]

    return Response({
        "present": len(present_ids),
        "onLeave": len(leave_ids),
        "absent": len(staff_data) - len(present_ids) - len(leave_ids),
        "total": len(staff_data),
        "presentList": present_list,
        "onLeaveList": on_leave_list,
        "absentList": absent_list
    })

@api_view(['GET', 'POST'])
def payslips_view(request, user_id=None):
    if request.method == 'GET':
        if user_id:
            payslips = Payslip.objects.filter(user_id=user_id).order_by('-year', '-month')
            return Response(PayslipSerializer(payslips, many=True).data)
        return Response(status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'POST':
        if not check_admin(request):
            return Response({"detail": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)
        serializer = PayslipSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": True})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
