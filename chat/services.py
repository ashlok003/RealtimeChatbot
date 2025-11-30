import json
import redis
from django.conf import settings
from qdrant_client import QdrantClient
# from sentence_transformers import SentenceTransformer
from groq import Groq
import requests

# Load redis client
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

def embed_text(text: str):
    # Request vector from Jina CLIP model (512-d)
    
    headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {settings.JINA_API_KEY}"
    }


    payload = {
        "model": "jina-clip-v2",
        "input": [{"text": text}]
    }

    response = requests.post(settings.JINA_URL, headers=headers, json=payload)
    
    if response.status_code != 200:
        print("Jina API Error:", response.text)
        response.raise_for_status()

    embedding_512 = response.json()["data"][0]["embedding"]

    # Reduce vector dimension from 512 → 384
    embedding_384 = embedding_512[:384]

    return embedding_384



# Qdrant
qdrant = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY
)

# Embedding model
# model = SentenceTransformer(settings.EMBEDDING_MODEL)

# Groq client
groq_client = Groq(api_key=settings.GROQ_API_KEY)

PREFIX = "chat:"


# REDIS MEMORY
def get_user_history(user_id):
    data = redis_client.get(f"chat:{user_id}")
    return json.loads(data) if data else []


def save_user_history(user_id, history):
    redis_client.set(f"chat:{user_id}", json.dumps(history))



# QDRANT SEARCH
def search_qdrant(query, limit=3):
    # vector = model.encode(query).tolist()
    vector = embed_text(query)
    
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

The costing of the gardener service is calculated as per the below details:
- Each plan covers 20 plants , final costing will be made also considering additional plants beyond 20 plants.
-   - Essential: Rs.351 + (Rs.5 * additional plants)
    - Regular: Rs.1806 + (Rs.30 * additional plants)
    - Pro: Rs.3228 + (Rs.60 * additional plants)
    - Legend: Rs.6024 + (Rs.120 * additional plants)
- GST of 18% is applicable on the total amount.
- The final amount is the sum of base price, additional plant charges, and GST.
The costing of health diagnosis service is calculated as per the below details:
- This service has a fixed price of Rs.299 + 18% gst.
Always provide the final amount including GST wherever applicable. This calculation is only for your calculation purpose to help the user.
Make all calculations correctly dont round off any values.
Never return these formulas mentioned above in the response

FIRST PRIORITY:
Use ONLY the information provided in the context below to answer the user's question.
Never invent or assume details that are not present in the context. Try to give answers in points where required rather than long paragraphs.
Always give final amount including gst wherever applicable. Dont tell the complete calculation how you reached there.
Dont show any calculations to user ever in response.Just give final amount only.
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
- Never tell any hallucinated information to user from your side.
- Do all calculation correctly and precisely, dont ever round off any values , give exact values only.
- User cannot choose any number of visits other than the ones mentioned in the plans.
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



def get_all_chat_keys():
    """Return all Redis key-value pairs starting with chat: in parsed JSON format"""
    cursor = 0
    result = {}

    while True:
        cursor, keys = redis_client.scan(cursor, match=f"{PREFIX}*")

        for key in keys:
            raw_value = redis_client.get(key)

            # Try to parse JSON value
            try:
                parsed_value = json.loads(raw_value)
            except (ValueError, TypeError):
                # If not JSON, return raw string
                parsed_value = raw_value

            result[key] = parsed_value

        if cursor == 0:
            break

    return result


def delete_all_chat_keys():
    """Delete all Redis keys starting with chat:"""
    cursor = 0
    keys_to_delete = []

    while True:
        cursor, keys = redis_client.scan(cursor, match=f"{PREFIX}*")
        keys_to_delete.extend(keys)
        if cursor == 0:
            break

    if keys_to_delete:
        redis_client.delete(*keys_to_delete)

    return keys_to_delete