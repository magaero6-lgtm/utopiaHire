#!/usr/bin/env python3
"""
CLI runner for AI operations: indexing, searching, and answer generation.

Usage:
    python start_ai.py index [--force]      # Build or rebuild vector index
    python start_ai.py search <query>       # Search indexed documents
    python start_ai.py answer <query>       # Generate answer with citations
    python start_ai.py health                # Check Ollama connectivity
"""

import argparse
import sys
from pathlib import Path

from pipelines.retrieval import build_index, search_index, load_sample_corpus
from pipelines.answer import answer_query
from vector_store import SimpleVectorStore
from settings import AISettings
from clients import OllamaClient, OllamaUnavailable


def get_index_dir() -> Path:
    """Get the index directory path."""
    return Path(__file__).parent / "index"


def cmd_index(args):
    """Build or rebuild the vector index."""
    print("🔄 Building AI index...")
    try:
        index_dir = get_index_dir()
        index_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if index exists and --force not specified
        store = SimpleVectorStore(index_dir)
        if store.is_indexed() and not args.force:
            print("✓ Index already exists. Use --force to rebuild.")
            return 0
        
        count = build_index(index_dir)
        print(f"✓ Index built successfully with {count} documents")
        return 0
    except Exception as e:
        print(f"✗ Failed to build index: {e}", file=sys.stderr)
        return 1


def cmd_search(args):
    """Search the indexed documents."""
    if not args.query:
        print("✗ Query required", file=sys.stderr)
        return 1

    print(f"🔍 Searching for: {args.query}")
    try:
        index_dir = get_index_dir()
        store = SimpleVectorStore(index_dir)
        if not store.is_indexed():
            print("✗ Index not built. Run 'python start_ai.py index' first.", file=sys.stderr)
            return 1

        results = search_index(index_dir, args.query, top_k=args.top_k or 5)
        if not results:
            print("No results found")
            return 0

        print(f"\n📊 Found {len(results)} results:\n")
        for i, (item, score) in enumerate(results, 1):
            print(f"{i}. [ID: {item.id}] (score: {score:.3f})")
            print(f"   {item.text[:100]}...")
            if item.meta:
                print(f"   Meta: {item.meta}")
            print()

        return 0
    except Exception as e:
        print(f"✗ Search failed: {e}", file=sys.stderr)
        return 1


def cmd_answer(args):
    """Generate an AI answer with citations."""
    if not args.query:
        print("✗ Query required", file=sys.stderr)
        return 1

    print(f"🤖 Answering: {args.query}")
    try:
        index_dir = get_index_dir()
        result = answer_query(index_dir, args.query)
        
        print("\n📝 Answer:")
        print("-" * 60)
        print(result.get("answer", "No answer generated"))
        print("-" * 60)

        if result.get("citations"):
            print("\n📚 Citations:")
            for i, citation in enumerate(result["citations"], 1):
                print(f"{i}. [{citation['id']}] (score: {citation['score']:.3f})")
                print(f"   {citation['snippet']}")

        if result.get("used_model"):
            print(f"\n🧠 Model: {result['used_model']}")

        return 0
    except Exception as e:
        print(f"✗ Answer generation failed: {e}", file=sys.stderr)
        return 1


def cmd_health(args):
    """Check Ollama connectivity and status."""
    print("🏥 Checking Ollama connectivity...")
    try:
        settings = AISettings.load("ai/.env.ai")
        client = OllamaClient(settings)
        
        # Try a simple chat to verify connectivity
        res = client.chat([
            {"role": "user", "content": "Say OK"}
        ], model=settings.model, temperature=0.0, max_tokens=10)
        
        if res:
            print("✓ Ollama is running and accessible")
            print(f"  Model: {settings.model}")
            print(f"  Embedding model: {settings.embedding_model}")
            print(f"  Host: {settings.ollama_host}")
            return 0
        else:
            print("⚠ Ollama responded but with unexpected format")
            return 1

    except OllamaUnavailable as e:
        print(f"✗ Ollama package not installed: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"✗ Ollama not reachable: {e}", file=sys.stderr)
        print(f"  Make sure Ollama is running: ollama serve")
        print(f"  Host configured: {AISettings.load('ai/.env.ai').ollama_host}")
        return 1


def cmd_corpus(args):
    """Show sample corpus that will be indexed."""
    print("📚 Sample corpus:\n")
    corpus = load_sample_corpus()
    for i, doc in enumerate(corpus, 1):
        print(f"{i}. [{doc['id']}]")
        print(f"   {doc['text']}")
        if doc.get("meta"):
            print(f"   Meta: {doc['meta']}")
        print()
    print(f"Total: {len(corpus)} documents")
    return 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI utilities for indexing, searching, and answer generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python start_ai.py index                    # Build index from documents
  python start_ai.py index --force            # Force rebuild index
  python start_ai.py search "ML algorithms"   # Search indexed documents
  python start_ai.py search "Python" --top-k 3  # Get top 3 results
  python start_ai.py answer "What is ML?"     # Generate AI answer
  python start_ai.py health                   # Check Ollama status
  python start_ai.py corpus                   # Show sample corpus
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Index command
    index_parser = subparsers.add_parser("index", help="Build vector index")
    index_parser.add_argument(
        "--force",
        action="store_true",
        help="Force rebuild index even if it exists",
    )
    index_parser.set_defaults(func=cmd_index)

    # Search command
    search_parser = subparsers.add_parser("search", help="Search indexed documents")
    search_parser.add_argument("query", nargs="?", help="Query string")
    search_parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of top results to return (default: 5)",
    )
    search_parser.set_defaults(func=cmd_search)

    # Answer command
    answer_parser = subparsers.add_parser("answer", help="Generate AI answer")
    answer_parser.add_argument("query", nargs="?", help="Query string")
    answer_parser.set_defaults(func=cmd_answer)

    # Health command
    health_parser = subparsers.add_parser("health", help="Check Ollama status")
    health_parser.set_defaults(func=cmd_health)

    # Corpus command
    corpus_parser = subparsers.add_parser("corpus", help="Show sample corpus")
    corpus_parser.set_defaults(func=cmd_corpus)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    # Execute the command
    try:
        result = args.func(args)
        return result
    except KeyboardInterrupt:
        print("\n⚠ Interrupted by user", file=sys.stderr)
        return 130


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

