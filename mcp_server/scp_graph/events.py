from rdflib import Literal, URIRef, XSD, RDF
from scp_graph.common import get_random_id, SCP, FILE_PATH, Graph

def create_event(g: Graph, title: str, description: str | None = None, absolute_date: str | None = None, relative_order: int | None = None):
    event_id = get_random_id()
    event_uri = URIRef(SCP[f"Event_{event_id}"])
    g.add((event_uri, RDF.type, SCP.Event))
    g.add((event_uri, SCP.eventName, Literal(title , datatype=XSD.string)))
    if description is not None:
        g.add((event_uri, SCP.eventDescription, Literal(description, datatype=XSD.string)))
    if absolute_date is not None:
        g.add((event_uri, SCP.absoluteDate, Literal(absolute_date, datatype=XSD.dateTime)))
    if relative_order is not None:
        g.add((event_uri, SCP.relativeOrder, Literal(relative_order, datatype=XSD.int)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Событие Event_{event_id} успешно создана.", event_id
