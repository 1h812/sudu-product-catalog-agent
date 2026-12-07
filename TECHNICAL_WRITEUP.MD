# AI Product Catalog Research Agent – Technical Write-up

## 1. Project Overview

For this pre-task, I developed an AI Product Catalog Research Agent using Python, LangChain, LangGraph and Ollama.

The main objective was to build an agent that could search a product catalog, retrieve product information and manage a shortlist through natural language conversations.

I wanted to make the search functionality more useful than basic keyword matching. The agent should also handle unclear searches, identify the most suitable products and ask users for clarification when necessary.

I used the Qwen3 1.7B model through Ollama so that the language model could run locally without requiring a paid API.

## 2. Hybrid Product Search

One of the main challenges I encountered was improving the original product search functionality.

The provided CatalogService uses basic keyword matching. During testing, I noticed that some queries did not return the expected products, particularly when users used alternative product descriptions or product names.

To improve this, I implemented a hybrid search approach using keyword matching and TF-IDF semantic similarity.

My scoring formula is:

**Final Score = (0.6 × Keyword Score) + (0.4 × Semantic Score) + Bonuses**

I gave keyword matching a weight of 60% because exact product names and product codes are important when searching a product catalog. Semantic similarity received 40% to help identify products when users describe them differently.

I also added two scoring bonuses:
- Exact product code match: +0.25.
- Agreement bonus: +0.10 when both keyword and semantic scores meet the required conditions.

The final score is capped at 1.0.

I also implemented confidence thresholds and score margins to determine whether the agent should automatically select a product or ask the user to clarify their selection. Exact product name and code matches are also handled separately.

## 3. CatalogService Investigation

As required by the assignment, I investigated the provided CatalogService before building additional functionality on top of it.

During my investigation, I found an issue with its category filtering logic. The service calculates filtered results but does not correctly use those filtered results when returning search results.

I also observed that `search_async()` calls the synchronous search method rather than implementing a separate asynchronous search operation.

I kept the original `catalog/service.py` and `data/products.json` files unchanged, as required by the assignment. I implemented my hybrid search separately in `src/services.py`.

## 4. Agent Tools and State Management

I implemented four tools for the agent:

1. `search_products` – Searches the catalog and returns matching products.
2. `get_product_details` – Retrieves product information using its product ID.
3. `add_to_shortlist` – Adds a product and quantity to the shortlist.
4. `view_shortlist` – Displays the current shortlist.

I used LangGraph state management to maintain information across conversational turns.

The state stores the selected product and the current shortlist.

I also implemented a custom shortlist reducer. When the same product is added again, the reducer merges the quantities instead of creating another separate entry.

For example, adding 5 units of P-0001 and then another 2 units results in a total quantity of 7.

To prevent invalid products from being added, the shortlist tool checks whether the supplied product ID exists in the catalog. It also validates the requested quantity before updating the shortlist.

## 5. Evaluation Results

I evaluated my hybrid search implementation using the 20 test queries provided in the starter project.

The results were:

| Implementation | Correct Results | Accuracy |
|---|---:|---:|
| Original CatalogService | 10/20 | 50% |
| Improved Hybrid Search | 20/20 | 100% |

The hybrid search improved the evaluation accuracy from 50% to 100% on the supplied test dataset.

This result showed that combining keyword matching, semantic similarity and additional scoring bonuses helped improve the search results for the tested queries.

However, the evaluation only covers the 20 provided queries. More testing would be needed to measure performance on a larger and more varied dataset.

## 6. Testing and Error Handling

I tested the agent using different scenarios to check whether its tools and state management worked correctly.

The main test cases included:

- Searching for an exact product name.
- Searching for an ambiguous product such as a bolt.
- Selecting a product after clarification.
- Retrieving product details.
- Adding a product to the shortlist.
- Adding the same product again and checking quantity merging.
- Viewing the current shortlist.
- Attempting to add a product using an invalid product ID.
- Attempting to add a product with an invalid quantity.

The agent successfully handled these test scenarios.

## 7. Limitations and Future Improvements

Although the agent performed well on the provided evaluation queries, there are areas that I would like to improve.

Firstly, I would test the hybrid search with a larger dataset containing more product descriptions and different ways of describing the same product.

Secondly, I would improve the confidence-scoring mechanism using a larger test dataset to find more suitable thresholds.

I would also like to improve the conversation experience and make the agent's responses more consistent when handling multiple requests across different turns.

## 8. Conclusion

Through this project, I gained practical experience working with LangChain, LangGraph, local language models and hybrid search techniques.

One of the main things I learned was that building an AI agent involves more than connecting a language model to a set of tools. Search accuracy, state management, validation and handling unclear user requests are also important.

This project helped me understand how different components can work together to build a more useful AI-powered application.