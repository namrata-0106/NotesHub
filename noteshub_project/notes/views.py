from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth import login, logout
from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages

from .models import notes as Note
from .forms import RegisterForm, NoteForm
from .models import notes as Note, Wishlist, Cart, Order, OrderItem
from .notification import(
    send_order_placed_email,
    send_order_cancelled_email,
)



# HOME
def home(request):

    notes = Note.objects.filter(
        status="approved"
    ).order_by("-created_at")[:6]

    return render(
        request,
        "notes/home.html",
        {
            "notes": notes
        }
    )


# REGISTER
def register_view(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            username = form.cleaned_data["username"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            if User.objects.filter(username=username).exists():
                form.add_error(
                    "username",
                    "Username already exists."
                )

            else:

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

                login(request, user)

                return redirect("home")

    else:

        form = RegisterForm()

    return render(
        request,
        "notes/register.html",
        {
            "form": form
        }
    )

# LOGIN
def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("home")

        return render(
            request,
            "notes/login.html",
            {
                "error": "Invalid username or password."
            }
        )

    return render(
        request,
        "notes/login.html"
    )

# LOGOUT
def logout_view(request):

    logout(request)

    return redirect("home")


# NOTE LIST
def note_list(request):

    notes = Note.objects.filter(
        status="approved"
    ).order_by("-created_at")

    search = request.GET.get("search")
    college = request.GET.get("college")
    course = request.GET.get("course")
    semester = request.GET.get("semester")
    subject = request.GET.get("subject")

    if search:
        notes = notes.filter(
            title__icontains=search
        )

    if college:
        notes = notes.filter(
            college__icontains=college
        )

    if course:
        notes = notes.filter(
            course__icontains=course
        )

    if semester:
        notes = notes.filter(
            semester=semester
        )

    if subject:
        notes = notes.filter(
            subject__icontains=subject
        )

    return render(
        request,
        "notes/note_list.html",
        {
            "notes": notes
        }
    )


# NOTE DETAIL
def note_detail(request, id):

    note = get_object_or_404(
        Note,
        id=id,
        status="approved"
    )

    return render(
        request,
        "notes/note_detail.html",
        {
            "note": note
        }
    )

# ADD TO CART
@login_required
def add_to_cart(request, id):

    note = get_object_or_404(
        Note,
        id=id,
        status="approved"
    )

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        note=note
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect("cart")

# CART PAGE
@login_required
def cart(request):

    cart_items = Cart.objects.filter(
        user=request.user
    ).select_related("note")

    total = 0

    for item in cart_items:
        item.total_price = item.note.price * item.quantity
        total += item.total_price

    return render(
        request,
        "notes/cart.html",
        {
            "cart_items": cart_items,
            "total": total
        }
    )

# REMOVE FROM CART
@login_required
def remove_from_cart(request, id):

    Cart.objects.filter(
        user=request.user,
        note_id=id
    ).delete()

    return redirect("cart")


# CHECKOUT
@login_required
def checkout(request):

    cart_items = Cart.objects.filter(
        user=request.user
    ).select_related("note")

    if not cart_items.exists():
        return redirect("cart")

    total = 0

    for item in cart_items:
        total += item.note.price * item.quantity

    return render(
        request,
        "notes/checkout.html",
        {
            "cart_items": cart_items,
            "total": total
        }
    )

# PLACE ORDER
@login_required
def place_order(request):

    cart_items = Cart.objects.filter(
        user=request.user
    ).select_related("note")

    if not cart_items.exists():
        return redirect("cart")

    total = 0

    for item in cart_items:
        total += item.note.price * item.quantity

    order = Order.objects.create(
        user=request.user,
        total_amount=total,
        status="Placed"
    )

    for item in cart_items:

        OrderItem.objects.create(
            order=order,
            note=item.note,
            price=item.note.price,
            quantity=item.quantity
        )
       

    cart_items.delete()


    messages.success(
    request,
    f"🎉 Order #{order.id} placed successfully!"
)

    
    email_sent = send_order_placed_email(order)

    if email_sent:
       print("Order confirmation email sent successfully.")
    else:
     print("Order confirmation email failed.")

    return redirect("order_success", id=order.id)

# ORDER SUCCESS
@login_required
def order_success(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    return render(
        request,
        "notes/order_success.html",
        {
            "order": order
        }
    )

# ORDER HISTORY
@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "notes/order_history.html",
        {
            "orders": orders
        }
    )
# CANCEL ORDER
@login_required
def cancel_order(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    if order.status == "Placed":
        order.status = "Cancelled"
        order.save()

        send_order_cancelled_email(order)

        messages.success(
            request,
            f"Order #{order.id} cancelled successfully."
        )

    else:
        messages.warning(
            request,
            f"Order #{order.id} cannot be cancelled."
        )

    return redirect("order_history")

@login_required
def add_to_wishlist(request, id):

    note = get_object_or_404(
        Note,
        id=id,
        status="approved"
    )

    Wishlist.objects.get_or_create(
        user=request.user,
        note=note
    )

    return redirect("wishlist")

@login_required
def wishlist(request):

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related("note")

    return render(
        request,
        "notes/wishlist.html",
        {
            "wishlist_items": wishlist_items
        }
    )

@login_required
def remove_from_wishlist(request, id):

    Wishlist.objects.filter(
        user=request.user,
        note_id=id
    ).delete()

    return redirect("wishlist")



# CREATE NOTE - ADMIN ONLY
@login_required
def note_create(request):

    # Only admin/staff can upload notes
    if not request.user.is_staff:
        return redirect("note_list")

    if request.method == "POST":

        form = NoteForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            note = form.save(
                commit=False
            )

            note.uploaded_by = request.user

            note.status = "approved"

            note.save()

            return redirect(
                "note_detail",
                id=note.id
            )

    else:

        form = NoteForm()

    return render(
        request,
        "notes/note_form.html",
        {
            "form": form,
            "title": "Upload Note"
        }
    )


# MY NOTES - ADMIN ONLY
@login_required
def my_notes(request):

    if not request.user.is_staff:
        return redirect("note_list")

    notes = Note.objects.filter(
        uploaded_by=request.user
    ).order_by("-created_at")

    return render(
        request,
        "notes/my_notes.html",
        {
            "notes": notes
        }
    )


# UPDATE NOTE - ADMIN ONLY
@login_required
def note_update(request, id):

    if not request.user.is_staff:
        return redirect("note_list")

    note = get_object_or_404(
        Note,
        id=id
    )

    if request.method == "POST":

        form = NoteForm(
            request.POST,
            request.FILES,
            instance=note
        )

        if form.is_valid():

            form.save()

            return redirect(
                "note_detail",
                id=note.id
            )

    else:

        form = NoteForm(
            instance=note
        )

    return render(
        request,
        "notes/note_form.html",
        {
            "form": form,
            "title": "Edit Note"
        }
    )


# DELETE NOTE - ADMIN ONLY
@login_required
def note_delete(request, id):

    if not request.user.is_staff:
        return redirect("note_list")

    note = get_object_or_404(
        Note,
        id=id
    )

    if request.method == "POST":

        note.delete()

        return redirect("my_notes")

    return render(
        request,
        "notes/note_confirm_delete.html",
        {
            "note": note
        }
    )
