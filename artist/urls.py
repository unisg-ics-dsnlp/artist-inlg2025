from django.contrib import admin
from django.urls import path

from artist.views import index_view, demo_view, help_view, analyze_view, discourse_view, \
    llama_feedback_view, highlight_rst_view, analyze_americano_view

urlpatterns = [
    path('', index_view, name='index'),
    path('demo/', demo_view, name='demo'),
    path('help/', help_view, name='help'),
    path('analyze/', analyze_view, name='analyze'),
    path('discourse/', discourse_view, name='discourse'),
    path('llama3_feedback/', llama_feedback_view, name='llama_feedback'),
    path('rstHighlight/', highlight_rst_view, name='highlight_rst'),
    path('americanoScores/', analyze_americano_view, name='americano_scores'),
]
