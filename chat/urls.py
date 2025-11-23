
from django.urls import path
from .views import ChatView, ChatHistoryView, chatbot_page

urlpatterns = [
    path("chat/", ChatView.as_view(), name="chat"),
    path("chat/history/<str:user_id>/", ChatHistoryView.as_view(), name="chat-history"),
    # path("ui/", chatbot_page, name="chatbot-ui"),  # UI now served at /chatbot/
]
