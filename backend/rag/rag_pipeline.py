"""RAG Pipeline usando LangChain core + ChromaDB + Ollama cuando está disponible.

Se usa LangChain para orquestar el prompt y la llamada al modelo; la búsqueda vectorial
se hace con ChromaDB local. Si algo falla, se devuelve un mensaje seguro en español.
"""

from typing import Any, Dict, List

from backend.config import get_settings


class RAGPipeline:
    """Pipeline RAG con soporte LangChain cuando esté disponible.

    - Usa LangChain `Chroma` vectorstore con una clase de embeddings que llama a Ollama
    - Usa `RetrievalQA` con `Ollama` si están disponibles
    - Fallback: llamadas HTTP directas a Ollama y consultas a chromadb
    """

    def __init__(self):
        self.settings = get_settings()
        self.use_langchain = False
        self.chroma = None
        self.retriever = None
        self.qa = None
        self._init_langchain()

    def _init_langchain(self) -> None:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_core.output_parsers import StrOutputParser
            from langchain_ollama import OllamaEmbeddings, OllamaLLM
            import chromadb

            # Inicializar Chroma local
            self._chromadb = chromadb.PersistentClient(path=self.settings.chroma_persist_dir)
            self._collection = self._chromadb.get_or_create_collection(name="unica_documents")

            # Embeddings y LLM de Ollama
            self.embedding_fn = OllamaEmbeddings(model=self.settings.embedding_model, base_url=self.settings.ollama_host)
            self.llm = OllamaLLM(model=self.settings.ollama_model, base_url=self.settings.ollama_host)

            # Prompt LangChain para mantener la orquestación con LangChain
            self.prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        "Eres un asistente de la UNICA. Responde siempre en español usando únicamente el contexto proporcionado.",
                    ),
                    (
                        "human",
                        "Contexto:\n{contexto}\n\nPregunta:\n{pregunta}",
                    ),
                ]
            )
            self.output_parser = StrOutputParser()
            self.use_langchain = True
        except ImportError as exc:
            print(f"LangChain init failed, falling back: {exc}")
            self.use_langchain = False
        except OSError as exc:
            print(f"Chroma init failed, falling back: {exc}")
            self.use_langchain = False

    def query(self, pregunta: str) -> Dict[str, Any]:
        """Procesa la pregunta y retorna respuesta y fuentes.

        Si LangChain está disponible, usa RetrievalQA; si no, intenta usar el fallback.
        """
        pregunta = (pregunta or "").strip()
        if not pregunta:
            return {
                "respuesta": "Escribe una pregunta para poder ayudarte.",
                "fuentes": [],
            }

        if self.use_langchain and getattr(self, "llm", None) and getattr(self, "prompt", None):
            try:
                docs = self._search_documents(pregunta)
                if not docs:
                    return {
                        "respuesta": (
                            "No encontré información suficiente en la base indexada para responder con precisión. "
                            "Puedes hacer scraping e indexación primero o intentar con otra pregunta."
                        ),
                        "fuentes": [],
                    }

                fuentes = []
                for d in docs:
                    md = getattr(d, "metadata", {}) or {}
                    url = md.get("url") or md.get("source") or md.get("url_source")
                    if url and url not in fuentes:
                        fuentes.append(url)

                contexto = self._build_context(docs)
                chain = self.prompt | self.llm | self.output_parser
                answer = chain.invoke({"contexto": contexto, "pregunta": pregunta})
                if not answer or not str(answer).strip():
                    return {
                        "respuesta": (
                            "No pude generar una respuesta útil con el contexto disponible. "
                            "Intenta de nuevo cuando haya más contenido indexado."
                        ),
                        "fuentes": fuentes,
                    }
                return {"respuesta": str(answer).strip(), "fuentes": fuentes}
            except (RuntimeError, ValueError):
                return {
                    "respuesta": (
                        "Hubo un problema al consultar la base de conocimiento. "
                        "La pregunta no se pudo resolver en este momento."
                    ),
                    "fuentes": [],
                }

        # Fallback: uso directo de Ollama + chromadb (si está disponible)
        try:
            return self._fallback_query(pregunta)
        except RuntimeError:
            return {
                "respuesta": (
                    "No pude procesar tu pregunta por un problema temporal del sistema. "
                    "Inténtalo de nuevo más tarde."
                ),
                "fuentes": [],
            }

    def _fallback_query(self, pregunta: str) -> Dict[str, Any]:
        """Método fallback que usa requests a Ollama y chromadb client directo si es posible."""
        try:
            import requests
            import chromadb

            # Generar embedding
            payload = {"model": self.settings.embedding_model, "prompt": pregunta, "stream": False}
            resp = requests.post(f"{self.settings.ollama_host}/api/embeddings", json=payload, timeout=30)
            resp.raise_for_status()
            embedding = resp.json().get("embedding", [])

            if not embedding:
                return {
                    "respuesta": (
                        "Todavía no hay embeddings disponibles para buscar información. "
                        "Primero hay que indexar contenido para poder responder con base documental."
                    ),
                    "fuentes": [],
                }

            # Consultar chromadb
            client = chromadb.PersistentClient(path=self.settings.chroma_persist_dir)
            collection = client.get_or_create_collection(name="unica_documents")

            if collection.count() == 0:
                return {
                    "respuesta": (
                        "La base vectorial está vacía todavía. No hay contenido indexado para responder. "
                        "Ejecuta primero el scraping y la generación de embeddings."
                    ),
                    "fuentes": [],
                }

            results = collection.query(query_embeddings=[embedding], n_results=5)

            chunks = []
            if results and results.get("documents"):
                for i, doc in enumerate(results["documents"][0]):
                    metadata = results.get("metadatas", [[]])[0][i] if results.get("metadatas") else {}
                    chunks.append({"text": doc, "url": metadata.get("url", ""), "id": results.get("ids", [[]])[0][i]})

            contexto = "\n\n---\n\n".join([f"[{c.get('url','')}]\n{c.get('text','')}" for c in chunks])

            # Generar respuesta via Ollama
            prompt = f"""Eres un asistente de la UNICA. Responde preguntas basado en el contexto proporcionado.\n\nCONTEXTO:\n{contexto}\n\nPREGUNTA:\n{pregunta}\n\nRESPUESTA:"""
            payload = {"model": self.settings.ollama_model, "prompt": prompt, "stream": False}
            resp = requests.post(f"{self.settings.ollama_host}/api/generate", json=payload, timeout=60)
            resp.raise_for_status()
            answer = resp.json().get("response", "No pude generar una respuesta.")

            if not chunks:
                return {
                    "respuesta": (
                        "No encontré coincidencias suficientes en la base de conocimiento para responder con precisión. "
                        "Prueba a indexar más páginas o reformular la pregunta."
                    ),
                    "fuentes": [],
                }

            fuentes = []
            for c in chunks:
                if c.get("url") and c.get("url") not in fuentes:
                    fuentes.append(c.get("url"))

            answer = (answer or "").strip()
            if not answer:
                answer = (
                    "No pude construir una respuesta útil con el contenido disponible. "
                    "Intenta nuevamente cuando haya más información indexada."
                )

            return {"respuesta": answer, "fuentes": fuentes}
        except RuntimeError:
            return {
                "respuesta": (
                    "No pude completar la consulta porque Ollama o la base vectorial no están disponibles ahora mismo. "
                    "Revisa que Ollama esté corriendo y que existan embeddings cargados."
                ),
                "fuentes": [],
            }

    def _search_documents(self, pregunta: str) -> List[Dict[str, Any]]:
        """Busca documentos similares usando ChromaDB directo y embeddings de Ollama."""
        try:
            import requests

            payload = {"model": self.settings.embedding_model, "prompt": pregunta, "stream": False}
            resp = requests.post(f"{self.settings.ollama_host}/api/embeddings", json=payload, timeout=30)
            resp.raise_for_status()
            embedding = resp.json().get("embedding", [])

            if not embedding:
                return []

            results = self._collection.query(query_embeddings=[embedding], n_results=5)
            docs: List[Dict[str, Any]] = []
            if results and results.get("documents"):
                for i, doc in enumerate(results["documents"][0]):
                    metadata = results.get("metadatas", [[]])[0][i] if results.get("metadatas") else {}
                    docs.append(
                        {
                            "text": doc,
                            "url": metadata.get("url", ""),
                            "id": results.get("ids", [[]])[0][i],
                        }
                    )
            return docs
        except (OSError, ValueError):
            return []

    def _build_context(self, docs: List[Dict[str, Any]]) -> str:
        """Construye un contexto legible para el prompt final."""
        partes: List[str] = []
        for doc in docs:
            partes.append(f"[{doc.get('url', 'sin_url')}]\n{doc.get('text', '')}")
        return "\n\n---\n\n".join(partes)

