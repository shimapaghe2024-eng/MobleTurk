from django.urls import path

from . import views

app_name = "shop"
urlpatterns = [
    path("", views.product_list, name="list"),
    path("search/suggest/", views.search_suggest, name="suggest"),
    path("product/<int:pk>/review/", views.review_submit, name="review"),
    path("product/<int:pk>/", views.product_detail, name="detail_short"),
    path("product/<int:pk>/<str:slug>/", views.product_detail, name="detail"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:pk>/", views.cart_update, name="cart_update"),
    path("cart/coupon/", views.coupon_apply, name="coupon"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<str:code>/", views.order_done, name="order_done"),
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/toggle/<int:pk>/", views.wishlist_toggle, name="wishlist_toggle"),
]
