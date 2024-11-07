from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from core.models import Cart, CleaningTransaction, Prtcs, Product,ProductImages,ProductReview,CartOrder,CartOrderItems,Category, Sneaker,Vendor,Wishlist,Address,Transaction
from django.core.mail import send_mail
from django.http import JsonResponse
from django.urls import reverse
from requests import session
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from paypal.standard.forms import PayPalPaymentsForm
from django.utils.crypto import get_random_string
from userauths.forms import ProductForm, SneakerCleaningForm, SneakerForm 
import stripe
from django.views import View
from django.utils import timezone
from django.http import HttpResponse
from io import BytesIO
from xhtml2pdf import pisa



def index(request):
    products=Product.objects.filter(product_status="published", featured=True)
    
    context={
        "products":products
    }
    
    return render(request,"core/index.html", context)

@login_required
def product_list_view(request):
    products=Product.objects.filter(in_stock=True)
    
    context={
        "products":products
    }
    
    return render(request,"core/product-list.html", context)


def category_list_view(request):
    categories=Category.objects.all()
    
    context={
        "categories":categories
    }
    
    return render(request,"core/category-list.html", context)


def contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")
        
        
        full_message = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"
        
        
        send_mail(
            subject,                  
            full_message,             
            email,                    
            ['sneakerscene2@gmail.com'], 
            fail_silently=False,       
        )
        
        return render(request, "core/contact.html", {'name': name, 'success': True})
    else:
        return render(request, "core/contact.html", {})
    

def about(request):
    return render(request,"core/about.html")



@login_required
def product_view(request, pid):
    try:
        # Fetch the product by its PID and ensure it's still in stock
        product = Product.objects.get(pid=pid, in_stock=True)
        
        # Get product images
        p_image = product.p_images.all()
        
        context = {
            "p": product,
            "p_image": p_image,
        }

        return render(request, "core/product-detail.html", context)

    except Product.DoesNotExist:
        # Handle case where the product is out of stock or doesn't exist
        messages.error(request, "The product you are looking for is no longer available.")
        return redirect('core:product-list')  








@login_required

def add_to_cart(request):
    item_id = request.POST.get('id')
    quantity = request.POST.get('qty', 1) 


    product = Product.objects.get(id=item_id)
    
    
    cart_item, created = Cart.objects.get_or_create(product=product, user=request.user)
    cart_item.quantity += int(quantity)
    cart_item.save()

   
    total_items = Cart.objects.filter(user=request.user).count()

    return JsonResponse({'total_items': total_items})





def sneakerbase(request):
    return render(request, "core/sneakerbase.html")





@login_required
def cart_view(request):
    
    cart_items = Cart.objects.filter(user=request.user)  
   
    cart = {}
    for item in cart_items:
        cart[item.product.id] = {
            'title': item.product.title,
            'price': item.product.price,
            'quantity': item.quantity,
            
        }

    context = {
        'cart': cart
    }

    return render(request, 'core/cart.html', context)




@login_required

def remove_from_cart(request, product_id):
    
    try:
        cart_item = Cart.objects.get(user=request.user, product__id=product_id)
        cart_item.delete()
        return redirect('core:cart')  
    except Cart.DoesNotExist:
        return redirect('core:cart')  





stripe.api_key = settings.STRIPE_TEST_SECRET_KEY

@login_required
def checkout_view(request):
    cart_items = Cart.objects.filter(user=request.user)  
    if not cart_items:
        return redirect('core:cart')  

    cart_total_amount = sum(item.product.price * item.quantity for item in cart_items)
    
    # Create a Stripe Checkout session
    checkout_session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": item.product.title,
                        #"images": [item.product.image.url] if item.product.image else [],
                    },
                    "unit_amount": int(item.product.price * 100),  
                },
                "quantity": item.quantity,
            } for item in cart_items
        ],
        mode="payment",
        #success_url=request.build_absolute_uri('/success/'),
        #cancel_url=request.build_absolute_uri('cancel'),
        
        success_url=request.build_absolute_uri(reverse("core:payment-completed")) + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=request.build_absolute_uri(reverse("core:payment-failed"))
    )

    return render(request, 'core/checkout.html', {
        'checkout_session_id': checkout_session.id,
        'stripe_public_key': settings.STRIPE_TEST_PUBLISHABLE_KEY,
    })


@csrf_exempt
def create_checkout_session(request):
    if request.method == 'POST':
        cart_items = Cart.objects.filter(user=request.user)  # Get user's cart items
        cart_total_amount = sum(item.product.price * item.quantity for item in cart_items)

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": item.product.title,
                            #"images": [item.product.image.url] if item.product.image else [],
                        },
                        "unit_amount": int(item.product.price * 100),
                    },
                    "quantity": item.quantity,
                } for item in cart_items
            ],
            mode="payment",
            #success_url=request.build_absolute_uri((reverse("core:success")),
            #cancel_url=request.build_absolute_uri((reverse("core:cancel"))),
            
            success_url=request.build_absolute_uri(reverse("core:payment-completed")) + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=request.build_absolute_uri(reverse("core:payment-failed"))
        )

        return JsonResponse({'id': checkout_session.id})



@login_required
def payment_complete_view(request):
    session_id = request.GET.get('session_id')
    checkout_session = stripe.checkout.Session.retrieve(session_id)
    customer_details = checkout_session.customer_details
    cart_items = Cart.objects.filter(user=request.user)
    cart_total = sum(item.product.price * item.quantity for item in cart_items)

    # Generate an invoice ID for the transaction
    invoice_id = f"INV-{session_id[:8].upper()}"

    # Mark products as out of stock
    for item in cart_items:
        product = item.product
        product.in_stock = False  
        product.save()

   
    cart_items.delete()

    context = {
        'customer_name': customer_details.name,
        'customer_email': customer_details.email,
        'invoice_id': invoice_id,
        'payment_date': checkout_session.created,
        'cart_items': cart_items,
        'cart_total': cart_total / 100, 
    }

    return render(request, 'core/payment-complete.html', context)




def payment_failed_view(request):
    return render(request, 'core/payment-failed.html')


def success_view(request):
    return render(request, 'core/success.html')  

def cancel_view(request):
    return render(request, 'core/cancel.html') 



@login_required
def transaction_history(request):
    
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    
    
    context = {
        'transactions': transactions,
    }
    return render(request, 'core/transaction.html', context)



@login_required
def book_sneaker_cleaning(request):
    if request.method == 'POST':
        form = SneakerCleaningForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user  
            booking.save()

            
            service_prices = {
                "deep_cleaning": 2000,  # $20
                "stain_removal": 3500,  # $35
                "deodorizing": 1500,    # $15
                "waterproofing": 4000   # $40
            }

            
            service = booking.service 
            price = service_prices.get(service)

            
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': f'Sneaker Cleaning - {service.replace("_", " ").title()}',
                        },
                        'unit_amount': price,
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=request.build_absolute_uri(reverse('core:cleaning-payment-success')) + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=request.build_absolute_uri(reverse('core:cleaning-payment-failed')),
            )

            # Return JSON response containing the session ID for Stripe Checkout
            return JsonResponse({
                'id': checkout_session.id,
            })

    else:
        form = SneakerCleaningForm()

    context = {
        'form': form,
        'stripe_public_key': settings.STRIPE_TEST_PUBLISHABLE_KEY  # Add Stripe public key to context
    }
    return render(request, 'core/cleaning.html', context)




stripe.api_key = settings.STRIPE_TEST_SECRET_KEY

@login_required
def cleaning_payment_success(request):
    
    session_id = request.GET.get('session_id')

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        payment_intent = stripe.PaymentIntent.retrieve(session.payment_intent)

       
        total_amount = session.amount_total / 100  
        currency = session.currency
        service = session.metadata.get('service', 'Cleaning')  
        email = session.customer_email  
        current_date = timezone.now().strftime('%B %d, %Y') 

        context = {
            'total_amount': total_amount,
            'currency': currency,
            'service': service,
            'email': email,
            'session_id': session_id,  
            'current_date': current_date,  
        }

        return render(request, 'core/cleaning_payment_success.html', context)
    
    except stripe.error.StripeError as e:
        # Handle any Stripe errors
        context = {
            'error': str(e),
        }
        return render(request, 'core/payment_error.html', context)
# view for failed payment
def cleaning_payment_failed(request):
    return render(request, 'core/cleaning_payment_failed.html')




@login_required
def post_sneaker(request):
    if request.method == 'POST':
        form = SneakerForm(request.POST, request.FILES)
        if form.is_valid():
            sneaker = form.save(commit=False)
            sneaker.user = request.user
            sneaker.save()
            return redirect('core:success')  
    else:
        form = SneakerForm()
    return render(request, 'core/post_sneaker.html', {'form': form})

def success_page(request):
    return render(request, 'core/success.html')


@login_required
def my_sneakers(request):
    sneakers = Sneaker.objects.filter(user=request.user)
    return render(request, 'core/listing.html', {'sneakers': sneakers})


    

@login_required
def shop_view(request):
   
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('core:product-list')  
    else:
        form = ProductForm()

    
    products = Product.objects.filter(status=True, in_stock=True)

    return render(request, 'core/product-list.html', {'form': form, 'products': products})



 


@login_required
def add_product_view(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.user = request.user  
            product.save()
            return redirect('core:product-list')
    else:
        form = ProductForm()

    context = {
        'form': form,  
    }
    return render(request, 'core/add_product.html', context)
