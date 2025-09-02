from django.urls import path, re_path

from . import views

app_name = 'blog'
urlpatterns = [
    re_path(r'^list/$', views.ArticleListView.as_view(), name='blog_list'),
    # re_path('(?P<pk>[-\w]+)/(?P<slug>[-\w]+)', views.ArticleDetailView.as_view(), name='blog_detail'),
    path('<int:pk>', views.ArticleDetailView.as_view(), name='blog_detail'),
    path('latest/', views.ArticleLatestView.as_view(), name='blog_latest'),

]
