from django.urls import path

from . import views

app_name = 'order'
urlpatterns = [
    path('add', views.AddToOrderView.as_view(), name='add_to_order'),
    path('detail', views.OrderDetailView.as_view(), name='order_detail_item'),
    path('', views.OrderListView.as_view(), name='order_list'),
    path('delete/<int:pk>', views.DeleteOrderItemView.as_view(), name='delete_order_item'),
    path('increase/<int:pk>', views.IncreaseOrderItem.as_view(), name='increase_order_item'),
    path('decrease/<int:pk>', views.DecreaseOrderItem.as_view(), name='decrease_order_item'),
    path('coupon', views.CouponView.as_view(), name='coupon'),
    path('summary', views.OrderSummaryView.as_view(), name='order_summary'),

]
