import chromadb


class ChromaDBClient:
    """
    Modern ChromaDB client without embedding downloads.
    Stores habits in a single collection called 'habits'.
    """

    def __init__(self):
        # Persistent store on disk
        self.client = chromadb.PersistentClient(path="chroma_store")

        # No embeddings (we just use Chroma as a simple KV-ish store)
        self.collection = self.client.get_or_create_collection(
            name="habits",
            embedding_function=None
        )

    def save(self, habit_id: str, document: str, metadata: dict):
        """
        Create a new record.
        document MUST be a string.
        """
        if not isinstance(document, str):
            document = str(document)

        self.collection.add(
            ids=[habit_id],
            documents=[document],
            metadatas=[metadata],
        )

    def update(self, habit_id: str, document: str, metadata: dict):
        """
        Update an existing record by deleting and re-adding.
        document MUST be a string (extra check is here as safety).
        """
        if not isinstance(document, str):
            document = str(document)

        # delete old record
        self.collection.delete(ids=[habit_id])

        # add updated one
        self.collection.add(
            ids=[habit_id],
            documents=[document],
            metadatas=[metadata],
        )

    def delete(self, habit_id: str):
        self.collection.delete(ids=[habit_id])

    def get_all(self):
        return self.collection.get()


db = ChromaDBClient()
