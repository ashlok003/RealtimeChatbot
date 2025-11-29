import redis

r = redis.from_url("redis://127.0.0.1:6379/0", decode_responses=True)

prefix = "chat:"

# Get matching keys safely using SCAN
cursor = 0
chatbot_keys = []

while True:
    cursor, keys = r.scan(cursor, match=f"{prefix}*")
    chatbot_keys.extend(keys)
    if cursor == 0:
        break

print("Matching keys:", chatbot_keys)

# Fetch values (assuming they are simple strings)
data = {key: r.get(key) for key in chatbot_keys}

print("Data:", data)






# import redis

# r = redis.from_url("redis://127.0.0.1:6379/0", decode_responses=True)

# prefix = "chat:"

# # Find matching keys
# cursor = 0
# keys_to_delete = []

# while True:
#     cursor, keys = r.scan(cursor, match=f"{prefix}*")
#     keys_to_delete.extend(keys)
#     if cursor == 0:
#         break

# print("Keys to delete:", keys_to_delete)

# # Delete them
# if keys_to_delete:
#     r.delete(*keys_to_delete)
#     print(f"Deleted {len(keys_to_delete)} keys.")
# else:
#     print("No keys found to delete.")