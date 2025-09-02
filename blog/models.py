from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from account.models import User
from ckeditor_uploader.fields import RichTextUploadingField


class ArticleCategory(models.Model):
    parent = models.ForeignKey('ArticleCategory', null=True, blank=True, on_delete=models.CASCADE,
                               verbose_name='دسته بندی والد', related_name='subs')
    title = models.CharField(max_length=200, verbose_name='عنوان دسته بندی')
    short_description = models.CharField(max_length=300, null=True, verbose_name='توضیح کوتاه')
    url_title = models.CharField(max_length=200, unique=True, verbose_name='عنوان در url')
    is_active = models.BooleanField(default=True, verbose_name='فعال / غیرفعال')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'دسته بندی مقاله'
        verbose_name_plural = 'دسته بندی های مقاله'

    def get_absolute_url(self):
        return f'/api/blog/list/?cat={self.url_title}'


class Article(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='نویسنده', null=True, editable=False)
    title = models.CharField(max_length=300, unique=True, verbose_name='عنوان مقاله')
    slug = models.SlugField(db_index=True, allow_unicode=True, editable=False, verbose_name='عنوان در url')
    image = models.ImageField(upload_to='images/blog/article', verbose_name='تصویر مقاله')
    short_description = models.TextField(null=True, verbose_name='توضیح کوتاه')
    text = RichTextUploadingField(verbose_name='متن مقاله')
    selected_categories = models.ManyToManyField(ArticleCategory, verbose_name='دسته بندی ها')
    is_active = models.BooleanField(default=True, verbose_name='فعال / غیرفعال')
    create_date = models.DateTimeField(auto_now_add=True, editable=False, verbose_name='تاریخ ثبت')

    def __str__(self):
        return self.title

    def save(self, force_insert=False, force_update=False, using=None,
             update_fields=None, *args, **kwargs):
        self.slug = slugify(self.title, allow_unicode=True)
        super(Article, self).save(*args, **kwargs)

    class Meta:
        verbose_name = 'مقاله'
        verbose_name_plural = 'مقالات'

    def get_absolute_url(self):
        return reverse('blog:blog_detail', args=[self.id])

    def get_author(self):
        f_name = self.author.first_name
        l_name = self.author.last_name
        return f"{f_name} {l_name}"
