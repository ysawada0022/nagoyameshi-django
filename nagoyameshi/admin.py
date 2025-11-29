from django.contrib import admin
from .models import Shop, Category, Review, Favorite, Profile, Reservation, Company, Terms
from django.utils.html import format_html

class ShopAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'image', 'category',)
    search_fields = ('name',)
    list_filter = ('category',)

    def image(self, obj):
        return format_html('<img src="{}" width="50" height="auto"/>', format(obj.img.url))

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'image')
    search_fields = ('name',)

    def image(self, obj):
        return format_html('<img src="{}" width="50" height="auto"/>', format(obj.img.url))

class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop', 'comment', 'stars')
    search_fields = ('user',)
    list_filter = ('stars',)

class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop')

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'username_kana', 'post_code', 'address', 'tel', 'birth_date', 'business',)
    list_filter = ('user_type',)

class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop', 'reserv_date', 'reserv_time', 'num_of_people')

class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name',)

admin.site.register(Shop, ShopAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Review, ReviewAdmin)
admin.site.register(Favorite, FavoriteAdmin)
admin.site.register(Profile, ProfileAdmin)
admin.site.register(Reservation, ReservationAdmin)
admin.site.register(Company, CompanyAdmin)
admin.site.register(Terms)
