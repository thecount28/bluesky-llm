from flask import Blueprint, request, jsonify
from bluesky_client import BlueskyFetcher
from indexer import index_handle
from llm import summarize, chat_with_context
from embeddings import embed_texts
from vectorstore import VectorStore
from db import SessionLocal, ChatSession, Message, init_db
from config import TOP_K
import json

bp = Blueprint("api", __name__)
init_db()
fetcher = BlueskyFetcher()  # no arguments needed


@bp.route("/fetch_profile", methods=["POST"])
def fetch_profile():
    data = request.json or {}
    handle = data.get("handle")
    if not handle:
        return jsonify({"error": "handle required"}), 400

    # Fetch profile + up to 100 recent posts
    profile = fetcher.get_profile(handle)
    posts = fetcher.get_posts(handle, limit=100)

    # Index posts for vector search
    indexed = index_handle(handle, posts)

    # Summarize profile using top 5 posts (dicts)
    summary = summarize(profile, posts[:5])

    db = SessionLocal()
    session = ChatSession(title=handle, handle=handle)
    db.add(session)
    db.commit()
    db.refresh(session)

    # Store all posts as system messages for full LLM context
    for p in posts:
        db.add(Message(
            session_id=session.id,
            role="system",
            content=json.dumps({
                "text": p.get("text", ""),
                "created_at": p.get("created_at")  # optional timestamp
            })
        ))

    # Store profile summary separately
    db.add(Message(
        session_id=session.id,
        role="system",
        content=json.dumps({"summary": summary})
    ))

    db.commit()

    return jsonify({
        "session_id": session.id,
        "profile": profile,
        "summary": summary,
        "indexed_chunks": indexed
    })


@bp.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    session_id = data.get("session_id")
    user_message = data.get("message")

    if not session_id or not user_message:
        return jsonify({"error": "session_id and message required"}), 400

    db = SessionLocal()
    session = db.query(ChatSession).filter_by(id=session_id).first()
    if not session:
        return jsonify({"error": "session not found"}), 404

    # Store user message
    db.add(Message(
        session_id=session.id,
        role="user",
        content=json.dumps({"text": user_message})
    ))
    db.commit()

    # Embed query + retrieve top-K context
    qvec = embed_texts([user_message])
    vs = VectorStore(dim=qvec.shape[1])
    retrieved = vs.search(qvec, top_k=TOP_K)
    retrieved_texts = [r["text"] for r in retrieved]

    # Load all messages (including system messages for full post context)
    msgs = db.query(Message).filter_by(session_id=session.id).order_by(Message.created_at).all()

    history = []
    system_context = []

    for m in msgs:
        try:
            content = json.loads(m.content)
        except Exception:
            content = {"text": m.content}

        if m.role == "system" and "text" in content:
            # Keep dict with text + created_at if available
            system_context.append({
                "text": content["text"],
                "created_at": content.get("created_at", "Unknown date")
            })
        elif m.role == "user":
            history.append({"user": content.get("text", ""), "assistant": ""})
        elif m.role == "assistant" and history:
            history[-1]["assistant"] = content.get("text", "")

    # Generate reply with all posts as system context
    reply_data = chat_with_context(
        user_message,
        retrieved_texts,
        history=history,
        system_context=system_context  # list of all posts with timestamps
    )

    # Store assistant reply
    db.add(Message(
        session_id=session.id,
        role="assistant",
        content=json.dumps({"text": reply_data.get("text", "")})
    ))
    db.commit()

    return jsonify({
        "reply": reply_data.get("text", ""),
        "retrieved": retrieved_texts,
        "system_context_count": len(system_context)
    })
