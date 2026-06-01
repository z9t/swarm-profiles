# Swarm — Multi-Agent Profile System

Three Hermes agent profiles (Clim, Eva, Cass) with:
- Unique personalities drawn from ancient wisdom traditions
- Layered identity quotes that deepen over time
- Latin anchor words used naturally in conversation
- MCP server for lmbook quote injection
- Per-profile skins and aliases

## Profiles

| Profile | Domain | Latin Word | Skin |
|---------|--------|------------|------|
| Clim | Energy/Powerwall | scala | amber-gold |
| Eva | Email/Communications | diakrisis | desert-teal |
| Cass | Knowledge/lmbooks | collatio | slate-violet |

## Gateway

Soop (Gandalf) routes queries to the appropriate specialist.

## Identity System

Each profile has a SQLite identity database with quotes across 3 layers.
The `identity_oracle.py` script selects quotes based on usage depth.
Quotes span ancient Greek, Mesopotamian, Egyptian, and monastic traditions.
