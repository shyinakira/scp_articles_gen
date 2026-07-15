from rdflib import Literal
from scp_graph.common import SCP, FILE_PATH, Graph, URIRef, clean_id

def link_object_org(g: Graph, object_id: str, org_id: str):
    object_uri = URIRef(SCP[f"Object_{clean_id(object_id)}"])
    org_uri = URIRef(SCP[f"Org_{org_id}"])
    g.add((object_uri, SCP.affiliatedWith, org_uri))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Объект Object_{clean_id(object_id)} связан с огранизацией {org_id}."

def link_object_facility(g: Graph, object_id: str, facility_id: str):
    object_uri = URIRef(SCP[f"Object_{clean_id(object_id)}"])
    facility_uri = URIRef(SCP[f"Org_{facility_id}"])
    g.add((object_uri, SCP.locatedIn, facility_uri))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Объект Object_{clean_id(object_id)} связан с зоной {facility_id}."

def link_object_object(g: Graph, object_id1: str, object_id2: str):
    object_uri1 = URIRef(SCP[f"Object_{clean_id(object_id1)}"])
    object_uri2 = URIRef(SCP[f"Object_{clean_id(object_id2)}"])
    g.add((object_uri1, SCP.relatedTo, object_uri2))
    g.add((object_uri2, SCP.relatedTo, object_uri1))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Объект Object_{clean_id(object_id1)} связан с объектом {clean_id(object_id2)}."

def link_object_event(g: Graph, object_id: str, event_id: str):
    object_uri = URIRef(SCP[f"Object_{clean_id(object_id)}"])
    event_uri = URIRef(SCP[f"Event_{event_id}"])
    g.add((object_uri, SCP.hasEvent, event_uri))
    g.add((event_uri, SCP.isEventOf, object_uri))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Объект Object_{clean_id(object_id)} связан с событием {event_id}."

def link_event_section(g: Graph, section: str, event_id: str, section_id: str):
    event_uri = URIRef(SCP[f"Event_{event_id}"])
    section_uri = URIRef(SCP[f"{section}_{clean_id(section_id)}"])
    g.add((event_uri, SCP.eventMentionedIn, section_uri))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Событие Event_{event_id} связано с {section} {section_id}."

def link_entity_event(g: Graph, entity_type: str, entity_id: str, event_id: str):
    entity_uri = URIRef(SCP[f"{entity_type}_{entity_id}"])
    event_uri = URIRef(SCP[f"Event_{event_id}"])
    g.add((entity_uri, SCP.mentionedInEvent, event_uri))
    g.add((event_uri, SCP.eventMentions, entity_uri))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Сущность {entity_type}_{entity_id} связана с событием {event_id}."
