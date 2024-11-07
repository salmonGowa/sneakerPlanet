from django.shortcuts import render,redirect
from userauths.models import User
from userauths.forms import UserRegisterForm
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.conf import settings

#User=settings.AUTH_USER_MODEL
# Registration view
def register_views(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('userauths:sign-in')  # Redirect to login or another page on success
    else:
        form = UserRegisterForm()
    
    return render(request, 'userauths/sign-up.html', {'form': form})
#login view
    """
    
    """





def login_view(request):
    if request.user.is_authenticated:
        messages.warning(request,f"you are already logged in")
        return redirect("core:index")
    
    if request.method=="POST":
        email=request.POST.get('email')
        password=request.POST.get("password")
        
        try:
            user=User.objects.get(email=email)
            
            user=authenticate(request,email=email, password=password)
        
            if user is not None:
                login(request, user)
                messages.success(request,"Login successfull")
                
                return redirect("core:index")
            else:
                messages.warning(request,"User does not exists create an account")
        except:
            messages.warning(request, f"User with{email} does not exists!")
            
        
    context={
        
    }
            
    return render(request, "userauths/sign-in.html", context)


def logout_view(request):
    logout(request)
    messages.success(request,"logout successfull")
    return redirect("userauths:sign-in")