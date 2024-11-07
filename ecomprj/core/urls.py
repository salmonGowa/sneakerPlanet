
from django.urls import path, include
from core import views

app_name="core"


urlpatterns = [
    path("",views.index, name="index"),
    path("category/", views.category_list_view,name="category-list"),
    path("product/", views.shop_view,name="product-list"),
    path("contact/", views.contact, name="contact"),
    path("about/",views.about, name="about"),
    path("product-detail/<pid>/", views.product_view, name="productview"),
    
    #path("checkout/", views.checkout, name="checkout"),
    path('add-to-cart/', views.add_to_cart, name='add-to-cart'),
    path("sneakerbase/",views.sneakerbase,name="sneakerbase"),
    path("cart/",views.cart_view,name="cart"),
    #path('remove-from-cart/', views.remove_from_cart, name='remove_from_cart'),
    path('paypal/', include('paypal.standard.ipn.urls')),
    path('payment-completed/',views.payment_complete_view,name="payment-completed"),
    path('payment-failed/',views.payment_failed_view,name="payment-failed"),
    path('transactions/', views.transaction_history, name='transactions'),
    path('book-sneaker-cleaning/', views.book_sneaker_cleaning, name='book-sneaker-cleaning'),
    path('post-sneaker/', views.post_sneaker, name='post-sneaker'),
    path("list",views.my_sneakers,name="list"),
    #path('success/', views.success_page, name='success'),
    
    #path("api/create_checkout_session/<oid>", views.create_checkout_session, name="create_checkout_session" ),
    #path('cleaning-request/', views.cleaning_request, name='cleaning-request'),
    #path('cleaning-history/', views.cleaning_history, name='cleaning-history'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove-from-cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('create-checkout-session/', views.create_checkout_session, name='create_checkout-session'),
    path('success/', views.success_view, name='success'),
    path('cancel/', views.cancel_view, name='cancel'),
    
    path('cleaning-payment-success/', views.cleaning_payment_success, name='cleaning-payment-success'),
    path('cleaning-payment-failed/', views.cleaning_payment_failed, name='cleaning-payment-failed'),
    path('add-product/', views.add_product_view, name='add-product'),
    path('products/', views.product_list_view, name='product-list'),
    





    
]
