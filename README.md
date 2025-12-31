# Mochi Flashcards MCP Server

Complete MCP server for [Mochi Cards](https://mochi.cards) with full API coverage. Built with [FastMCP](https://github.com/jlowin/fastmcp) for easy deployment to FastMCP Cloud.

## Features

### Cards
- `list_cards` - List all cards with optional deck filtering and pagination
- `create_card` - Create a new flashcard with markdown content
- `create_cards_bulk` - Create multiple cards at once
- `get_card` - Get a specific card by ID
- `update_card` - Update card content, deck, tags, etc.
- `delete_card` - Permanently delete a card
- `archive_card` - Archive/unarchive a card
- `trash_card` - Move to/from trash
- `search_cards` - Search cards by content

### Decks
- `list_decks` - List all decks
- `create_deck` - Create a new deck
- `get_deck` - Get a specific deck
- `update_deck` - Update deck properties
- `delete_deck` - Permanently delete a deck
- `get_deck_stats` - Get card counts for a deck

### Templates
- `list_templates` - List all templates
- `get_template` - Get a specific template
- `create_template` - Create a new template

### Review
- `get_due_cards` - Get cards due for review on a given date

## Deployment to FastMCP Cloud

1. Push this repo to GitHub
2. Go to [fastmcp.cloud](https://fastmcp.cloud) and sign in with GitHub
3. Create a new project and connect this repo
4. Set `MOCHI_API_KEY` as an environment variable (get your key from Mochi settings)
5. Set entrypoint to `server.py`
6. Deploy!

Your server will be available at `https://your-project.fastmcp.app/mcp`

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key
export MOCHI_API_KEY="your-api-key-here"

# Run the server
python server.py
```

## Card Content Format

Mochi uses markdown with `---` to separate front and back:

```
What is the capital of France?
---
Paris
```

## Getting Your Mochi API Key

1. Open Mochi Cards
2. Go to Settings → Account
3. Copy your API key

## License

MIT
