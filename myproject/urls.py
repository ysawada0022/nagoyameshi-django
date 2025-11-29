from django.contrib import admin
from django.urls import path, include
from nagoyameshi import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.TopView.as_view(), name="top"),
    path('company/', views.CompanyView.as_view(), name="company"),
    path('terms/', views.TermsView.as_view(), name="terms"),
    path('restaurants/', views.ShopListView.as_view(), name="restaurants"),
    path('restaurants/<int:pk>/', views.ShopDetailView.as_view(), name="detail"),
    path('restaurants/<int:pk>/reservations/create/', views.ShopReservCreateView.as_view(), name="reservations_create"),
    path('restaurants/<int:pk>/reviews/', views.ShopReviewView.as_view(), name="reviews"),
    path('restaurants/<int:pk>/reviews/create/', views.ShopReviewCreatewView.as_view(), name="reviews_create"),
    path('restaurants/<int:pk>/reviews/save/', views.reviews_save, name="reviews_save"),
    path('add_favorite/<int:pk>/', views.add_favorite, name="add_favorite"),
    path('delete_favorite/<int:pk>/', views.delete_favorite, name="delete_favorite"),
    path('favorites/', views.FavoritesView.as_view(), name="favorites"),
    path('accounts/', include('allauth.urls')),
    path('user/', views.ProfileDetailView.as_view(), name="profile"),
    path('user/edit/', views.ProfileEditView.as_view(), name="edit_profile"),
    path('save_profile/', views.save_profile, name="save_profile"),
    path('subscription/cancel/', views.SubscriptionCancelView.as_view(), name="subscription_cancel"),
    path('subscription_cancel_save/', views.subscription_cancel_save, name="subscription_cancel_save"),
    path('subscription/', views.SubscriptionView.as_view(), name="subscription"),
    path('subscription_save/', views.subscription_save, name="subscription_save"),
    path('reservations/', views.ShopReservView.as_view(), name="reservations"),
    path('reservation_save/<int:pk>/', views.reservation_save, name="reservation_save"),
    path('reservation_delete/<int:pk>/', views.reservation_delete, name="reservation_delete"),
    path('subscription/config/', views.stripe_config),
    path('subscription/create-checkout-session/', views.create_checkout_session),
    path('subscription/success/', views.success),
    path('subscription/cancel/', views.cancel),
    path('subscription/payment/', views.SubscriptionPaymentView.as_view(), name="subscription_payment"),
    path('subscription/payment_save/', views.subscription_payment_save, name="subscription_payment_save"),
    path('dashboard/', views.DashboardView.as_view(), name="dashboard"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)