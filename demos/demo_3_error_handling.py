from src.agent import agent

# Test 1: Invalid product ID
print("\n--- TEST 1: INVALID PRODUCT ID ---")

first = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Add 3 units of product P-9999 to my shortlist."
        }
    ]
})

print(first["messages"][-1].content)


# Test 2: Invalid quantity
print("\n--- TEST 2: INVALID QUANTITY ---")

second = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Add 0 units of product P-0001 to my shortlist."
        }
    ]
})

print(second["messages"][-1].content)