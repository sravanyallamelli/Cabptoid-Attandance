from django.contrib import admin
from .models import User, Attendance, Leave, Holiday, Payslip

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('name', 'mobile', 'role', 'status')
    search_fields = ('name', 'mobile')
    list_filter = ('role', 'status')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'timestamp')
    list_filter = ('type', 'timestamp')

@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'start_date', 'end_date', 'status')
    list_filter = ('status', 'type')

@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('name', 'date', 'type')

@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display = ('user', 'month', 'year')
