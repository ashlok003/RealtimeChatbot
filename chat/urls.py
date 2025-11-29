
from django.urls import path
from .views import ChatView, ChatHistoryView, chatbot_page,RedisDataView

urlpatterns = [
    path("chat/", ChatView.as_view(), name="chat"),
    path("chat/history/<str:user_id>/", ChatHistoryView.as_view(), name="chat-history"),
    # path("ui/", chatbot_page, name="chatbot-ui"),  # UI now served at /chatbot/
    
    path("chat/redis/", RedisDataView.as_view(), name="redis-data"),
]
