
import uuid

from django.db import models
from shortuuid.django_fields import ShortUUIDField
from django.utils.html import mark_safe
from userauths.models import User


STATUS_CHOICE=(
    ("process","Processing"),
    ("shipped","Shipped"),
    ("delivered","Delivered"),
)

STATUS=(
    ("draft","Draft"),
    ("rejected","Rejected"),
    ("in_review","In Review"),
    ("published","Published"),
)

RATING=(
    (1,"⭐"),
    (2,"⭐⭐"),
    (3,"⭐⭐⭐"),
    (4,"⭐⭐⭐⭐"),
    (5,"⭐⭐⭐⭐⭐"),
)

def user_directory_path(instance,filename):
    return 'user_{0}/{1}'.format(instance.user.id, filename)

class Category(models.Model):
    cid=ShortUUIDField(unique=True, length=10,max_length=20, prefix="cat", alphabet="abcdefgh12345")#cat43424
    title=models.CharField(max_length=100, default="shoes")
    image=models.ImageField(upload_to="category", default="category.jpg")
    
    class Meta:
        verbose_name_plural="Categories"
        
    def category_image(self):
        return mark_safe('<img src="%s" width="50" height="50">'%(self.image.url))
    
    def __str__(self):
        return self.title
    
class Tags(models.Model):
    pass
        
class Vendor(models.Model):
        vid=ShortUUIDField(unique=True, length=10,max_length=20, prefix="ven", alphabet="abcdefgh12345")#ven43424
        title=models.CharField(max_length=100, default="Nike")
        image=models.ImageField(upload_to="user_directory_path",default="vendor.jpeg")
        description=models.TextField(null=True, blank=True,default="i sell shoes")
        address=models.CharField(max_length=100, default="123 Main Street Alaska")
        contact=models.CharField(max_length=100, default="+123456789")
        chat_resp_time=models.CharField(max_length=100, default="100")
        shipping_on_time=models.CharField(max_length=100, default="100")
        authentic_rating=models.CharField(max_length=100, default="100")
        days_return=models.CharField(max_length=100,default="100")
        warranty_period=models.CharField(max_length=100,default="100")
        
        user=models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
        
    
        class Meta:
            verbose_name_plural="Vendors"
            
        def vendor_image(self):
            return mark_safe('<img src="%s" width="50" height="50">'%(self.image.url))
        
        def __str__(self):
            return self.title
            

class Product(models.Model):
    pid=ShortUUIDField(unique=True, length=10,max_length=20, alphabet="abcdefgh12345")#prd43424
    
    user=models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    category=models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="category")
    vendor=models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True)
    title=models.CharField(max_length=100, default="product name here")
    image=models.ImageField(upload_to="user_directory_path", default="product.jpg")
    description=models.TextField(null=True, blank=True, default="this is the product description")
    
    price=models.DecimalField(max_digits=10,decimal_places=2, default="1.99")
    old_price=models.DecimalField(max_digits=10,decimal_places=2, default="2.99")
    
    specifications=models.TextField(null=True, blank=True)
    #tags=models.ForeignKey(Tags,on_delete=models.SET_NULL,null=True)
    
    product_status=models.CharField(choices=STATUS,max_length=10, default="in_review")
    
    status=models.BooleanField(default=True)
    in_stock=models.BooleanField(default=True)
    featured=models.BooleanField(default=False)
    digital=models.BooleanField(default=False)
    
    sku=ShortUUIDField(unique=True, length=10, max_length=20, prefix="sku", alphabet="1234567890")
    date=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(null=True, blank=True)

    
    class Meta:
            verbose_name_plural="Products"
    """       
    def product_image(self):
        return mark_safe('<img src="%s" width="50" height="50">' % (self.image.url))
    """    
    def product_image(self):
        return mark_safe(f'<img src="{self.image.url}" width="50" height="50">')
    
    def __str__(self):
        return self.title
    
    def get_percentage(self):
        new_price=(self.price/self.old_price)*100
        return new_price
    
class ProductImages(models.Model):
    images=models.ImageField(upload_to="product-images", default="product.jpg")
    product=models.ForeignKey(Product, related_name="p_images", on_delete=models.SET_NULL,null=True)
    date=models.DateTimeField(auto_now_add=True)
        
    class Meta:
        verbose_name_plural="Product Images"
                


class CartOrder(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    price=models.DecimalField(max_digits=999999999,decimal_places=2, default="1.99")
    paid_status=models.BooleanField(default=False)
    order_date=models.DateTimeField(auto_now_add=True)
    product_status=models.CharField(choices=STATUS_CHOICE, max_length=30, default="processing" )
    
    class Meta:
        verbose_name_plural="Cart Order"



class CartOrderItems(models.Model):
    order=models.ForeignKey(CartOrder, on_delete=models.CASCADE)
    invoice_no=models.CharField(max_length=200)
    product_status=models.CharField(max_length=200 )
    item=models.CharField(max_length=200)
    image=models.CharField(max_length=200)
    qty=models.IntegerField(default=0)
    price=models.DecimalField(max_digits=999999999,decimal_places=2, default="1.99")
    total=models.DecimalField(max_digits=999999999,decimal_places=2, default="1.99")
    
    
    class Meta:
        verbose_name_plural="Cart Order Items"
    
    def order_image(self):
        return mark_safe('<img src="/media/%s" width="50" height="50">'%(self.image))
    
    
"""product review, wishlist, address"""


class ProductReview(models.Model):
    user=models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    product=models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    review=models.TextField()
    rating=models.IntegerField(choices=RATING, default=None)
    date=models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural="Product Review"
 
    def __str__(self):
        return self.product.title
    
    def get_rating(self):
        return self.rating
    
    
class Wishlist(models.Model):
    user=models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    product=models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    
    date=models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural="wishlist"
 
    def __str__(self):
        return self.product.title
    
class Address(models.Model):
    user=models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    address=models.CharField(max_length=100, null=True)
    status=models.BooleanField(default=False)
    
    class Meta:
        verbose_name_plural="Address"
        



class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.title} ({self.quantity})"
    
    

class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=100, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20)  
    date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural="Transaction"

    def __str__(self):
        return f"Transaction {self.invoice_number} for {self.user.username}"
    
    


class SneakerCleaningBooking(models.Model):
    CLEANING_SERVICES = [
        ('deep_cleaning', 'Deep Cleaning ($20)'),
        ('stain_removal', 'Stain Removal ($35)'),
        ('deodorizing', 'Deodorizing ($15)'),
        ('waterproofing', 'Waterproofing ($40)'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    cleaning_date = models.DateField()
    additional_notes = models.TextField(blank=True, null=True)
    service = models.CharField(max_length=50, choices=CLEANING_SERVICES, default='deep_cleaning')  # Default value
    
    class Meta:
        verbose_name_plural = "SneakerCleaning"

    def __str__(self):
        return f'{self.user.username} - {self.service} on {self.cleaning_date}'

class Sneaker(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    brand = models.CharField(max_length=50)
    size = models.CharField(max_length=10)
    condition = models.CharField(max_length=50)  
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='sneakers/')  
    posted_at = models.DateTimeField(auto_now_add=True)
    
    
    class Meta:
        verbose_name_plural="Sneakers"
        
    def sneaker_image(self):
        return mark_safe(f'<img src="{self.image.url}" width="50" height="50">')

    def __str__(self):
        return f"{self.name} by {self.brand}"
    
    
class Prtcs(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='products/')
    
    class Meta:
        verbose_name_plural="Added Sneakers"

    def __str__(self):
        return self.name
    


class CleaningTransaction(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    shoe_type = models.CharField(max_length=100)
    service = models.CharField(max_length=50)
    drop_off_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural="Cleaning Records"


    def __str__(self):
        return f"{self.name} - {self.shoe_type} ({self.service})"
    
    
    
