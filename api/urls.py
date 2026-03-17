from django.urls import path
from . import views

urlpatterns = [
    path('login', views.login_view),
    path('admin/staff', views.admin_staff),
    path('admin/staff/<int:staff_id>', views.admin_staff_detail),
    path('admin/staff/<int:staff_id>/status', views.admin_staff_status),
    
    path('attendance', views.attendance_punch),
    path('attendance/<str:type>/<int:user_id>', views.user_attendance),
    path('admin/reports', views.admin_reports),
    
    path('leaves', views.user_leaves),          # POST /api/leaves
    path('leaves/<int:user_id>', views.user_leaves), # GET /api/leaves/{user_id}
    path('admin/leaves', views.admin_leaves),
    path('admin/leaves/<int:leave_id>', views.admin_leaves_detail),
    
    path('holidays', views.holidays_view),      # GET /api/holidays, also wait no, POST is /api/admin/holidays
    path('admin/holidays', views.holidays_view), # POST /api/admin/holidays
    path('admin/holidays/<int:holiday_id>', views.admin_holiday_detail),
    
    path('admin/summary', views.admin_summary),
    
    path('payslips/<int:user_id>', views.payslips_view), # GET
    path('admin/payslips', views.payslips_view), # POST
]
