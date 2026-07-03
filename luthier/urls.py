from django.urls import path

from luthier.views import luthier_pdf_view, luthier_view

app_name = "luthier"

urlpatterns = [
    path("", luthier_view, name="index"),
    path("pdf/", luthier_pdf_view, name="pdf"),
]
