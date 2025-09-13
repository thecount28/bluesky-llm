from llm import summarize, chat_with_context

profile_text = "AI researcher & full-stack developer. Building the future of human-AI collaboration. 🤖✨ Based in Toronto."
recent_posts = [
    "Just deployed a new RAG system using vector embeddings. The retrieval quality improvements are incredible! 🚀",
    "Hot take: The biggest breakthrough in AI won't be bigger models, but better human-AI interfaces",
    "Debugging a tricky race condition in my async Python code. Sometimes the classics get you...",
    "Really impressed by the latest developments in multimodal AI. We're getting closer to true AI understanding.",
    "Coffee shop productivity hack: noise-canceling headphones + lo-fi beats + focused coding sessions ☕",
    "Working on fine-tuning a model for sentiment analysis. The data preprocessing is always the hardest part."
]

print("Testing Gemini 2.5-Flash-Lite structured output...")
print("=" * 60)

# Summarize
summary_result = summarize(profile_text, recent_posts)
print("📋 Structured Summary:")
print(summary_result)
print()

# Chat without history
user_message = "What are this person's main technical interests and expertise areas?"
chat_result = chat_with_context(user_message, recent_posts)
print("💬 Structured Chat Response:")
print(chat_result)
print()

# Chat with history
history = [
    {
        "user": "What are this person's main technical interests?", 
        "assistant": "They focus on AI research, RAG systems, vector embeddings, full-stack development, and multimodal AI."
    }
]
user_message2 = "What specific challenges or opinions do they mention?"
chat_result2 = chat_with_context(user_message2, recent_posts, history)
print("💬 Structured Chat Response with History:")
print(chat_result2)
