"""
Seed Phrase Generator - BIP39 Standard
Generates 23-word mnemonic phrases for wallet recovery
"""

import secrets
import hashlib
from typing import List

# BIP39 Wordlist (simplified - first 256 words for demo)
WORDLIST = [
    "abandon", "ability", "able", "about", "above", "absent", "absorb", "abstract",
    "absurd", "abuse", "access", "accident", "account", "accuse", "achieve", "acid",
    "acoustic", "acquire", "across", "act", "action", "actor", "actress", "actual",
    "adapt", "add", "addict", "address", "adjust", "admit", "adult", "advance",
    "advice", "aerobic", "affair", "afford", "afraid", "again", "age", "agent",
    "agree", "ahead", "aim", "air", "airport", "aisle", "alarm", "album",
    "alcohol", "alert", "alien", "all", "alley", "allow", "almost", "alone",
    "alpha", "already", "also", "alter", "always", "amateur", "amazing", "among",
    "amount", "amused", "analyst", "anchor", "ancient", "anger", "angle", "angry",
    "animal", "ankle", "announce", "annual", "another", "answer", "antenna", "antique",
    "anxiety", "any", "apart", "apology", "appear", "apple", "approve", "april",
    "arch", "arctic", "area", "arena", "argue", "arm", "armed", "armor",
    "army", "around", "arrange", "arrest", "arrive", "arrow", "art", "artefact",
    "artist", "artwork", "ask", "aspect", "assault", "asset", "assist", "assume",
    "asthma", "athlete", "atom", "attack", "attend", "attitude", "attract", "auction",
    "audit", "august", "aunt", "author", "auto", "autumn", "average", "avocado",
    "avoid", "awake", "aware", "away", "awesome", "awful", "awkward", "axis",
    "baby", "bachelor", "bacon", "badge", "bag", "balance", "balcony", "ball",
    "bamboo", "banana", "banner", "bar", "barely", "bargain", "barrel", "base",
    "basic", "basket", "battle", "beach", "bean", "beauty", "because", "become",
    "beef", "before", "begin", "behave", "behind", "believe", "below", "belt",
    "bench", "benefit", "best", "betray", "better", "between", "beyond", "bicycle",
    "bid", "bike", "bind", "biology", "bird", "birth", "bitter", "black",
    "blade", "blame", "blanket", "blast", "bleak", "bless", "blind", "blood",
    "blossom", "blouse", "blue", "blur", "blush", "board", "boat", "body",
    "boil", "bomb", "bone", "bonus", "book", "boost", "border", "boring",
    "borrow", "boss", "bottom", "bounce", "box", "boy", "bracket", "brain",
    "brand", "brass", "brave", "bread", "breeze", "brick", "bridge", "brief",
    "bright", "bring", "brisk", "broccoli", "broken", "bronze", "broom", "brother",
    "brown", "brush", "bubble", "buddy", "budget", "buffalo", "build", "bulb",
    "bulk", "bullet", "bundle", "bunker", "burden", "burger", "burst", "bus",
    "business", "busy", "butter", "buyer", "buzz", "cabbage", "cabin", "cable"
]


def generate_seed_phrase(word_count: int = 23) -> str:
    """
    Generate a random seed phrase

    Args:
        word_count: Number of words (default 23)

    Returns:
        Space-separated seed phrase
    """
    if word_count < 12 or word_count > 24:
        raise ValueError("Word count must be between 12 and 24")

    # Generate random words from wordlist
    words = [secrets.choice(WORDLIST) for _ in range(word_count)]

    return ' '.join(words)


def validate_seed_phrase(seed_phrase: str) -> bool:
    """
    Validate seed phrase format

    Args:
        seed_phrase: Seed phrase to validate

    Returns:
        True if valid, False otherwise
    """
    words = seed_phrase.strip().split()

    # Check word count
    if len(words) < 12 or len(words) > 24:
        return False

    # Check all words are in wordlist
    for word in words:
        if word.lower() not in WORDLIST:
            return False

    return True


def seed_to_entropy(seed_phrase: str) -> bytes:
    """
    Convert seed phrase to entropy bytes

    Args:
        seed_phrase: Seed phrase

    Returns:
        Entropy bytes
    """
    # Simple hash for demonstration
    # In production, use proper BIP39 entropy derivation
    return hashlib.sha256(seed_phrase.encode()).digest()