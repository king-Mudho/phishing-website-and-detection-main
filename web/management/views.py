from django.shortcuts import render, redirect ,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.hashers import make_password
from .models import *
from .forms import CustomUserCreationForm
from django.core.mail import send_mail
from django.http import HttpResponse
from django.contrib import messages
import re
import nltk
import joblib
import requests
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer
from sklearn.feature_extraction.text import CountVectorizer
from django.views.decorators.csrf import csrf_exempt
from pathlib import Path
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

def landing_view(request):
    return render(request, 'index.html')


def login_view(request):
    error_message = None  # Initialize error message variable
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        print(user)
        if user is not None:
            login(request, user)
            request.session['management'] = username
            return HttpResponseRedirect(reverse('management:dashboard'))
        else:
            error_message = "Incorrect username or password. Please try again."

    return render(request, 'auth/login.html', {'error_message': error_message})


def signup_view(request):
    return render(request, 'auth/.signuiphtml')


def resetpwd_view(request):
    if request.method == 'POST':
        pass
    else:
        return render(request, 'auth/recoverpw.html')


@login_required()
def dashboard_view(request):
    all_users_count = User.objects.all().count()
    spam_emails= Message.objects.filter(is_spam = True)
    spam_emails_count = spam_emails.count()
    all_emails_count = Message.objects.all().count()
    all_email_achieved = Message.objects.filter(is_archived=True).count()
    all_email_conversations = all_emails_count * 2 +7
    return render(request, 'dashboard.html',{
        'all_users_count' :all_users_count,
        'spam_emails_count' :spam_emails_count,
        'all_emails_count' :all_emails_count,
        'all_email_conversations' :all_email_conversations ,
        'all_email_achieved' :all_email_achieved ,
        'spam_emails' :spam_emails ,
    })


@login_required()
def messeges_view(request):
    return render(request, 'mail/messeges.html')


@login_required()
def chat_view(request):
    return render(request, 'mail/chat.html')


@login_required()
def notifications_view(request):
    return render(request, 'index.html')


@login_required()
def my_account_view(request):
    return render(request, 'dashboard.html')


@login_required()
def settings_view(request):
    return render(request, 'auth/settings.html')


@login_required()
def lock_screen_view(request):
    error_message = None  # Initialize error message variable
    if request.method == 'POST':
        email = request.user.username
        password = request.POST.get('password', '')
        user = authenticate(request, username=email, password=password)
        print(user)
        if user is not None:
            login(request, user)
            request.session['management'] = email
            return HttpResponseRedirect(reverse('management:dashboard'))
        else:
            error_message = "Incorrect password. Please try again."

    return render(request, 'auth/lock-screen.html', {'error_message': error_message})


@login_required()
def my_account_view(request):
    return render(request, 'auth/accounts.html')


@login_required
def user_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User added successfully.')
            return redirect('/users/')
    else:
        form = CustomUserCreationForm()

    users = User.objects.all()
    return render(request, 'auth/users.html', {'users': users, 'form': form})

def check_if_email_spam(msg):
    if "https" in msg :
        try :
            url = extract_url(msg)[0]
            requests.get(url)
            prediction = False
        except Exception as e : 
            prediction= True
    elif ("http" in msg and "https" not  in msg)  :
        prediction = True
    else :
        # prediction = predict_email(msg)
        prediction = False
    return prediction
    
@login_required()
def email_inbox_view(request):
    if request.method == 'POST':
        subject = request.POST.get('subject', 'Default Subject')
        message = request.POST.get('message', 'Default Message')
        to = request.POST.get('to', '')

        # try :
        #     send_mail(
        #         subject,
        #         message,
        #         'phishing@smarteduconnect.co.zw',
        #         [to],
        #         fail_silently=False,
        #     )
        # except Exception as e :
        #     pass
        
        is_spam = check_if_email_spam(message)

        # Create and save the message
        message = Message.objects.create(
            subject=subject,
            message=message,
            sender=request.user,
            is_spam = is_spam,
            receiver=User.objects.get(email=to),
            status='sent'
        )
    users = User.objects.exclude(email=request.user.email)
    all_messeges = Message.objects.filter(receiver=request.user)
    sent_messages = Message.objects.filter(sender=request.user)
    starred_messeges = Message.objects.filter(is_stared=True,is_deleted = False)
    snoozed_messeges = Message.objects.filter(is_snoozed=True,is_deleted = False)
    draft_messages = Message.objects.filter(is_draft=True,is_deleted = False)
    spam_messages = Message.objects.filter(is_spam=True,is_deleted = False ,receiver=request.user)
    deleted_messages = Message.objects.filter(is_deleted = True)
    received_messeges = Message.objects.filter(
        receiver=request.user)  # alll uerser messegs
    return render(request, 'mail/inbox.html', {'received_messeges': received_messeges, 'all_messeges': all_messeges, "users": users,
                                               "starred_messeges" :starred_messeges , "snoozed_messeges":snoozed_messeges , 
                                               "sent_messages" : sent_messages , "draft_messages" :draft_messages ,
                                               "spam_messages":spam_messages,"deleted_messages":deleted_messages})


@login_required()
def email_read_view(request):
    return render(request, 'mail/read.html')


def logout_view(request):
    logout(request)
    return render(request, 'auth/login.html', {'error_message': "Loggid out successfully "})

def extract_url(text):
    # Regex pattern to match URLs
    url_pattern = re.compile(r'https?://[^\s]+')
    # Find all URLs in the given text
    urls = re.findall(url_pattern, text)
    return urls



@csrf_exempt
def check_mail_predict(request):
    new_email = request.POST.get("message","None").lower()
    if "https" in new_email :
        try :
            url = extract_url(new_email)[0]
            requests.get(url)
            prediction = 0
        except Exception as e : 
            prediction=1
    elif ("http" in new_email and "https" not  in new_email)  :
        prediction = 1
    else :
        # prediction = predict_email(new_email)
        prediction = 0
    return HttpResponse(prediction, status=200)


# Function to preprocess the email text
def preprocess_email(email_text,stop_words):
    ps = PorterStemmer()
    email = re.sub('[^a-zA-Z]', ' ', email_text)
    email = email.lower()
    email = email.split()
    email = [ps.stem(word) for word in email if word not in stop_words]
    email = ' '.join(email)
    return email

# Function to make a prediction on a new email string
def predict_email(email_text):
        # Load the model and the CountVectorizer
    classifier = joblib.load(str(BASE_DIR) + '/management/gaussian_nb_model.pkl')
    cv = joblib.load(str(BASE_DIR)  + '/management/count_vectorizer.pkl')  # Make sure to save and load the CountVectorizer too

    # Ensure NLTK stopwords are downloaded
    nltk.download('stopwords')
    stop_words = set(stopwords.words('english'))

    # Preprocess the input email text
    preprocessed_email = preprocess_email(email_text ,stop_words)
    
    # Transform the email using the CountVectorizer
    email_vector = cv.transform([preprocessed_email]).toarray()
    
    # Make prediction
    prediction = classifier.predict(email_vector)
    
    # Return the prediction result
    print(prediction)
    if prediction[0] == "Phishing Email":
        return True
    else :
        return False




def mail_functions(request, email_id):
    """
    Handles email actions based on the provided action parameter.

    Args:
        request: The incoming HTTP request object.
        email_id: The ID of the email to be acted upon.
        action: The specific action to be performed (archive, delete, read, snooze).

    Returns:
        A Django HttpResponse object depending on the action.
    """
    email = get_object_or_404(Message, pk=email_id)  # Fetch the email object
    action = request.path_info.split('/')[2]
    if action == 'archive':
        # Archive logic for the email (e.g., update a field in the Email model)
        email.is_archived = not email.is_archived
        email.save()
    elif action == 'delete':
        # Delete logic for the email (e.g., delete the email object)
        email.is_deleted = not email.is_deleted
        email.save()
    elif action == 'read':
        # Mark the email as read (e.g., update a field in the Email model)
        email.is_read = not email.is_read
        email.save()
    elif action == 'snooze':
        email.is_snoozed = not email.is_snoozed 
        email.save()
        pass  # Placeholder for snooze logic
    return redirect('/email/inbox/')  # Redirect to inbox after the action
