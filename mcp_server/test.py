import os
from rdflib import Graph, Namespace, RDF, URIRef
from scp_graph.common import FILE_PATH
import scp_graph.article, scp_graph.entities, scp_graph.events, scp_graph.entity_relations, scp_graph.reading

OWL = Namespace("http://www.w3.org/2002/07/owl#")
SCP = Namespace("http://example.org/scp-ontology#")
STORY_URI = URIRef("http://example.org/story")
MAIN_ONTOLOGY_URI = URIRef("http://example.org/scp-ontology")

def load_or_init_graph() -> Graph:
    g = Graph()
    g.bind("scp", SCP)
    g.bind("owl", OWL)

    if os.path.exists(FILE_PATH):
        print("parse graph")
        g.parse(FILE_PATH, format="turtle")
    else:
        g.add((STORY_URI, RDF.type, OWL.Ontology))
        g.add((STORY_URI, OWL.imports, MAIN_ONTOLOGY_URI))
    g.serialize(FILE_PATH, format="turtle")
    return g

ontology = load_or_init_graph()
print(ontology.qname)
scp_number = "SCP-1111"
scp_graph.entities.register_scp_object(
    ontology,
    scp_number,
    "Тест",
    "Euclid",
    "LivingEntity",
    kwargs = {
        "intelligence": True,
        "canSpeak": True,
        "heightCm": 167.1,
        "weightKg": 64.6,
    }
)

res = scp_graph.entities.register_personnel(ontology, "dr_clef", "Доктор Клеф", "Researcher", "Рядовой научный сотрудник")
res = scp_graph.entities.register_organization(ontology, "fls_dg", "Церковь разбитого Бога")
res = scp_graph.entities.register_facility(ontology, "site_10", "Зона 10")

scp_graph.article.create_artice(ontology, scp_number)
scp_graph.article.write_containment_procedure(ontology, scp_number, "Тест")
scp_graph.article.write_description(ontology, scp_number, "Тест")
scp_graph.article.write_addendum(ontology, scp_number, "Interview", "Тест", interviewer_id="dr_clef")

res, event_id = scp_graph.events.create_event(ontology, "Unbelivable event", "Это невероятно!", "2026-07-13T10:10:10", 1)
res = scp_graph.entity_relations.link_object_event(ontology, scp_number, event_id)
res = scp_graph.entity_relations.link_entity_event(ontology, "Person", "dr_clef", event_id)
res = scp_graph.entity_relations.link_event_section(ontology, "Description", event_id, scp_number)
res = scp_graph.entity_relations.link_object_org(ontology, scp_number, "fls_dg")
res = scp_graph.entity_relations.link_object_facility(ontology, scp_number, "site_10")

res = scp_graph.reading.list_all_entities(ontology)
print(res)

res = scp_graph.reading.get_timeline_for_object(ontology, "SCP_1111")
print(res)