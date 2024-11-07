from django.contrib import admin

from core.models import CleaningTransaction, Product,ProductImages,ProductReview,CartOrder,CartOrderItems,Category, Prtcs, Sneaker, SneakerCleaningBooking,  Transaction,Vendor,Wishlist,Address

class ProductImagesAdmin(admin.TabularInline):
    model=ProductImages

class ProductAdmin(admin.ModelAdmin):
    inlines=[ProductImagesAdmin]
    list_display=['user','title','product_image','price','category','vendor','featured','product_status','pid']
    
class CategoryAdmin(admin.ModelAdmin):
    list_display=['title','category_image']
    
class VendorAdmin(admin.ModelAdmin):
    
    list_display=['title','vendor_image']

class CartOrderAdmin(admin.ModelAdmin):
    
    list_display=['user','price','paid_status','order_date','product_status']
 
class CartOrderItemsAdmin(admin.ModelAdmin):
    
    list_display=['order','invoice_no','item','image','qty','price','total']
       
class ProductReviewAdmin(admin.ModelAdmin):
    
    list_display=['user','product','review','rating']

class WishlistAdmin(admin.ModelAdmin):
    list_display=['user', 'product', 'date']

class AddressAdmin(admin.ModelAdmin):
    list_display=['user','address','status']


class TransactionAdmin(admin.ModelAdmin):
    list_display=['user','invoice_number','status']

class SneakerCleaningBookingAdmin(admin.ModelAdmin):
    list_display=['user','cleaning_date','additional_notes']
    
    

class SneakerAdmin(admin.ModelAdmin):
    list_display=['user','brand', 'size','condition', 'price','image']
    
class PrtcsAdmin(admin.ModelAdmin):
    list_display=['name','price', 'description','image']
    
class CleaningTransactionsAdmin(admin.ModelAdmin):
    list_display=['name','email', 'shoe_type', 'service','drop_off_date']
    


admin.site.register(Product,ProductAdmin)
#admin.site.register(ProductImages,ProductImagesAdmin)
admin.site.register(ProductReview,ProductReviewAdmin)
admin.site.register(Category,CategoryAdmin)
admin.site.register(CartOrder,CartOrderAdmin)
admin.site.register(CartOrderItems,CartOrderItemsAdmin)
admin.site.register(Vendor,VendorAdmin)
admin.site.register(Wishlist,WishlistAdmin)
admin.site.register(Address,AddressAdmin)
admin.site.register(SneakerCleaningBooking, SneakerCleaningBookingAdmin)
admin.site.register(Transaction,TransactionAdmin )
admin.site.register(Sneaker, SneakerAdmin)
admin.site.register(Prtcs, PrtcsAdmin)
admin.site.register(CleaningTransaction, CleaningTransactionsAdmin)


    