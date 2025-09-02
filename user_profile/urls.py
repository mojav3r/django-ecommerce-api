from django.urls import path

from . import views

app_name = 'profile'
urlpatterns = [
    path('personal/', views.PersonalInfoView.as_view(), name='personal_info'),
    path('business/', views.BusinessInfoView.as_view(), name='business_info'),
    path('get-provinces/', views.GetProvincesView.as_view(), name='get_provinces'),
    path('get-cities/', views.GetCitiesView.as_view(), name='get_cities'),
    path('address/list', views.AddressListView.as_view(), name='address_list'),
    path('address/delete/<int:pk>', views.DeleteAddress.as_view(), name='address_delete'),
    path('address/create', views.CreateAddressView.as_view(), name='address_create'),
    path('address/update/<int:pk>', views.UpdateAddressView.as_view(), name='address_update'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
]
