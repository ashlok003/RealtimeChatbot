from rest_framework import serializers

class ChatRequestSerializer(serializers.Serializer):
    user_id = serializers.CharField()
    question = serializers.CharField()
