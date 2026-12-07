# AI Product Catalog Research Agent

## 1. Introduction

For this project, I developed an AI Product Catalog Research Agent using Python, LangChain, LangGraph and Ollama.

The main purpose of this agent is to help users search for products, retrieve product information and manage a shortlist through natural language conversations.

I wanted the agent to do more than just search for matching keywords. It should also understand what the user is looking for, handle unclear searches and ask the user to choose when there are multiple possible matches.

## 2. Features I Implemented

- **Hybrid Product Search:** I combined keyword matching and TF-IDF semantic similarity to improve search results.
- **Automatic Product Selection:** The agent automatically selects a product when the search result has sufficient confidence.
- **Clarification:** When a search has multiple possible matches, the agent presents the available choices instead of guessing.
- **Product Details:** Users can retrieve product information such as description, price, category and stock.
- **Shortlist Management:** Users can add products to their shortlist and update quantities.
- **Conversation State:** The agent maintains the selected product and shortlist information across turns.
- **Error Handling:** The agent handles invalid product IDs and invalid quantities.

## 3. Technologies Used

| Technology | How I used it |
|---|---|
| Python | Main programming language |
| LangChain | Creating the AI agent |
| LangGraph | Managing agent state and tool workflows |
| Ollama | Running the language model locally |
| Qwen3 1.7B | Language model used by the agent |
| Scikit-learn | TF-IDF and cosine similarity for product search |

## 4. Project Structure

```text
product-catalog-kit/
│
├── catalog/                 # Provided catalog service
├── data/
│   └── products.json        # Product data
│
├── eval/
│   └── queries.json         # Evaluation queries
│
├── src/
│   ├── __init__.py
│   ├── agent.py             # Agent setup and instructions
│   ├── middleware.py        # Agent middleware
│   ├── services.py          # Hybrid search implementation
│   ├── state.py             # Agent state and shortlist reducer
│   └── tools.py             # Tools available to the agent
│
├── tests/
│   └── evaluate_search.py   # Search evaluation
│
├── demos/                   # Demo recordings and transcripts
│
├── requirements.txt
└── README.md
```

## 5. Installation and Setup

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd product-catalog-kit
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install the required libraries

```bash
pip install -r requirements.txt
```

## 6. Setting Up Ollama

I decided to use Ollama because I wanted to run the language model locally instead of depending on a paid API.

First, install Ollama from:

https://ollama.com/

Then download the model:

```bash
ollama pull qwen3:1.7b
```

To check whether the model is working:

```bash
ollama run qwen3:1.7b
```

Make sure Ollama is running before using the agent.

## 7. Running the Agent

The main agent configuration is located in `src/agent.py`.

I can test the agent by running the following Python code from the project directory:

```python
from src.agent import agent

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Find me a Hex Bolt M12 x 50mm"
        }
    ]
})

print(result["messages"][-1].content)
```

Some examples of requests that the agent can handle:

- Find me a bolt.
- Find Hex Bolt M12 x 50mm.
- Show me the details of product P-0001.
- Add 5 units of product P-0001 to my shortlist.
- Show me my shortlist.

## 8. Tools I Developed

I implemented four tools for the agent:

| Tool | Purpose |
|---|---|
| `search_products` | Searches for products using my hybrid search implementation. |
| `get_product_details` | Retrieves information about a product using its ID. |
| `add_to_shortlist` | Adds a product and quantity to the shortlist. |
| `view_shortlist` | Displays the products currently in the shortlist. |

Each tool is responsible for a specific task so that the agent can perform different operations depending on the user's request.

## 9. Hybrid Search Implementation

One of the main parts of this project was improving the original product search.

The provided catalog service uses basic keyword matching. I found that some queries did not return the expected products, especially when users used alternative product names or descriptions.

To improve this, I implemented a hybrid search approach that combines:

1. Keyword matching to identify relevant product names and product codes.
2. TF-IDF and cosine similarity to compare the meaning and wording of the search query with product information.
3. Additional scoring bonuses for exact product-code matches and agreement between the two search methods.

My main scoring formula is:

`Final Score = (0.6 × Keyword Score) + (0.4 × Semantic Score)`

I also implemented confidence thresholds and score margins to help decide whether the agent should automatically select a product or ask the user for clarification.

## 10. Search Evaluation

I tested my improved search implementation using the 20 queries provided in the starter project.

The results were:

| Search implementation | Correct results | Accuracy |
|---|---:|---:|
| Original CatalogService | 10/20 | 50% |
| My Hybrid Search | 20/20 | 100% |

The improved search achieved 100% accuracy on the provided evaluation dataset.

This result is based only on those 20 test queries and does not mean that every possible product search will always be correct.

## 11. Error Handling and Testing

I also tested how the agent responds to invalid inputs.

Some of the test cases included:

- Searching for a product with multiple possible matches.
- Selecting a product after the agent requests clarification.
- Adding products to the shortlist.
- Adding the same product again and checking whether the quantities merge correctly.
- Trying to add a product using an invalid product ID.
- Trying to add a product with a quantity of zero.

These tests helped me check that the agent behaves correctly and does not update the shortlist when an invalid request is made.

## 12. Notes

I kept the original starter-kit files unchanged:

- `data/products.json`
- `catalog/service.py`
- `eval/queries.json`

All my main implementations are contained in the `src/` directory.

I used the provided catalog service as the data layer and developed the hybrid search, agent tools and state management separately.

## Author

JOSHUA