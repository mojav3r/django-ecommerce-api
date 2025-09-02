from django.urls import path

from . import views

app_name = 'product'
urlpatterns = [
    path('list', views.ProductListView.as_view(), name='product_list'),
    path('<int:pk>', views.ProductAPIView.as_view(), name='product_detail'),
    path('colors', views.ProductColorListView.as_view(), name='product_colors'),
    path('materials', views.ProductMaterialListView.as_view(), name='product_materials'),
    path('themes', views.ProductThemeListView.as_view(), name='product_themes'),
    # re_path('(?P<pk>[-\w]+)/(?P<slug>[-\w]+)', views.ArticleDetailView.as_view(), name='blog_detail'),
    # path('<int:pk>', views.ArticleDetailView.as_view(), name='blog_detail'),
    # path('latest/', views.ArticleLatestView.as_view(), name='blog_latest'),

]
