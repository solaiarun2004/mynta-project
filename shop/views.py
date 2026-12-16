from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from .models import Product, Order, CustomerProfile, Payment


# =========================
# HOME PAGE
# =========================
def home(request):
    return render(request, "home.html")


# =========================
# ABOUT PAGE
# =========================
def about(request):
    return render(request, "about.html")


# =========================
# CONTACT PAGE
# =========================
def contact(request):
    return render(request, "contact.html")


# =========================
# LOGIN PAGE
# Login using email and password
# =========================
def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        if not email or not password:
            messages.error(
                request,
                "Please enter your email and password."
            )
            return render(request, "login.html")

        matching_users = (
            User.objects.filter(email__iexact=email)
            | User.objects.filter(username__iexact=email)
        ).distinct()

        for candidate in matching_users:
            user = authenticate(
                request,
                username=candidate.username,
                password=password
            )

            if user is not None:
                login(request, user)

                messages.success(
                    request,
                    "Login successful!"
                )
                return redirect("home")

        messages.error(
            request,
            "Invalid email or password."
        )

    return render(request, "login.html")


# =========================
# LOGOUT PAGE
# =========================
def logout_view(request):
    if request.method == "POST":
        # Log out the current user
        logout(request)

        # Display success message
        messages.success(
            request,
            "You have logged out successfully!"
        )

        # Redirect to home page
        return redirect("home")

    # Do not log out through a normal GET request
    return redirect("home")


# =========================
# REGISTER PAGE
# =========================
def register(request):
    if request.method == "POST":
        fullname = request.POST.get("fullname", "").strip()
        email = request.POST.get("email", "").strip().lower()
        mobile = request.POST.get("mobile", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        terms = request.POST.get("terms")

        if not fullname or not email or not mobile or not password:
            messages.error(
                request,
                "Please fill in all required fields."
            )
            return render(request, "register.html")

        try:
            validate_email(email)
        except ValidationError:
            messages.error(
                request,
                "Please enter a valid email address."
            )
            return render(request, "register.html")

        if not mobile.isdigit() or len(mobile) != 10:
            messages.error(
                request,
                "Please enter a valid 10-digit mobile number."
            )
            return render(request, "register.html")

        if len(password) < 8:
            messages.error(
                request,
                "Password must contain at least 8 characters."
            )
            return render(request, "register.html")

        if password != confirm_password:
            messages.error(
                request,
                "Passwords do not match."
            )
            return render(request, "register.html")

        if not terms:
            messages.error(
                request,
                "Please accept the terms and conditions."
            )
            return render(request, "register.html")

        if User.objects.filter(email__iexact=email).exists():
            messages.error(
                request,
                "An account with this email already exists."
            )
            return render(request, "register.html")

        if User.objects.filter(username__iexact=email).exists():
            messages.error(
                request,
                "An account with this email already exists."
            )
            return render(request, "register.html")

        if CustomerProfile.objects.filter(mobile=mobile).exists():
            messages.error(
                request,
                "This mobile number is already registered."
            )
            return render(request, "register.html")

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=fullname
                )

                CustomerProfile.objects.create(
                    user=user,
                    mobile=mobile
                )

            messages.success(
                request,
                "Registration successful! Please log in."
            )
            return redirect("login")

        except IntegrityError:
            messages.error(
                request,
                "Registration could not be completed. "
                "The email or mobile number may already be registered."
            )

    return render(request, "register.html")


# =========================
# FORGOT EMAIL PAGE
# =========================
def forgot_email(request):
    recovered_email = None
    message = None
    mobile = ""

    if request.method == "POST":
        mobile = request.POST.get("mobile", "").strip()

        if not mobile.isdigit() or len(mobile) != 10:
            message = "Please enter a valid 10-digit mobile number."

        else:
            profile = (
                CustomerProfile.objects
                .select_related("user")
                .filter(
                    mobile=mobile,
                    user__is_active=True
                )
                .first()
            )

            if profile is None:
                message = "No account was found for that mobile number."

            else:
                email = profile.user.email

                if email and "@" in email:
                    username, domain = email.split("@", 1)

                    if not username:
                        message = (
                            "No valid email address is associated "
                            "with this account."
                        )

                    elif len(username) <= 2:
                        recovered_email = username[0] + "*@" + domain

                    else:
                        masked_username = (
                            username[0]
                            + "*" * (len(username) - 2)
                            + username[-1]
                        )
                        recovered_email = masked_username + "@" + domain

                else:
                    message = (
                        "No email address is associated with this account."
                    )

    return render(
        request,
        "forgot_email.html",
        {
            "message": message,
            "recovered_email": recovered_email,
            "mobile": mobile,
        }
    )


# =========================
# SHOP PAGE
# =========================
def shop(request):
    products = Product.objects.all().order_by("-id")

    category = request.GET.get("category", "").strip()

    if category and category.lower() != "all":
        products = products.filter(category__iexact=category)

    categories = [
        "Men",
        "Women",
        "Kids",
        "Beauty",
        "Footwear",
        "Accessories",
    ]

    context = {
        "products": products,
        "categories": categories,
        "selected_category": category,
    }

    return render(request, "shop.html", context)


# =========================
# PRODUCT DETAILS PAGE
# =========================
def product_detail_page(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(
        request,
        "product_details.html",
        {"product": product}
    )


# =========================
# BOOK PRODUCT
# =========================
def book_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "GET":
        return render(
            request,
            "book_product.html",
            {"product": product}
        )

    if request.method != "POST":
        return redirect(
            "product_detail_page",
            product_id=product_id
        )

    customer_name = request.POST.get(
        "customer_name", ""
    ).strip()

    customer_email = request.POST.get(
        "customer_email", ""
    ).strip().lower()

    quantity_text = request.POST.get(
        "quantity", "1"
    ).strip()

    if not customer_name or not customer_email:
        messages.error(
            request,
            "Please enter your name and email address."
        )
        return render(
            request,
            "book_product.html",
            {"product": product}
        )

    try:
        validate_email(customer_email)
    except ValidationError:
        messages.error(
            request,
            "Please enter a valid email address."
        )
        return render(
            request,
            "book_product.html",
            {"product": product}
        )

    try:
        quantity = int(quantity_text)
    except (ValueError, TypeError):
        messages.error(
            request,
            "Please enter a valid quantity."
        )
        return render(
            request,
            "book_product.html",
            {"product": product}
        )

    if quantity < 1:
        messages.error(
            request,
            "Quantity must be at least 1."
        )
        return render(
            request,
            "book_product.html",
            {"product": product}
        )

    try:
        with transaction.atomic():
            locked_product = (
                Product.objects
                .select_for_update()
                .get(id=product_id)
            )

            if locked_product.stock < quantity:
                messages.error(
                    request,
                    f"Only {locked_product.stock} item(s) "
                    "are currently available."
                )
                return render(
                    request,
                    "book_product.html",
                    {"product": locked_product}
                )

            total_price = locked_product.price * quantity

            order = Order.objects.create(
                product=locked_product,
                customer_name=customer_name,
                customer_email=customer_email,
                quantity=quantity,
                total_price=total_price,
            )

            locked_product.stock -= quantity
            locked_product.save(update_fields=["stock"])

        Payment.objects.get_or_create(order=order)

        request.session["order_customer_email"] = customer_email
        request.session["last_order_id"] = order.id

        messages.info(
            request,
            "Your order was created. Complete the QR payment and submit the UTR number."
        )

        return redirect("payment_page", order_id=order.id)

    except Product.DoesNotExist:
        messages.error(
            request,
            "This product is no longer available."
        )
        return redirect("shop")


# =========================
# ORDER HISTORY
# =========================
def order_history(request):
    customer_email = request.session.get(
        "order_customer_email"
    )

    orders = Order.objects.none()

    if customer_email:
        orders = (
            Order.objects
            .filter(customer_email=customer_email)
            .select_related("product")
            .order_by("-order_date")
        )

    return render(
        request,
        "order_history.html",
        {
            "orders": orders,
            "customer_email": customer_email,
        }
    )


# =========================
# CUSTOMER QR PAYMENT PAGE
# =========================
def payment_page(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    payment, _ = Payment.objects.get_or_create(order=order)

    # Only the customer email associated with this browser session can view
    # this order's payment page. Staff can also access it for support.
    session_email = request.session.get("order_customer_email")
    if not request.user.is_staff and session_email != order.customer_email:
        messages.error(request, "You are not allowed to view this payment.")
        return redirect("shop")

    if request.method == "POST":
        if payment.status == "PAID":
            messages.success(request, "This payment is already verified.")
            return redirect("order_history")

        utr = request.POST.get("upi_transaction_id", "").strip()
        if len(utr) < 6 or len(utr) > 100:
            messages.error(request, "Enter a valid UPI transaction ID / UTR number.")
        else:
            payment.upi_transaction_id = utr
            payment.status = "PENDING"
            payment.verified_at = None
            payment.save()
            messages.success(
                request,
                "Transaction details submitted. Payment will show as paid only after admin verification."
            )
            return redirect("order_history")

    return render(request, "payment_page.html", {"order": order, "payment": payment})


# =========================
# CUSTOM ADMIN DASHBOARD
# =========================
@staff_member_required
def admin_dashboard(request):
    context = {
        "product_count": Product.objects.count(),
        "order_count": Order.objects.count(),
        "customer_count": CustomerProfile.objects.count(),
        "payment_pending": Payment.objects.filter(status="PENDING").count(),
        "payment_paid": Payment.objects.filter(status="PAID").count(),
        "total_paid": Payment.objects.filter(status="PAID").aggregate(
            total=Sum("order__total_price")
        )["total"] or 0,
        "recent_orders": Order.objects.select_related("product").order_by("-order_date")[:8],
        "recent_payments": Payment.objects.select_related("order", "order__product").order_by("-submitted_at")[:8],
    }
    return render(request, "admin_dashboard.html", context)
