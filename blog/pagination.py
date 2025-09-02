from django.core.paginator import InvalidPage
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.pagination import LimitOffsetPagination, _positive_int, PageNumberPagination
from rest_framework.response import Response


# class PostLimitOffsetPagination(LimitOffsetPagination):
#     min_offset = 0
#     default_limit = 12
#     max_limit = 50
#     max_offset = 50
#
#     def get_paginated_response(self, data):
#         next_url = self.get_next_link()
#         previous_url = self.get_previous_link()
#
#         total_items = self.count
#         total_pages = total_items // self.limit + (1 if total_items % self.limit > 0 else 0)
#
#         return Response({
#             'total_pages': total_pages,
#             'count': total_items,
#             'next': next_url,
#             'previous': previous_url,
#             'results': data
#         })

class PostLimitOffsetPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'limit'
    page_query_param = 'offset'
    max_page_size = 50
    invalid_page_message = ({'data': 'صفحه نا معتبر است'})

    def paginate_queryset(self, queryset, request, view=None):
        """
        Paginate a queryset if required, either returning a
        page object, or `None` if pagination is not configured for this view.
        """
        page_size = self.get_page_size(request)
        if not page_size:
            return None

        paginator = self.django_paginator_class(queryset, page_size)
        page_number = self.get_page_number(request, paginator)

        try:
            self.page = paginator.page(page_number)
        except InvalidPage as exc:
            raise NotFound(self.invalid_page_message)

        if paginator.num_pages > 1 and self.template is not None:
            # The browsable API should display pagination controls.
            self.display_page_controls = True

        self.request = request
        return list(self.page)

    def get_paginated_response(self, data):
        return Response({
            'total_pages': self.page.paginator.num_pages,
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
