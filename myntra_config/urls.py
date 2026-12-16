
from django.contrib import admin
from django.urls import path, include, reverse_lazy
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from shop import views


urlpatterns = [
    # =========================
    # ADMIN
    # =========================
    path('admin/', admin.site.urls),

    # =========================
    # HOME, ABOUT AND CONTACT
    # =========================
    path('', views.home, name='home'),
    path('home/', views.home, name='home_page'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # =========================
    # LOGIN, REGISTER AND LOGOUT
    # =========================
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # =========================
    # SHOP PAGES
    # =========================
    path('shop/', include('shop.urls')),

    # =========================
    # PRODUCT DETAILS
    # =========================
    path(
        'product/<int:product_id>/',
        views.product_detail_page,
        name='product_detail_page'
    ),

    # =========================
    # BOOK PRODUCT
    # =========================
    path(
        'book/<int:product_id>/',
        views.book_product,
        name='book_product'
    ),

    # =========================
    # QR PAYMENT AND CUSTOM ADMIN DASHBOARD
    # =========================
    path(
        'payment/<int:order_id>/',
        views.payment_page,
        name='payment_page'
    ),
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # =========================
    # ORDER HISTORY
    # =========================
    path(
        'order-history/',
        views.order_history,
        name='order_history'
    ),

    # =========================
    # FORGOT EMAIL
    # =========================
    path(
        'forgot-email/',
        views.forgot_email,
        name='forgot_email'
    ),

    # =========================
    # PASSWORD RESET REQUEST
    # =========================
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='forgot_password.html',
            email_template_name='password_reset_email.html',
            success_url=reverse_lazy('password_reset_done'),
        ),
        name='password_reset'
    ),

    # =========================
    # PASSWORD RESET EMAIL SENT
    # =========================
    path(
        'forgot-password/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # =========================
    # SET NEW PASSWORD
    # =========================
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='password_reset_confirm.html',
            success_url=reverse_lazy('password_reset_complete')
        ),
        name='password_reset_confirm'
    ),

    # =========================
    # PASSWORD RESET COMPLETED
    # =========================
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]


# =========================
# PRODUCT IMAGES IN DEVELOPMENT
# =========================
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
