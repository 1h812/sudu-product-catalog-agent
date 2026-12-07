from src.agent import agent


# First request: Add 5 units of P-0001
first = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Add 5 units of product P-0001 to my shortlist."
        }
    ]
})

print("\n--- FIRST REQUEST ---")
print(first["messages"][-1].content)


# Second request: Add 2 more units of P-0001
second = agent.invoke({
    "messages": first["messages"] + [
        {
            "role": "user",
            "content": "Add 2 more units of product P-0001 to my shortlist."
        }
    ],
    "selected_product": first.get("selected_product"),
    "shortlist": first.get("shortlist")
})

print("\n--- SECOND REQUEST ---")
print(second["messages"][-1].content)


# Display final shortlist state
print("\n--- FINAL SHORTLIST STATE ---")
print(second.get("shortlist"))