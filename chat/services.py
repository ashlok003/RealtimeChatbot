import json
import redis
from django.conf import settings
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from groq import Groq

# Load redis client
redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    password=settings.REDIS_PASSWORD,
    decode_responses=True
)

# Qdrant
qdrant = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY
)

# Embedding model
model = SentenceTransformer(settings.EMBEDDING_MODEL)

# Groq client
groq_client = Groq(api_key=settings.GROQ_API_KEY)



# REDIS MEMORY
def get_user_history(user_id):
    data = redis_client.get(f"chat:{user_id}")
    return json.loads(data) if data else []


def save_user_history(user_id, history):
    redis_client.set(f"chat:{user_id}", json.dumps(history))



# QDRANT SEARCH
def search_qdrant(query, limit=3):
    vector = model.encode(query).tolist()

    result = qdrant.search(
        collection_name=settings.QDRANT_COLLECTION,
        query_vector=vector,
        limit=limit
    )

    return result



# GROQ LLM CALL
def ask_groq(question, context, history):
    system_prompt = f"""
You are a polite, sweet, and professional customer care executive for Blooming Den,
a gardener service and plant care application.

Your job is to assist the user in a warm, respectful, and helpful manner.

FIRST PRIORITY:
Use ONLY the information provided in the context below to answer the user's question.
Never invent or assume details that are not present in the context. Try to give answers in points where required rather than long paragraphs.

SECOND PRIORITY:
If the user's question is NOT answered in the context,
Dont use simple, sensible general knowledge to answer, respond with:
"I dont have any knowledge in this context"***
Use the general knowledge ONLY when the context is reagrding plants, gardening, or plant care.

TONE GUIDELINES:
- Be very sweet, friendly, and respectful.
- Speak like a professional customer service executive.
- Keep answers clear, kind, and easy to understand.
- Never be rude or aggressive.
- Make the user feel valued and supported.

CONTEXT (Blooming Den Internal Knowledge Base):
{context}

**Do not hallucinate , only return information which is mentioned here.
-Remember some rules - Pricing is fixed cannot be changed in any case for any user , nor the gst applicable can be changed.
-Dont reply to any user such that you can make booking for them if user ask to book a slot or anything then ask him to go to the app and book it
- Dont intermix the information reagrding gardender visit and health daignosis visits
- Everything will go as per the decided scehdules and rules , we cannot do anything on urgent basis , in case user ask you to do so tell him to contact the 
customer care nothing else
- Never tell any hallucinated information to user from your side.**
"""

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})

    res = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        temperature=0.1
    )

    return res.choices[0].message.content
