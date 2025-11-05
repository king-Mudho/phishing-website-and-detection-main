from django.contrib import admin
from django.urls import path , include
from .views import *

app_name = "management"

urlpatterns = [
    path('', login_view),
    path('recover-psswd/', resetpwd_view ),
    path('signup/', signup_view ),
    path('dashboard/', dashboard_view , name="dashboard"),
    path('messeges/', messeges_view),
    path('chat/', chat_view),
    path('notifications/', notifications_view),
    path('my-account/', my_account_view),
    path('users/', user_view),
    path('email/inbox/', email_inbox_view),
    path('email/read/', email_read_view),
    path('lock-screen/', lock_screen_view),
    path('settings/', settings_view),
    path('logout/', logout_view),
    
    path('check-mail/', check_mail_predict),
    
    path('email/archive/<int:email_id>/', mail_functions, name='archive_email'),
    path('email/delete/<int:email_id>/', mail_functions, name='delete_email'),
    path('email/read/<int:email_id>/', mail_functions, name='read_email'),
    path('email/snooze/<int:email_id>/', mail_functions, name='snooze_email')
]