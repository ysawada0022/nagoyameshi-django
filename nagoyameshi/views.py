import datetime
import calendar
from datetime import date
import operator
from typing import Any, Dict
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, TemplateView, DetailView, FormView
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Avg, Q, Count
from django.views.decorators.http import require_POST
from django.http import HttpResponseBadRequest
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.http.response import JsonResponse
import stripe
from .forms import DatePickForm
from .models import Shop, Category, Favorite, Profile, Reservation, Company, Review, Terms

class TopView(View):

    def get(self, request, *args, **kwargs):

        shops = Shop.objects.all()
        all_categories = Category.objects.all()

        # high score shops
        good_shops = sorted(shops, key=operator.methodcaller('stars_average'), reverse=True)[0:5]

        # category
        sorted_categories = sorted(all_categories, key=operator.methodcaller('total'), reverse=True)
        categories = sorted_categories[0:3]
        categories2 = sorted_categories[3:]

        # new shops
        new_shops = Shop.objects.order_by('-created_at')[0:5]

        return render(request, 'top.html', {
            'good_shops': good_shops, 'categories': categories, 'categories2': categories2, 'new_shops': new_shops
            })

class CompanyView(TemplateView):
    template_name = "company.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['company'] = Company.objects.order_by('id').first()

        return context

class TermsView(TemplateView):
    template_name = "terms.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['terms'] = Terms.objects.order_by('id').first()

        return context

class ShopListView(ListView):
    model = Shop
    ordering = 'created_at'
    template_name = 'restaurants.html'

    def get_context_data_keyword_search(self, context):
        # キーワード検索
        keyword = self.request.GET.get('keyword')
        if keyword is not None and not '':
            query = Q()
            words = keyword.replace('　', ' ').split(' ')
            for word in words:
                if word == " ":
                    continue
            
                query &= Q(category__name__contains=word) | Q(detail__contains=word) | Q(name__contains=word) | Q(address__contains=word)
            
            context['shops'] = Shop.objects.filter(query)

    def get_context_data_category_search(self, context):
        # カテゴリ検索
        context['categories'] = Category.objects.all()
        category_id = self.request.GET.get('category_id')
        if category_id is not None and not '':
            context['category_id'] = int(category_id)
            context['shops'] = Shop.objects.filter(Q(category__id=category_id) | Q(category2__id=category_id) | Q(category3__id=category_id))

    def get_context_data_price_search(self, context):
        # 料金検索
        context['prices'] = range(500, 10001, 500)
        price = self.request.GET.get('price')
        if price is not None and not '':
            context['sprice'] = price
            context['shops'] = Shop.objects.filter(budget_min__lte=context['sprice'] , budget_max__gte=context['sprice'])

    def get_context_data_sort_order(self, context):
        # 表示順
        context['sort_order'] = { 'created_at desc':'掲載日が新しい順', 'price asc':'価格が安い順', 'rating desc':'評価が高い順', 'popular desc':'予約数が多い順', }
        select_sort = self.request.GET.get('select_sort')
        if select_sort is not None and not '':
            context['selected_sort'] = select_sort

            if select_sort == 'created_at desc':
                context['shops'] = context['shops'].order_by('-created_at')
            elif select_sort == 'price asc':
                context['shops'] = context['shops'].order_by('budget_min')
            elif select_sort == 'rating desc':
                context['shops'] = context['shops'].annotate(average_stars = Avg('reviews__stars')).order_by('-average_stars')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # 店舗
        context['shops'] = Shop.objects.all()

        # キーワード検索
        self.get_context_data_keyword_search(context)

        # カテゴリ検索
        self.get_context_data_category_search(context)

        # 料金検索
        self.get_context_data_price_search(context)

        # 表示順
        self.get_context_data_sort_order(context)
        
        return context

class ShopDetailView(DetailView):
    model = Shop
    template_name = "detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_obj = self.request.user
        shop = get_object_or_404(Shop, pk=self.kwargs['pk'])
        if user_obj.is_authenticated:
            context['favorites'] = Favorite.objects.filter(user=self.request.user, shop=shop).count()
        else:
            context['favorites'] = 0

        return context

class ShopReservCreateView(LoginRequiredMixin, FormView):
    form_class = DatePickForm
    template_name = "reservations_create.html"

    def get_context_data_times(self, context):
        open_to_str = context['shop'].open_to.strftime('%H:%M')
        cnt = 0
        times = []

        while True:
            dt = datetime.datetime.combine(datetime.date.today(), context['shop'].open_from) + datetime.timedelta(hours=cnt)
            times.append(dt.strftime('%H:%M'))
            cnt += 1
            if dt.strftime('%H:%M') == open_to_str:
                break

        context['times'] = times

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['shop'] = get_object_or_404(Shop, pk=self.kwargs['pk'])

        # 時間の選択肢
        self.get_context_data_times(context)

        context['seats'] = range(1, context['shop'].sheet_no+1)

        return context

    def get(self, request, *args, **kwargs):
        if self.request.user.profile.user_type == 'free':
            messages.info(request, 'この機能を利用するには有料プランへの登録が必要です')
            return redirect('subscription')
        return super().get(request, *args, **kwargs)

class ShopReviewView(LoginRequiredMixin, DetailView):
    model = Shop
    template_name = "reviews.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reviews'] = self.object.reviews.order_by('-created_at')

        return context

class ShopReviewCreatewView(LoginRequiredMixin, DetailView):
    model = Shop
    template_name = "reviews_create.html"

@login_required
def add_favorite(request, pk):
    if request.method == 'POST':
        shop = get_object_or_404(Shop, pk=pk)
        favorite, created = Favorite.objects.get_or_create(user=request.user, shop=shop)
        messages.info(request, 'お気に入り登録しました')
        if not created:
            return HttpResponseBadRequest()

    return redirect('detail', pk=pk)

@login_required
def delete_favorite(request, pk):
    if request.method == 'POST':
        shop = get_object_or_404(Shop, pk=pk)
        Favorite.objects.filter(user=request.user, shop=shop).delete()
        messages.info(request, 'お気に入りを解除しました')

    if request.POST['page'] == 'favorites':
        return redirect('favorites')
    else:
        return redirect('detail', pk=pk)

class FavoritesView(LoginRequiredMixin, TemplateView):
    template_name = "favorites.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['favorites'] = Favorite.objects.filter(user=self.request.user)

        return context

class ProfileDetailView(LoginRequiredMixin, TemplateView):
    template_name = "profile_detail.html"

class ProfileEditView(LoginRequiredMixin, TemplateView):
    template_name = "profile_edit.html"

@require_POST
@login_required
def save_profile(request):
    user = get_object_or_404(User, id=request.user.id)
    user.username = request.POST['name']
    user.profile.username_kana = request.POST['kana']
    user.profile.post_code = request.POST['post_code']
    user.profile.address = request.POST['address']
    user.profile.tel = request.POST['tel']
    user.profile.birth_date = request.POST['birth_date']
    if user.profile.birth_date == "":
        user.profile.birth_date = None
    user.profile.business = request.POST['business']
    user.email = request.POST['email']
    user.save()
    messages.info(request, '会員情報を更新しました')

    return redirect('profile')

class SubscriptionCancelView(LoginRequiredMixin, TemplateView):
    template_name = "subscription_cancel.html"

@require_POST
@login_required
def subscription_cancel_save(request):
    user = get_object_or_404(User, id=request.user.id)

    stripe.api_key = settings.STRIPE_SECRET_KEY
    stripe.Subscription.delete(user.profile.stripe_subscription_id)

    user.profile.user_type = 'free'
    user.profile.stripe_customer_id = ''
    user.profile.stripe_subscription_id = ''
    user.save()

    messages.info(request, '有料プランを解約しました')

    return redirect('top')

class SubscriptionView(LoginRequiredMixin, TemplateView):
    template_name = "subscription.html"

@require_POST
@login_required
def subscription_save(request):
    profile = get_object_or_404(Profile, user=request.user)
    profile.user_type = 'payed'
    profile.card_name = request.POST['card_name']
    profile.card_no = request.POST['card_no']
    profile.save()
    messages.info(request, '有料プランを登録しました')

    return redirect('top')

class ShopReservView(LoginRequiredMixin, TemplateView):
    template_name = "reservations.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reservations'] = Reservation.objects.filter(user=self.request.user).order_by('-reserv_date')
        context['today'] = datetime.date.today()

        return context

@require_POST
@login_required
def reservation_save(request, pk):
    shop = get_object_or_404(Shop, pk=pk)
    user = get_object_or_404(User, id=request.user.id)
    reserv_time = request.POST['reservation_time']
    num_of_people = request.POST['number_of_people']
    reserv_date = request.POST['reservation_date']
    if reserv_date == "":
        messages.error(request, '予約日を入力してください')
        return redirect('reservations_create', pk=pk)

    if Reservation.objects.filter(shop=shop, user=user, reserv_date=reserv_date, reserv_time=reserv_time).exists():
        messages.error(request, '同じ予約内容で予約済みです')
        return redirect('reservations_create', pk=pk)

    Reservation.objects.create(shop=shop, user=user, reserv_date=reserv_date, reserv_time=reserv_time, num_of_people=num_of_people)
    messages.info(request, '予約しました')

    return redirect('reservations')

@require_POST
@login_required
def reviews_save(request, pk):
    shop = get_object_or_404(Shop, pk=pk)
    user = get_object_or_404(User, id=request.user.id)
    comment = request.POST['content']
    stars = request.POST['score']
    Review.objects.create(shop=shop, user=user, comment=comment, stars=stars)
    messages.info(request, 'レビューを追加しました')

    return redirect('reviews', pk=pk)

@require_POST
@login_required
def reservation_delete(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    reservation.delete()
    messages.info(request, '予約をキャンセルしました')

    return redirect('reservations')

@csrf_exempt
def stripe_config(request):
    if request.method == 'GET':
        stripe_config = {'publicKey': settings.STRIPE_PUBLIC_KEY}
        return JsonResponse(stripe_config, safe=False)

# 支払い画面に遷移させるための処理
@csrf_exempt
def create_checkout_session(request):
    if request.method == 'GET':
        domain_url = request._current_scheme_host + '/subscription/'
        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            checkout_session = stripe.checkout.Session.create(
                client_reference_id=request.user.id if request.user.is_authenticated else None,
                success_url=domain_url + 'success?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=domain_url + 'cancel/',
                payment_method_types=['card'],
                mode='subscription',
                line_items=[
                    {
                        'price': settings.STRIPE_PRICE_ID,
                        'quantity': 1,
                    }
                ]
            )
            return JsonResponse({'sessionId': checkout_session['id']})
        except Exception as e:
            return JsonResponse({'error': str(e)})

# 支払いに成功した後の画面
def success(request):
    
    stripe.api_key = settings.STRIPE_SECRET_KEY
    session_id = request.GET.get('session_id')
    session = stripe.checkout.Session.retrieve(session_id)
    profile = get_object_or_404(Profile, id=request.user.id)
    profile.user_type = 'payed'
    profile.stripe_customer_id = session['customer']
    profile.stripe_subscription_id = session['subscription']

    setup_intent = stripe.SetupIntent.create(
        customer=profile.stripe_customer_id,
        payment_method_types=["card"],
    )
    profile.stripe_setup_intent = setup_intent.client_secret

    strupe_customer = stripe.Customer.retrieve(profile.stripe_customer_id)
    profile.stripe_card_name =  strupe_customer.name

    stripe_PaymentMethod = stripe.PaymentMethod.list(
        customer=profile.stripe_customer_id,
        type="card",
    )

    profile.stripe_card_brand = stripe_PaymentMethod.data[0].card.brand
    profile.stripe_card_no = stripe_PaymentMethod.data[0].card.last4

    profile.save()

    messages.info(request, '有料プランに登録しました')
    return render(request, 'top.html')

# 支払いに失敗した後の画面
def cancel(request):
    return render(request, 'top.html')

class SubscriptionPaymentView(LoginRequiredMixin, TemplateView):
    template_name = "subscription_payment.html"

@require_POST
@login_required
def subscription_payment_save(request):
    profile = get_object_or_404(Profile, user=request.user)
    profile.stripe_card_name = request.POST['card_name']
    profile.stripe_card_no = request.POST['card_number'][-4:]
    profile.save()
    messages.info(request, 'お支払方法を更新しました')

    return redirect('subscription_payment')

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "top.html"

    def get_template_names(self):

        if self.request.user.is_superuser:
            template_name = 'dashboard.html'
        else:
            template_name = "top.html"

        return [template_name]

    def get_context_data_monthly_sales(self, context):
        # 月間売上
        stripe.api_key = settings.STRIPE_SECRET_KEY

        dt = date.today()
        from_date = dt.replace(day=1)
        from_datetime = datetime.datetime.combine(from_date, datetime.datetime.min.time())
        from_time = int(from_datetime.timestamp())
        end_date = dt.replace(day=calendar.monthrange(dt.year, dt.month)[1])
        end_datetime = datetime.datetime.combine(end_date, datetime.datetime.min.time())
        end_time = int(end_datetime.timestamp())

        created = {
            "gte": from_time,
            "lt": end_time,
        }

        total = 0
        invoices = stripe.Invoice.list(created=created, limit=1000)
        for item in invoices:
            total += item.total
        
        context['monthly_sales'] = total

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_member_count'] = Profile.objects.all().count()
        context['free_member_count'] = Profile.objects.filter(user_type='free').count()
        context['payed_member_count'] = Profile.objects.filter(user_type='payed').count()
        context['shop_count'] = Shop.objects.all().count()
        context['reserv_count'] = Reservation.objects.all().count()

        # 月間売上
        self.get_context_data_monthly_sales(context)

        return context