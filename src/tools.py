
import json
from typing import Annotated, Optional

from langchain_core.messages import ToolMessage
from langchain_core.tools import tool, InjectedToolCallId
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from catalog.service import CatalogService, ProductNotFound
from src.services import HybridProductSearch


# --------------------------------------------------
# INITIALISE SERVICES
# --------------------------------------------------

catalog = CatalogService()
product_search = HybridProductSearch()

# Search confidence settings
CONFIDENCE_THRESHOLD = 0.35
CONFIDENCE_MARGIN = 0.08

# Maximum tool response size
MAX_RESULT_LENGTH = 1900


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def bounded_json(data, max_length=MAX_RESULT_LENGTH):
    """
    Convert data to JSON while keeping the result
    within the required character limit.
    """

    result = json.dumps(data, ensure_ascii=False)

    if len(result) <= max_length:
        return result

    return json.dumps({
        "status": "truncated",
        "message": "The result is too large. Please narrow your request."
    })


def make_command(tool_name, content, tool_call_id, updates=None):
    """
    Return a Command that updates agent state
    and records the corresponding tool response.
    """

    update_data = updates or {}

    update_data["messages"] = [
        ToolMessage(
            content=content,
            name=tool_name,
            tool_call_id=tool_call_id
        )
    ]

    return Command(update=update_data)


# --------------------------------------------------
# TOOL 1: SEARCH PRODUCTS
# --------------------------------------------------

@tool
def search_products(
    query: str,
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> Command:
    """
    Search the product catalogue using hybrid keyword
    and semantic search.

    Automatically selects a product when confidence
    is high. Otherwise, asks the user to clarify
    which product they mean.
    """

    if not query or not query.strip():
        return make_command(
            "search_products",
            bounded_json({
                "status": "error",
                "message": "Please provide a product name or description."
            }),
            tool_call_id
        )

    results = product_search.hybrid_search(
        query.strip(),
        limit=5
    )

    # No matching products
    if not results:

        return make_command(
            "search_products",
            bounded_json({
                "status": "no_results",
                "message": (
                    "Sorry, I couldn't find a matching product. "
                    "Try another product name, code, or description."
                ),
                "available_categories": catalog.list_categories()
            }),
            tool_call_id
        )

    top_result = results[0]

    top_score = top_result["final_score"]

    second_score = (
        results[1]["final_score"]
        if len(results) > 1
        else 0.0
    )

    score_margin = top_score - second_score

    # Check for an exact product name or code match
    top_product = top_result["product"]

    normalized_query = product_search.normalize_text(query)

    exact_name_match = (
        normalized_query
        == product_search.normalize_text(top_product["name"])
    )

    exact_code_match = (
        normalized_query
        == product_search.normalize_text(top_product["code"])
    )

    # Check whether the best result is sufficiently reliable
    high_confidence = (
        exact_name_match
        or exact_code_match
        or (
            top_score >= CONFIDENCE_THRESHOLD
            and (
                len(results) == 1
                or score_margin >= CONFIDENCE_MARGIN
            )
        )
    )

    # --------------------------------------------------
    # HIGH CONFIDENCE: AUTO SELECT
    # --------------------------------------------------

    if high_confidence:

        product = top_result["product"]

        response = {
            "status": "auto_selected",
            "message": "A high-confidence product match was found.",
            "product": {
                "id": product["id"],
                "name": product["name"],
                "category": product["category"],
                "price": product["price"],
                "currency": product["currency"],
                "uom": product["uom"]
            },
            "confidence_score": round(top_score, 3)
        }

        return make_command(
            "search_products",
            bounded_json(response),
            tool_call_id,
            updates={
                "selected_product": product
            }
        )

    # --------------------------------------------------
    # LOW CONFIDENCE: ASK FOR CLARIFICATION
    # --------------------------------------------------

    choices = []

    for result in results:

        product = result["product"]

        choices.append({
            "id": product["id"],
            "name": product["name"],
            "category": product["category"],
            "price": product["price"],
            "currency": product["currency"],
            "uom": product["uom"],
            "confidence_score": round(
                result["final_score"], 3
            )
        })

    response = {
        "status": "needs_clarification",
        "question": (
            "I found several possible matches. "
            "Which product would you like?"
        ),
        "choices": choices
    }

    return make_command(
        "search_products",
        bounded_json(response),
        tool_call_id
    )


# --------------------------------------------------
# TOOL 2: GET PRODUCT DETAILS
# --------------------------------------------------

@tool
def get_product_details(
    product_id: str,
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> Command:
    """
    Retrieve complete information about a product
    using its actual catalogue product ID.
    """

    try:

        product = catalog.get_product(product_id)

        response = {
            "status": "success",
            "product": product
        }

        return make_command(
            "get_product_details",
            bounded_json(response),
            tool_call_id,
            updates={
                "selected_product": product
            }
        )

    except ProductNotFound:

        return make_command(
            "get_product_details",
            bounded_json({
                "status": "error",
                "message": (
                    f"Product ID '{product_id}' does not exist "
                    "in the catalogue."
                )
            }),
            tool_call_id
        )


# --------------------------------------------------
# TOOL 3: ADD TO SHORTLIST
# --------------------------------------------------

@tool
def add_to_shortlist(
    product_id: str,
    quantity: int,
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> Command:
    """
    Add a verified catalogue product to the shortlist.

    Quantity must be a positive integer.

    If the product already exists in the shortlist,
    its quantity will be added to the existing quantity.
    """

    # Validate quantity
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        return make_command(
            "add_to_shortlist",
            bounded_json({
                "status": "error",
                "message": "Quantity must be a whole number."
            }),
            tool_call_id
        )

    if quantity <= 0:

        return make_command(
            "add_to_shortlist",
            bounded_json({
                "status": "error",
                "message": "Quantity must be greater than zero."
            }),
            tool_call_id
        )

    # Verify product ID against the actual catalogue
    try:

        product = catalog.get_product(product_id)

    except ProductNotFound:

        return make_command(
            "add_to_shortlist",
            bounded_json({
                "status": "error",
                "message": (
                    f"Cannot add product '{product_id}'. "
                    "This ID does not exist in the catalogue."
                )
            }),
            tool_call_id
        )

    # Prepare shortlist item
    shortlist_item = {
        "product_id": product["id"],
        "name": product["name"],
        "quantity": quantity
    }

    response = {
        "status": "success",
        "message": (
            f"Added {quantity} x {product['name']} "
            "to the shortlist."
        ),
        "product_id": product["id"],
        "quantity_added": quantity
    }

    # The shortlist reducer handles merging quantities
    return make_command(
        "add_to_shortlist",
        bounded_json(response),
        tool_call_id,
        updates={
            "shortlist": [shortlist_item]
        }
    )


# --------------------------------------------------
# TOOL 4: VIEW SHORTLIST
# --------------------------------------------------

@tool
def view_shortlist(
    shortlist: Annotated[
        Optional[list[dict]],
        InjectedState("shortlist")
    ]
) -> str:
    """
    Display all products currently saved in the
    user's shortlist, including their quantities.
    """

    shortlist = shortlist or []

    if not shortlist:

        return bounded_json({
            "status": "empty",
            "message": "Your shortlist is currently empty."
        })

    total_products = len(shortlist)

    total_quantity = sum(
        item.get("quantity", 1)
        for item in shortlist
    )

    response = {
        "status": "success",
        "total_unique_products": total_products,
        "total_quantity": total_quantity,
        "shortlist": shortlist
    }

    result = bounded_json(response)

    if len(result) > MAX_RESULT_LENGTH:
        return bounded_json({
            "status": "truncated",
            "total_unique_products": total_products,
            "total_quantity": total_quantity,
            "message": (
                "The shortlist is too large to display completely. "
                "Please narrow your request."
            )
        })

    return result


# --------------------------------------------------
# AVAILABLE AGENT TOOLS
# --------------------------------------------------

tools = [
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist
]
