import re
import requests
import chromadb
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_EMBED_MODEL, RAG_CONFIDENCE_THRESHOLD, CHROMA_DATA_PATH
from services.llm_service import call_ollama

class OllamaEmbeddingFunction(chromadb.EmbeddingFunction):
    def __init__(self, base_url: str, model_name: str):
        self.base_url = base_url
        self.model_name = model_name

    def __call__(self, input: list) -> list:
        embeddings = []
        for text in input:
            url = f"{self.base_url}/api/embeddings"
            payload = {"model": self.model_name, "prompt": text}
            try:
                res = requests.post(url, json=payload, timeout=15).json()
                if "embedding" in res:
                    embeddings.append(res["embedding"])
                else:
                    embeddings.append([0.0] * 768)
            except Exception as e:
                print("Ollama embedding error:", e)
                embeddings.append([0.0] * 768)
        return embeddings

client = None
custom_ef = OllamaEmbeddingFunction(base_url=OLLAMA_BASE_URL, model_name=OLLAMA_EMBED_MODEL)

def get_collection():
    global client
    if client is None:
        client = chromadb.PersistentClient(path=CHROMA_DATA_PATH)
    return client.get_collection(name="banking_faq", embedding_function=custom_ef)

def deterministic_intent(question: str):
    q = question.lower().strip()
    q = re.sub(r'[^\w\s]', '', q)
    
    greetings = {"hello", "hi", "hey", "good morning", "good evening", "good afternoon"}
    small_talk = {"what is your name", "who are you", "thanks", "thank you", "how are you"}
    out_of_scope = {"tell me a joke", "what is the weather", "write python code", "asdfghjkl", "what is the weather today"}
    known_faqs = {
        "what documents are required for a personal loan",
        "what is the fd interest rate",
        "how do i update my kyc",
        "what happens if i miss an emi payment",
        "loan documents",
        "fd rates",
        "kyc update",
        "missed emi"
    }

    if q in greetings:
        return "GENERAL_CONVERSATION", "Hello! I am your Ledger Product Assistant powered by Ollama. How can I assist you with your banking needs today?"
    if q in small_talk:
        return "GENERAL_CONVERSATION", "I am the Ledger Product Assistant. I am here to help answer your questions about our banking products, loans, and services."
    if q in out_of_scope:
        return "OUT_OF_SCOPE", "I can only help with Ledger Banking services, product details, accounts, and loan policies. Please ask a banking-related question!"
    if any(k in q for k in known_faqs):
        return "FAQ_QUERY", None

    return None, None

async def process_faq_query(question: str) -> dict:
    det_intent, det_ans = deterministic_intent(question)
    
    if det_intent == "GENERAL_CONVERSATION":
        return {"answer": det_ans, "sources": [], "confidence": 1.0, "lowConfidence": False}
    elif det_intent == "OUT_OF_SCOPE":
        return {"answer": det_ans, "sources": [], "confidence": 0.0, "lowConfidence": False}
    
    # Use deterministic intent if found, otherwise ask Ollama
    if det_intent == "FAQ_QUERY":
        llm_intent = "FAQ_QUERY"
    else:
        intent_prompt = f"""You are an intent classifier for a banking assistant.
Classify the user's message into exactly one of these intents:
1. FAQ_QUERY: Questions about banking products, services, policies, accounts, loans, credit cards.
2. UNKNOWN: Anything else. This includes genuine banking account issues (e.g., "unknown fee", "blocked account") AND out-of-scope unrelated questions (e.g., "weather", "joke").

Output strictly valid JSON:
{{"intent": "FAQ_QUERY" | "UNKNOWN"}}"""
        try:
            import json, re
            intent_res = call_ollama(intent_prompt, f"User Message: {question}", json_format=True)
            match = re.search(r'\{[\s\S]*\}', intent_res)
            if match:
                intent_res = match.group(0)
            parsed_intent = json.loads(intent_res)
            llm_intent = parsed_intent.get("intent", "UNKNOWN")
        except Exception:
            llm_intent = "UNKNOWN"

    if llm_intent == "FAQ_QUERY":
        # RAG Vector Search in ChromaDB using Ollama embeddings
        try:
            col = get_collection()
            results = col.query(query_texts=[question], n_results=4)
            
            docs = results['documents'][0] if results and results.get('documents') else []
            metas = results['metadatas'][0] if results and results.get('metadatas') else []
            distances = results['distances'][0] if results and results.get('distances') else [1.0]

            top_dist = distances[0] if len(distances) > 0 else 1.0
            confidence = max(0.0, 1.0 - top_dist)

            # Check if relevant FAQ found
            if not docs:
                return {
                    "answer": "I don't have enough verified bank policy information to answer your specific question accurately. Would you like me to raise a support ticket so your Relationship Manager can assist you?",
                    "sources": [],
                    "confidence": confidence,
                    "lowConfidence": True
                }

            sources = []
            context_str = ""
            for idx, d in enumerate(docs):
                m = metas[idx] if idx < len(metas) else {}
                title = m.get('title') or f"Doc {idx+1}"
                if title not in sources:
                    sources.append(title)
                context_str += f"\n--- Source: {title} ---\n{d}\n"

            # Generate Grounded Answer using Ollama
            system_prompt = """You are a banking product FAQ assistant.

Answer the user's question using ONLY the supplied FAQ context.

Rules:
- REQUIRED: The answer MUST be a single, short paragraph of 1-3 sentences.
- REQUIRED: Do NOT use markdown, headings, bold text, or bullet points. Just plain text.
- Do not use general knowledge.
- Do not invent information.
- If the answer is not contained in the retrieved context, state exactly: 'I couldn't find this information in the available product FAQs.'"""
            user_prompt = f"Context:\n{context_str}\n\nUser Question: {question}"

            answer_text = call_ollama(system_prompt, user_prompt, json_format=False)
            
            # Check if LLM admitted it couldn't find the answer
            if "I couldn't find this information" in answer_text:
                return {
                    "answer": "I don't have enough verified bank policy information to answer your specific question accurately. Would you like me to raise a support ticket so your Relationship Manager can assist you?",
                    "sources": [],
                    "confidence": 0.0,
                    "lowConfidence": True
                }

            return {
                "answer": answer_text,
                "sources": sources,
                "confidence": confidence,
                "lowConfidence": False
            }
        except Exception as e:
            print("RAG processing error:", e)
            return {
                "answer": "I am having trouble accessing the knowledge base at the moment. Please try again shortly.",
                "sources": [],
                "confidence": 0.0,
                "lowConfidence": True
            }
    else:
        # Intent is UNKNOWN
        issue_prompt = f"""Evaluate this message. Is it a genuine banking/customer-service issue (e.g. account problem, dispute, fee, error) or is it a casual/unrelated/out-of-scope question (e.g. weather, joke, random typing)?
Output strictly valid JSON:
{{"is_banking_issue": true | false}}"""
        try:
            import json, re
            issue_res = call_ollama(issue_prompt, f"User Message: {question}", json_format=True)
            match = re.search(r'\{[\s\S]*\}', issue_res)
            if match:
                issue_res = match.group(0)
            parsed_issue = json.loads(issue_res)
            is_issue = parsed_issue.get("is_banking_issue", False)
        except Exception:
            is_issue = False

        if is_issue:
            return {
                "answer": "I understand that you're experiencing a banking-related issue. Would you like me to raise a support ticket so your Relationship Manager can assist you?",
                "sources": [],
                "confidence": 0.0,
                "lowConfidence": True
            }
        else:
            return {
                "answer": "I can help with banking products, account information, and banking-related customer questions. Please ask me a banking-related question.",
                "sources": [],
                "confidence": 0.0,
                "lowConfidence": False
            }
