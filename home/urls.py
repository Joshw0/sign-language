
from django.urls import path
from . import views, api_views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/video-stream/', api_views.video_stream, name='video_stream'),
    path('api/predict/', api_views.predict_gesture, name='predict_gesture'),
    path('api/model-status/', api_views.model_status, name='model_status'),
    path('api/audio/', api_views.toggle_audio, name='toggle_audio'),
]