from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.home,
        name="home"
    ),

    path(
        "register/",
        views.register_view,
        name="register"
    ),

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),

    path(
        "notes/",
        views.note_list,
        name="note_list"
    ),

    path(
        "notes/<int:id>/",
        views.note_detail,
        name="note_detail"
    ),

    path(
        "notes/upload/",
        views.note_create,
        name="note_create"
    ),

    path(
        "my-notes/",
        views.my_notes,
        name="my_notes"
    ),

    path(
        "notes/<int:id>/edit/",
        views.note_update,
        name="note_update"
    ),

    path(
        "notes/<int:id>/delete/",
        views.note_delete,
        name="note_delete"
    ),

    path(
    "wishlist/",
    views.wishlist,
    name="wishlist"
),

path(
    "wishlist/add/<int:id>/",
    views.add_to_wishlist,
    name="add_to_wishlist"
),

path(
    "wishlist/remove/<int:id>/",
    views.remove_from_wishlist,
    name="remove_from_wishlist"
),

path(
    "cart/",
    views.cart,
    name="cart"
),

path(
    "cart/add/<int:id>/",
    views.add_to_cart,
    name="add_to_cart"
),

path(
    "cart/remove/<int:id>/",
    views.remove_from_cart,
    name="remove_from_cart"
),

path(
    "checkout/",
    views.checkout,
    name="checkout"
),

path(
    "place-order/",
    views.place_order,
    name="place_order"
),

path(
    "order-success/<int:id>/",
    views.order_success,
    name="order_success"
),

path(
    "order-history/",
    views.order_history,
    name="order_history"
),

path(
    "order-cancel/<int:id>/",
    views.cancel_order,
    name="cancel_order"
),

]