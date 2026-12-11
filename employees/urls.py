from django.urls import path

from employees import views

urlpatterns = [
    path("csrf/", views.csrf_cookie, name="csrf-cookie"),
    path("session/login/", views.SessionLoginView.as_view(), name="session-login"),
    path("session/logout/", views.SessionLogoutView.as_view(), name="session-logout"),
    path("employees/", views.EmployeeListView.as_view(), name="employee-list"),
    path("employees/<int:employee_id>/", views.EmployeeDetailView.as_view(), name="employee-detail"),
    path("employees/<int:employee_id>/reveal/", views.EmployeeRevealView.as_view(), name="employee-reveal"),
]

# Next.js can normalize trailing slashes before proxying; accept both forms.
urlpatterns += [
    path('csrf', views.csrf_cookie),
    path('session/login', views.SessionLoginView.as_view()),
    path('session/logout', views.SessionLogoutView.as_view()),
    path('employees', views.EmployeeListView.as_view()),
    path('employees/<int:employee_id>', views.EmployeeDetailView.as_view()),
    path('employees/<int:employee_id>/reveal', views.EmployeeRevealView.as_view()),
]
