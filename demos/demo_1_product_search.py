
from src.agent import agent

# First turn: Search for a bolt
first = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Find me a bolt."
        }
    ]
})

print("\n--- FIRST TURN: PRODUCT SEARCH ---")
print(first["messages"][-1].content)


# Second turn: Select a product
second = agent.invoke({
    "messages": first["messages"] + [
        {
            "role": "user",
            "content": "I want the Hex Bolt M12 x 50mm, P-0001."
        }
    ],
    "selected_product": first.get("selected_product"),
    "shortlist": first.get("shortlist")
})

print("\n--- SECOND TURN: PRODUCT SELECTION ---")
print(second["messages"][-1].content)

print("\n--- SELECTED PRODUCT STATE ---")
print(second.get("selected_product"))
