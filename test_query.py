from apps.api.services.query_service import query_with_context

print("Running test...")

result = query_with_context(
    query="What onboarding issues did users face?",
    top_k=5
)

print("\n=== QUERY ===")
print(result["query"])

print("\n=== CONTEXT ===")
print(result["context"])

print("\n=== SOURCES ===")
for s in result["sources"]:
    print("-", s.get("title"), "| score:", s.get("score"))