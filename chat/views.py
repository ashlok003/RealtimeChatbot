from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema

from .serializers import ChatRequestSerializer
from .services import (
    get_user_history,
    save_user_history,
    search_qdrant,
    ask_groq
)



class ChatView(APIView):
    @extend_schema(
        operation_id="chat_post",
        summary="Chat endpoint (POST)",
        request=ChatRequestSerializer,
        responses={200: ChatRequestSerializer},
        description="""
        Chat API for asking questions.
        
        **Note:** In production, all API paths are prefixed with `/chatbot`. For example, use `/chatbot/api/chat/` instead of `/api/chat/`.
        """,
    )
    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data["user_id"]
        question = serializer.validated_data["question"]

        history = get_user_history(user_id)

        # Search qdrant
        results = search_qdrant(question)
        context = "\n\n".join([r.payload.get("text", "") for r in results]) if results else ""

        # LLM Answer
        answer = ask_groq(question, context, history)

        # Save new history
        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": answer})
        save_user_history(user_id, history)

        return Response({"user_id": user_id, "answer": answer})


class ChatHistoryView(APIView):

    def get(self, request, user_id):
        history = get_user_history(user_id)
        return Response({"user_id": user_id, "history": history})
