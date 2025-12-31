"""
Mochi Flashcards MCP Server
Complete coverage of the Mochi REST API for FastMCP Cloud deployment.
"""

import os
import httpx
from fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP(
    "Mochi Flashcards",
    instructions="Create, manage, and review Mochi flashcards. Use markdown for card content with --- to separate front and back."
)

# Configuration
MOCHI_API_URL = "https://app.mochi.cards/api"
API_KEY = os.environ.get("MOCHI_API_KEY", "")


def get_headers():
    """Get auth headers for Mochi API requests."""
    import base64
    # Mochi uses Basic auth with API key as username, empty password
    auth_string = base64.b64encode(f"{API_KEY}:".encode()).decode()
    return {
        "Authorization": f"Basic {auth_string}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


# ============== CARDS ==============

@mcp.tool()
async def list_cards(deck_id: str | None = None, limit: int = 100, bookmark: str | None = None) -> dict:
    """
    List all cards, optionally filtered by deck.
    
    Args:
        deck_id: Optional deck ID to filter cards
        limit: Maximum number of cards to return (default 100)
        bookmark: Pagination cursor from previous request
    
    Returns:
        Dictionary with 'docs' (list of cards) and optional 'bookmark' for pagination
    """
    async with httpx.AsyncClient() as client:
        params = {"limit": limit}
        if deck_id:
            params["deck-id"] = deck_id
        if bookmark:
            params["bookmark"] = bookmark
        
        response = await client.get(
            f"{MOCHI_API_URL}/cards/",
            headers=get_headers(),
            params=params
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def create_card(
    content: str,
    deck_id: str,
    template_id: str | None = None,
    tags: list[str] | None = None,
    fields: dict | None = None,
    pos: str | None = None
) -> dict:
    """
    Create a new flashcard in a deck.
    
    Args:
        content: Markdown content of the card. Use --- to separate front and back.
        deck_id: ID of the deck to add the card to
        template_id: Optional template ID to apply
        tags: Optional list of tags to add to the card
        fields: Optional dict of field values if using a template (e.g., {"name": "Field Name", "value": "Field Value"})
        pos: Optional position string for ordering within deck
    
    Returns:
        The created card object
    
    Example content:
        "What is the capital of France?\n---\nParis"
    """
    async with httpx.AsyncClient() as client:
        data = {
            "content": content,
            "deck-id": deck_id
        }
        if template_id:
            data["template-id"] = template_id
        if tags:
            data["tags"] = tags
        if fields:
            data["fields"] = fields
        if pos:
            data["pos"] = pos
        
        response = await client.post(
            f"{MOCHI_API_URL}/cards/",
            headers=get_headers(),
            json=data
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def create_cards_bulk(deck_id: str, cards: list[dict]) -> list[dict]:
    """
    Create multiple flashcards at once.
    
    Args:
        deck_id: ID of the deck to add cards to
        cards: List of card objects, each with 'content' and optional 'tags'
               Example: [{"content": "Q1\n---\nA1", "tags": ["tag1"]}, {"content": "Q2\n---\nA2"}]
    
    Returns:
        List of created card objects
    """
    results = []
    async with httpx.AsyncClient() as client:
        for card in cards:
            data = {
                "content": card["content"],
                "deck-id": deck_id
            }
            if "tags" in card:
                data["tags"] = card["tags"]
            if "template_id" in card:
                data["template-id"] = card["template_id"]
            if "fields" in card:
                data["fields"] = card["fields"]
            
            response = await client.post(
                f"{MOCHI_API_URL}/cards/",
                headers=get_headers(),
                json=data
            )
            response.raise_for_status()
            results.append(response.json())
    
    return results


@mcp.tool()
async def get_card(card_id: str) -> dict:
    """
    Get a specific card by ID.
    
    Args:
        card_id: The ID of the card to retrieve
    
    Returns:
        The card object with all its properties
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{MOCHI_API_URL}/cards/{card_id}",
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def update_card(
    card_id: str,
    content: str | None = None,
    deck_id: str | None = None,
    template_id: str | None = None,
    tags: list[str] | None = None,
    fields: dict | None = None,
    archived: bool | None = None,
    trashed: bool | None = None,
    pos: str | None = None
) -> dict:
    """
    Update an existing card.
    
    Args:
        card_id: ID of the card to update
        content: New markdown content (optional)
        deck_id: Move card to different deck (optional)
        template_id: Apply different template (optional)
        tags: Replace tags (optional)
        fields: Update field values (optional)
        archived: Archive/unarchive the card (optional)
        trashed: Move to/from trash (optional)
        pos: Update position (optional)
    
    Returns:
        The updated card object
    """
    async with httpx.AsyncClient() as client:
        data = {}
        if content is not None:
            data["content"] = content
        if deck_id is not None:
            data["deck-id"] = deck_id
        if template_id is not None:
            data["template-id"] = template_id
        if tags is not None:
            data["tags"] = tags
        if fields is not None:
            data["fields"] = fields
        if archived is not None:
            data["archived?"] = archived
        if trashed is not None:
            data["trashed?"] = trashed
        if pos is not None:
            data["pos"] = pos
        
        response = await client.post(
            f"{MOCHI_API_URL}/cards/{card_id}",
            headers=get_headers(),
            json=data
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def delete_card(card_id: str) -> dict:
    """
    Permanently delete a card.
    
    Args:
        card_id: ID of the card to delete
    
    Returns:
        Confirmation of deletion
    """
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{MOCHI_API_URL}/cards/{card_id}",
            headers=get_headers()
        )
        response.raise_for_status()
        return {"deleted": True, "card_id": card_id}


@mcp.tool()
async def archive_card(card_id: str, archive: bool = True) -> dict:
    """
    Archive or unarchive a card.
    
    Args:
        card_id: ID of the card
        archive: True to archive, False to unarchive
    
    Returns:
        The updated card object
    """
    return await update_card(card_id, archived=archive)


@mcp.tool()
async def trash_card(card_id: str, trash: bool = True) -> dict:
    """
    Move a card to trash or restore it.
    
    Args:
        card_id: ID of the card
        trash: True to trash, False to restore
    
    Returns:
        The updated card object
    """
    return await update_card(card_id, trashed=trash)


# ============== DECKS ==============

@mcp.tool()
async def list_decks(bookmark: str | None = None) -> dict:
    """
    List all decks.
    
    Args:
        bookmark: Pagination cursor from previous request
    
    Returns:
        Dictionary with 'docs' (list of decks) and optional 'bookmark'
    """
    async with httpx.AsyncClient() as client:
        params = {}
        if bookmark:
            params["bookmark"] = bookmark
        
        response = await client.get(
            f"{MOCHI_API_URL}/decks/",
            headers=get_headers(),
            params=params
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def create_deck(
    name: str,
    parent_id: str | None = None,
    sort_by: str | None = None,
    sort_by_direction: bool | None = None,
    review_reverse: bool | None = None,
    show_sides: bool | None = None,
    cards_view: str | None = None
) -> dict:
    """
    Create a new deck.
    
    Args:
        name: Name of the deck
        parent_id: Optional parent deck ID for nesting
        sort_by: Sort method ('lexicographically', 'created', etc.)
        sort_by_direction: True for ascending, False for descending
        review_reverse: Review cards in reverse order
        show_sides: Show both sides of cards
        cards_view: View mode ('list', 'grid', etc.)
    
    Returns:
        The created deck object
    """
    async with httpx.AsyncClient() as client:
        data = {"name": name}
        if parent_id:
            data["parent-id"] = parent_id
        if sort_by:
            data["sort-by"] = sort_by
        if sort_by_direction is not None:
            data["sort-by-direction"] = sort_by_direction
        if review_reverse is not None:
            data["review-reverse?"] = review_reverse
        if show_sides is not None:
            data["show-sides?"] = show_sides
        if cards_view:
            data["cards-view"] = cards_view
        
        response = await client.post(
            f"{MOCHI_API_URL}/decks/",
            headers=get_headers(),
            json=data
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_deck(deck_id: str) -> dict:
    """
    Get a specific deck by ID.
    
    Args:
        deck_id: The ID of the deck to retrieve
    
    Returns:
        The deck object with all its properties
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{MOCHI_API_URL}/decks/{deck_id}",
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def update_deck(
    deck_id: str,
    name: str | None = None,
    parent_id: str | None = None,
    archived: bool | None = None,
    trashed: bool | None = None,
    sort_by: str | None = None,
    sort_by_direction: bool | None = None
) -> dict:
    """
    Update an existing deck.
    
    Args:
        deck_id: ID of the deck to update
        name: New name (optional)
        parent_id: New parent deck ID (optional)
        archived: Archive/unarchive (optional)
        trashed: Trash/restore (optional)
        sort_by: Sort method (optional)
        sort_by_direction: Sort direction (optional)
    
    Returns:
        The updated deck object
    """
    async with httpx.AsyncClient() as client:
        data = {}
        if name is not None:
            data["name"] = name
        if parent_id is not None:
            data["parent-id"] = parent_id
        if archived is not None:
            data["archived?"] = archived
        if trashed is not None:
            data["trashed?"] = trashed
        if sort_by is not None:
            data["sort-by"] = sort_by
        if sort_by_direction is not None:
            data["sort-by-direction"] = sort_by_direction
        
        response = await client.post(
            f"{MOCHI_API_URL}/decks/{deck_id}",
            headers=get_headers(),
            json=data
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def delete_deck(deck_id: str) -> dict:
    """
    Permanently delete a deck.
    
    Args:
        deck_id: ID of the deck to delete
    
    Returns:
        Confirmation of deletion
    """
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{MOCHI_API_URL}/decks/{deck_id}",
            headers=get_headers()
        )
        response.raise_for_status()
        return {"deleted": True, "deck_id": deck_id}


# ============== TEMPLATES ==============

@mcp.tool()
async def list_templates(bookmark: str | None = None) -> dict:
    """
    List all templates.
    
    Args:
        bookmark: Pagination cursor from previous request
    
    Returns:
        Dictionary with 'docs' (list of templates) and optional 'bookmark'
    """
    async with httpx.AsyncClient() as client:
        params = {}
        if bookmark:
            params["bookmark"] = bookmark
        
        response = await client.get(
            f"{MOCHI_API_URL}/templates/",
            headers=get_headers(),
            params=params
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_template(template_id: str) -> dict:
    """
    Get a specific template by ID.
    
    Args:
        template_id: The ID of the template to retrieve
    
    Returns:
        The template object with content and field definitions
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{MOCHI_API_URL}/templates/{template_id}",
            headers=get_headers()
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def create_template(
    name: str,
    content: str,
    pos: str | None = None
) -> dict:
    """
    Create a new template.
    
    Args:
        name: Name of the template (1-64 characters)
        content: Markdown content with field placeholders like << Field name >>
        pos: Optional position string for ordering
    
    Returns:
        The created template object
    
    Example content:
        "## << Term >>\n---\n<< Definition >>"
    """
    async with httpx.AsyncClient() as client:
        data = {
            "name": name,
            "content": content
        }
        if pos:
            data["pos"] = pos
        
        response = await client.post(
            f"{MOCHI_API_URL}/templates/",
            headers=get_headers(),
            json=data
        )
        response.raise_for_status()
        return response.json()


# ============== REVIEW / DUE ==============

@mcp.tool()
async def get_due_cards(date: str | None = None) -> dict:
    """
    Get cards that are due for review.
    
    Args:
        date: ISO 8601 date string (e.g., "2025-01-15"). If omitted, uses today's date.
    
    Returns:
        Dictionary with 'cards' list containing cards due for review
    """
    async with httpx.AsyncClient() as client:
        params = {}
        if date:
            params["date"] = date
        
        response = await client.get(
            f"{MOCHI_API_URL}/due/",
            headers=get_headers(),
            params=params
        )
        response.raise_for_status()
        return response.json()


# ============== SEARCH / UTILITY ==============

@mcp.tool()
async def search_cards(query: str, deck_id: str | None = None) -> list[dict]:
    """
    Search for cards containing specific text.
    
    Args:
        query: Text to search for in card content
        deck_id: Optional deck ID to limit search scope
    
    Returns:
        List of matching cards
    """
    # Mochi doesn't have a native search endpoint, so we list and filter
    all_cards = []
    bookmark = None
    
    async with httpx.AsyncClient() as client:
        while True:
            params = {"limit": 100}
            if deck_id:
                params["deck-id"] = deck_id
            if bookmark:
                params["bookmark"] = bookmark
            
            response = await client.get(
                f"{MOCHI_API_URL}/cards/",
                headers=get_headers(),
                params=params
            )
            response.raise_for_status()
            data = response.json()
            
            # Filter cards that contain the query
            for card in data.get("docs", []):
                content = card.get("content", "").lower()
                if query.lower() in content:
                    all_cards.append(card)
            
            # Check for more pages
            bookmark = data.get("bookmark")
            if not bookmark:
                break
    
    return all_cards


@mcp.tool()
async def get_deck_stats(deck_id: str) -> dict:
    """
    Get statistics for a deck.
    
    Args:
        deck_id: ID of the deck
    
    Returns:
        Dictionary with card counts and review statistics
    """
    cards_data = await list_cards(deck_id=deck_id)
    cards = cards_data.get("docs", [])
    
    total = len(cards)
    archived = sum(1 for c in cards if c.get("archived?", False))
    
    return {
        "deck_id": deck_id,
        "total_cards": total,
        "active_cards": total - archived,
        "archived_cards": archived
    }


# Run the server
if __name__ == "__main__":
    mcp.run()
