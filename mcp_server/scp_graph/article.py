from rdflib import Literal, RDF, URIRef, XSD
from scp_graph.common import clean_id, SCP, FILE_PATH, Graph

def create_artice(g: Graph, item_number: str):
    """
        Создать статью, связанную с SCP объектом.

        :param item_number: Номер объекта (например, "SCP-173")
    """
    safe_id = clean_id(item_number)
    obj_uri = URIRef(SCP[f"Object_{safe_id}"])
    art_uri = URIRef(SCP[f"Article_{safe_id}"])

    g.add((art_uri, RDF.type, SCP.Article))
    g.add((obj_uri, SCP.hasArticle, art_uri))
    g.add((art_uri, SCP.isArticleOf, obj_uri))

    g = g.serialize(destination=FILE_PATH, format="turtle")
    return f"Статься Article_{item_number} успешно создана."

def write_containment_procedure(g: Graph, item_number: str, text: str):
    """
        Записать условия содержания в статью объекта.

        :param item_number: Номер объекта (например, "SCP-173")
        :param text: Текст особых условий содержания объекта
    """
    safe_id = clean_id(item_number)
    art_uri = URIRef(SCP[f"Article_{safe_id}"])
    cp_uri = URIRef(SCP[f"ContainmentProcedure_{safe_id}"])

    g.add((cp_uri, RDF.type, SCP.ContainmentProcedure))
    g.add((art_uri, SCP.hasContainmentProcedure, cp_uri))
    g.add((cp_uri, SCP.containmentText, Literal(text, datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Условия содержания объекта SCP_{item_number} записаны."

def write_description(g: Graph, item_number: str, text: str):
    """
        Записать описание содержания в статью объекта.

        :param item_number: Номер объекта (например, "SCP-173")
        :param text: Текст особых описания объекта
    """
    safe_id = clean_id(item_number)
    art_uri = URIRef(SCP[f"Article_{safe_id}"])
    cp_uri = URIRef(SCP[f"Description_{safe_id}"])

    g.add((cp_uri, RDF.type, SCP.Description))
    g.add((art_uri, SCP.hasDescription, cp_uri))
    g.add((cp_uri, SCP.descriptionText, Literal(text, datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Описание объекта SCP_{item_number} записано."

def write_addendum(g: Graph, item_number: str, type: str, text: str, number: str | None = None, incidentDate: str | None = None, interviewer_id: str | None = None):

    safe_id = clean_id(item_number)
    art_uri = URIRef(SCP[f"Article_{safe_id}"])

    if type == "Addendum":
        if number is not None:
            addendum_uri = URIRef(SCP[f"Addendum_{safe_id}_{number}"])
        else:
            addendum_uri = URIRef(SCP[f"Addendum_{safe_id}"])
        g.add((addendum_uri, RDF.type, SCP.Addendum))
    elif type == "Interview":
        if number is not None:
            addendum_uri = URIRef(SCP[f"Interview_{safe_id}_{number}"])
        else:
            addendum_uri = URIRef(SCP[f"Interview_{safe_id}"])
        g.add((addendum_uri, RDF.type, SCP.Interview))
        if interviewer_id is not None:
            interviewer_uri = URIRef(SCP[f"Person_{clean_id(interviewer_id)}"])
            g.add((addendum_uri, SCP.interviewedBy, interviewer_uri))
    elif type == "Experiment":
        if number is not None:
            addendum_uri = URIRef(SCP[f"Experiment_{safe_id}_{number}"])
        else:
            addendum_uri = URIRef(SCP[f"Experiment_{safe_id}"])
        g.add((addendum_uri, RDF.type, SCP.Experiment))
        obj_uri = URIRef(SCP[f"Object_{safe_id}"])
        g.add((obj_uri, SCP.participatesIn, addendum_uri))
    elif type == "Incident":
        if number is not None:
            addendum_uri = URIRef(SCP[f"Incident_{safe_id}_{number}"])
        else:
            addendum_uri = URIRef(SCP[f"Incident_{safe_id}"])
        g.add((addendum_uri, RDF.type, SCP.Incident))
        g.add((addendum_uri, SCP.incidentDate, Literal(incidentDate, datatype=XSD.dateTime)))
        obj_uri = URIRef(SCP[f"Object_{safe_id}"])
        g.add((obj_uri, SCP.participatesIn, addendum_uri))
    else:
        return f"Неизвестный тип описания - {type}"

    g.add((art_uri, SCP.hasAddendum, addendum_uri))
    g.add((addendum_uri, SCP.addendumText, Literal(text, datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Дополнение объекта SCP_{item_number} записано."
