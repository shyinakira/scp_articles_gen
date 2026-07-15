# pyright: reportAttributeAccessIssue=false
from typing import Optional
from rdflib import Graph, Namespace, URIRef
from scp_graph.common import SCP


def _format_uri(uri: str) -> str:
    """Вспомогательная функция для очистки URI до читаемого ID."""
    return str(uri).split("#")[-1]

def list_all_entities(ontology: Graph, entity_type: Optional[str] = None) -> str:
    """
    Возвращает список всех зарегистрированных сущностей.
    Если передан entity_type (например, 'Facility', 'Personnel'), фильтрует по нему.
    """
    type_filter = f"<{SCP[entity_type]}>" if entity_type else "?type"
    
    query = f"""
    PREFIX scp: <http://example.org/scp-ontology#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?s ?type ?name WHERE {{
        ?s rdf:type {type_filter} .
        OPTIONAL {{ ?s scp:scpName ?name }}
        OPTIONAL {{ ?s scp:eventName ?name }}
        # Исключаем абстрактные классы самой онтологии (TBox)
        FILTER (?s != scp:SCPObject && ?s != scp:Section)
    }}
    LIMIT 100
    """
    
    results = ontology.query(query)
    
    if not results:
        return f"Сущности типа {entity_type or 'любого'} не найдены."

    lines = [f"### Список сущностей ({entity_type or 'Все'}):"]
    for row in results:
        s_id = _format_uri(row.s)
        t_id = _format_uri(row.type) if not entity_type else entity_type
        name = f" - Имя/Заголовок: {row.name}" if row.name else ""
        lines.append(f"- **{s_id}** (Тип: {t_id}){name}")
        
    return "\n".join(lines)

def get_entity_details(ontology: Graph, entity_id: str) -> str:
    """
    Возвращает все текстовые и числовые свойства сущности (Datatype Properties).
    """
    uri = SCP[entity_id]
    
    query = f"""
    PREFIX scp: <http://example.org/scp-ontology#>
    SELECT ?p ?o WHERE {{
        <{uri}> ?p ?o .
        FILTER (isLiteral(?o))
    }}
    """
    results = ontology.query(query)
    
    if not results:
        return f"Сущность '{entity_id}' не найдена или не имеет атрибутов данных."

    lines = [f"### Детальная информация по '{entity_id}':"]
    for row in results:
        prop = _format_uri(row.p)
        val = str(row.o)
        lines.append(f"- **{prop}**: {val}")
        
    return "\n".join(lines)

def get_entity_relationships(ontology: Graph, entity_id: str) -> str:
    """
    Возвращает все связи сущности с другими объектами в графе (Object Properties).
    """
    uri = SCP[entity_id]
    
    query = f"""
    PREFIX scp: <http://example.org/scp-ontology#>
    SELECT ?p ?o ?oName WHERE {{
        <{uri}> ?p ?o .
        FILTER (isIRI(?o) && ?o != <http://example.org/scp-ontology>)
        FILTER (?p != <http://www.w3.org/1999/02/22-rdf-syntax-ns#type>)
        OPTIONAL {{ ?o scp:scpName ?oName }}
        OPTIONAL {{ ?o scp:eventName ?oName }}
    }}
    """
    results = ontology.query(query)
    
    if not results:
        return f"Связей для сущности '{entity_id}' не найдено."

    lines = [f"### Связи сущности '{entity_id}':"]
    for row in results:
        prop = _format_uri(row.p)
        target = _format_uri(row.o)
        name_hint = f" ({row.oName})" if row.oName else ""
        lines.append(f"- **{prop}** -> {target}{name_hint}")
        
    return "\n".join(lines)

def get_timeline_for_object(ontology: Graph, object_id: str) -> str:
    """
    Возвращает список событий, связанных с объектом, отсортированный по порядку/дате.
    """
    uri = SCP[f"Object_{object_id}"]
    
    query = f"""
    PREFIX scp: <http://example.org/scp-ontology#>
    SELECT ?eventId ?name ?date ?order ?desc WHERE {{
        <{uri}> scp:hasEvent ?eventId .
        ?eventId rdf:type scp:Event .
        OPTIONAL {{ ?eventId scp:eventName ?name }}
        OPTIONAL {{ ?eventId scp:absoluteDate ?date }}
        OPTIONAL {{ ?eventId scp:relativeOrder ?order }}
        OPTIONAL {{ ?eventId scp:eventDescription ?desc }}
    }} 
    ORDER BY ?order ?date
    """
    results = list(ontology.query(query))
    if not results:
        return f"В таймлайне объекта '{object_id}' пока нет зарегистрированных событий."

    lines = [f"### Хронология событий для '{object_id}':"]
    for i, row in enumerate(results, start=1):
        event_id = _format_uri(row.eventId)
        name = row.name or "Неизвестное событие"
        order_info = f"[Порядок: {row.order}] " if row.order else ""
        date_info = f"[Дата: {row.date}] " if row.date else ""
        desc = f"\n  Описание: {row.desc}" if row.desc else ""
        
        lines.append(f"{i}. **{event_id}** — {name} {order_info}{date_info}{desc}")
        
    return "\n".join(lines)

def find_entity_by_name(ontology: Graph, name_query: str) -> str:
    """
    Ищет ID сущности по фрагменту имени, номеру или описанию.
    """
    query = f"""
    PREFIX scp: <http://example.org/scp-ontology#>
    SELECT ?s ?type ?match WHERE {{
        ?s rdf:type ?type .
        {{ ?s scp:scpName ?match }} UNION
        {{ ?s scp:itemNumber ?match }} UNION
        {{ ?s scp:eventName ?match }} UNION
        {{ ?s scp:personnelDescription ?match }}
        
        FILTER (regex(str(?match), "{name_query}", "i") || regex(str(?s), "{name_query}", "i"))
        FILTER (?s != scp:SCPObject && ?s != scp:Section)
    }}
    LIMIT 10
    """
    results = ontology.query(query)
    
    if not results:
        return f"По запросу '{name_query}' ничего не найдено."

    lines = [f"### Результаты поиска по '{name_query}':"]
    for row in results:
        s_id = _format_uri(row.s)
        t_id = _format_uri(row.type)
        lines.append(f"- Найдено совпадение в: **{s_id}** (Тип: {t_id}) -> \"{row.match}\"")
        
    return "\n".join(lines)