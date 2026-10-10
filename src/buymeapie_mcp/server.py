from mcp.server.mcpserver import MCPServer
from buymeapie_mcp.client import BuyMeAPieClient, BuyMeAPieError

mcp = MCPServer("buymeapie")
_client: BuyMeAPieClient | None = None


def _get_client() -> BuyMeAPieClient:
    global _client
    if _client is None:
        _client = BuyMeAPieClient()
    return _client


@mcp.tool()
def list_shopping_lists() -> list[dict]:
    """Return all shopping lists with their id, name and item counts."""
    lists = _get_client().get_lists()
    return [
        {
            "id": lst["id"],
            "name": lst["name"],
            "items_not_purchased": lst.get("items_not_purchased", 0),
            "items_purchased": lst.get("items_purchased", 0),
        }
        for lst in lists
    ]


@mcp.tool()
def get_list_items(list_id: str) -> list[dict]:
    """Return all items in the given shopping list.

    Args:
        list_id: The ID of the shopping list.
    """
    items = _get_client().get_items(list_id)
    return [
        {
            "id": item["id"],
            "name": item["title"],
            "amount": item.get("amount", ""),
            "purchased": item.get("is_purchased", False),
        }
        for item in items
        if not item.get("deleted", False)
    ]


@mcp.tool()
def create_list(name: str) -> dict:
    """Create a new shopping list.

    Args:
        name: Name for the new list.
    """
    result = _get_client().create_list(name)
    return {"id": result["id"], "name": result["name"]}


@mcp.tool()
def delete_list(list_id: str) -> str:
    """Delete a shopping list.

    Args:
        list_id: The ID of the list to delete.
    """
    _get_client().delete_list(list_id)
    return f"List {list_id} deleted."


@mcp.tool()
def rename_list(list_id: str, name: str) -> dict:
    """Rename an existing shopping list.

    Args:
        list_id: The ID of the list.
        name: New name for the list.
    """
    result = _get_client().rename_list(list_id, name)
    return {"id": result["id"], "name": result["name"]}


@mcp.tool()
def add_item(list_id: str, name: str, amount: str = "") -> dict:
    """Add an item to a shopping list.

    Args:
        list_id: The ID of the shopping list.
        name: Name of the item to add.
        amount: Optional amount or quantity (e.g. "2", "500g").
    """
    result = _get_client().add_item(list_id, name, amount)
    return {
        "id": result["id"],
        "name": result["title"],
        "amount": result.get("amount", ""),
        "purchased": result.get("is_purchased", False),
    }


@mcp.tool()
def mark_item_purchased(list_id: str, item_id: str) -> str:
    """Mark an item in a shopping list as purchased.

    Args:
        list_id: The ID of the shopping list.
        item_id: The ID of the item.
    """
    client = _get_client()
    items = client.get_items(list_id)
    item = next((i for i in items if i["id"] == item_id and not i.get("deleted", False)), None)
    if item is None:
        raise BuyMeAPieError(f"Item {item_id} not found in list {list_id}")
    client.update_item(
        list_id,
        item_id,
        name=item["title"],
        amount=item.get("amount", ""),
        is_purchased=True,
    )
    return f"Item {item_id} marked as purchased."


@mcp.tool()
def update_item_amount(list_id: str, item_id: str, amount: str) -> dict:
    """Update the amount of an item in a shopping list.

    Args:
        list_id: The ID of the shopping list.
        item_id: The ID of the item.
        amount: New amount string (e.g. "3", "1kg").
    """
    client = _get_client()
    items = client.get_items(list_id)
    item = next((i for i in items if i["id"] == item_id and not i.get("deleted", False)), None)
    if item is None:
        raise BuyMeAPieError(f"Item {item_id} not found in list {list_id}")
    result = client.update_item(
        list_id,
        item_id,
        name=item["title"],
        amount=amount,
        is_purchased=item.get("is_purchased", False),
    )
    return {
        "id": result["id"],
        "name": result["title"],
        "amount": result.get("amount", ""),
        "purchased": result.get("is_purchased", False),
    }


@mcp.tool()
def delete_item(list_id: str, item_id: str) -> str:
    """Delete an item from a shopping list.

    Args:
        list_id: The ID of the shopping list.
        item_id: The ID of the item.
    """
    _get_client().delete_item(list_id, item_id)
    return f"Item {item_id} deleted from list {list_id}."


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
