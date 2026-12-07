
from typing import Annotated, Any, Optional, TypedDict

from langgraph.graph.message import add_messages



def add_shortlist_items(current, incoming):
    """
    Merge shortlist updates without mutating existing state.

    - New products are appended.
    - Existing product quantities are added.
    - Replacement signal resets the shortlist.
    """

    # Make independent copies to avoid modifying shared state
    current = [
        dict(item) for item in (current or [])
    ]

    if incoming is None:
        return current

    # Explicit replacement/reset signal
    if (
        isinstance(incoming, list)
        and len(incoming) == 1
        and incoming[0].get("__replace__") is True
    ):
        return [
            dict(item)
            for item in incoming[0].get("items", [])
        ]

    for new_item in incoming:

        product_id = new_item.get(
            "product_id",
            new_item.get("id")
        )

        existing_item = next(
            (
                item for item in current
                if item.get(
                    "product_id",
                    item.get("id")
                ) == product_id
            ),
            None
        )

        if existing_item:
            existing_item["quantity"] = (
                existing_item.get("quantity", 1)
                + new_item.get("quantity", 1)
            )
        else:
            current.append(dict(new_item))

    return current



class AgentState(TypedDict):

    messages: Annotated[list, add_messages]

    selected_product: Optional[dict[str, Any]]

    shortlist: Annotated[
        Optional[list[dict[str, Any]]],
        add_shortlist_items
    ]
