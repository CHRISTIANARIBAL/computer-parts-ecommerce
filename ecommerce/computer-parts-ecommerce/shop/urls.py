from django.urls import path, include
from . import views

urlpatterns = [
    # User pages
    path('', views.home, name='home'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),

    # Admin pages
    path('myadmin/', views.admin_dashboard, name='admin_dashboard'),
    path('myadmin/login/', views.admin_login, name='admin_login'),
    path('myadmin/logout/', views.admin_logout, name='admin_logout'),

    path('login/', views.user_login, name='user_login'),
    path('register/', views.user_register, name='user_register'),
    path('logout/', views.user_logout, name='user_logout'),

    path('cart/', views.view_cart, name='view_cart'),
    path('add-to-cart/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),

    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),

    path('place-order/', views.place_order, name='place_order'),
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),

    path('myadmin/products/', views.admin_products, name='admin_products'),
    path('myadmin/products/add/', views.add_product, name='add_product'),
    path('myadmin/products/<int:id>/edit/', views.edit_product, name='edit_product'),
    path('myadmin/products/<int:id>/delete/', views.delete_product, name='delete_product'),

    # Categories CRUD
    path('myadmin/categories/', views.admin_categories, name='admin_categories'),
    path('myadmin/categories/add/', views.add_category, name='add_category'),
    path('myadmin/categories/<int:id>/edit/', views.edit_category, name='edit_category'),
    path('myadmin/categories/<int:id>/delete/', views.delete_category, name='delete_category'),

    # Orders and Users
    path('myadmin/orders/', views.admin_orders, name='admin_orders'),
    path('myadmin/orders/<int:order_id>/', views.view_order, name='view_order'),

    # path('myadmin/users/', views.admin_users, name='admin_users'),
    # path('myadmin/users/<int:user_id>/delete/', views.delete_user, name='delete_user')

]
