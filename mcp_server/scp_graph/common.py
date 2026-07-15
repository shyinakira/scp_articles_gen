import os
from random import randint
from rdflib import Graph, Namespace, RDF, URIRef

OWL = Namespace("http://www.w3.org/2002/07/owl#")
SCP = Namespace("http://example.org/scp-ontology#")
STORY_URI = URIRef("http://example.org/story")
MAIN_ONTOLOGY_URI = URIRef("http://example.org/scp-ontology")

FILE_PATH = "mcp_server/scp_graph/files/story_instance.ttl"

def load_or_init_graph() -> Graph:
    """Загружает существующий граф или инициализирует новый с привязкой префиксов."""
    g = Graph()
    g.bind("scp", SCP)
    g.bind("owl", OWL)

    if os.path.exists(FILE_PATH):
        g.parse(FILE_PATH, format="turtle")
    else:
        g.add((STORY_URI, RDF.type, OWL.Ontology))
        g.add((STORY_URI, OWL.imports, MAIN_ONTOLOGY_URI))
    return g


def clean_id(raw_id: str) -> str:
    """Очищает строку для использования в URI."""
    return raw_id.strip().replace(" ", "_").replace("-", "_")

def get_random_id() -> str:
    res = ""
    alph = "01234567890abcdef"
    for _ in range(7):
        res += alph[randint(0, len(alph) - 1)]
    return res