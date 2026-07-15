import os
from typing import Optional
from mcp.server.fastmcp import FastMCP
from rdflib import Graph, Namespace, RDF, URIRef

import scp_graph.article
import scp_graph.entities
import scp_graph.events
import scp_graph.entity_relations
import scp_graph.reading

OWL = Namespace("http://www.w3.org/2002/07/owl#")
SCP = Namespace("http://example.org/scp-ontology#")
STORY_URI = URIRef("http://example.org/story")
MAIN_ONTOLOGY_URI = URIRef("http://example.org/scp-ontology")

FILE_PATH = "mcp_server/scp_graph/files/story_instance.ttl"

def load_or_init_graph() -> Graph:

    g = Graph()
    g.bind("scp", SCP)
    g.bind("owl", OWL)

    if os.path.exists(FILE_PATH):
        g.parse(FILE_PATH, format="turtle")
    else:
        g.add((STORY_URI, RDF.type, OWL.Ontology))
        g.add((STORY_URI, OWL.imports, MAIN_ONTOLOGY_URI))
    return g

ontology = load_or_init_graph()

mcp = FastMCP("Scp-Ontology-MCP-Server")

@mcp.tool()
def create_new_scp_object(
    item_number: str,
    scp_name: str,
    object_class: str,
    subclass_type: str,
    intelligence: bool | None = None,
    canSpeak: bool | None = None,
    heightCm: float | None = None,
    weightKg: float | None = None,
    activationMethod: str | None = None,
    locationAddress: str | None = None
) -> str:
    """Регистрирует новый SCP-объект в онтологии.

    :param item_number: Номер (например, "SCP-173")
    :param scp_name: Прозвище (например, "Скульптура")
    :param object_class: Класс содержания (Safe, Euclid, Keter, Thaumiel, Neutralized, Explained)
    :param subclass_type: Подкласс (LivingEntity, Artifact, Location, MemeHazard, Phenomenon, Other)
    :param intelligence: Наличие интеллекта (только у LivingEntity)
    :param canSpeak: Умение говорить (только у LivingEntity)
    :param heightCm: Высота в сантиметрах (только у LivingEntity)
    :param weightKg: Вес в килограммах (только у LivingEntity)
    :param activationMethod: Способ активации объекта (только у Artifact)
    :param locationAddress: Место нахождения или адрес объекта (только у Location)
    """


    params = {
        "intelligence": intelligence,
        "canSpeak": canSpeak,
        "heightCm": heightCm,
        "weightKg": weightKg,
        "activationMethod": activationMethod,
        "location": locationAddress
    }
    res = scp_graph.entities.register_scp_object(
        ontology,
        item_number,
        scp_name,
        object_class,
        subclass_type,
        **params
    )
    return res

@mcp.tool()
def create_new_personell_character(
    personnel_id: str,
    personnel_name: str,
    role_class: str,
    description: Optional[str] = None
) -> str:
    """Регистрирует сотрудника Фонда.

    :param personnel_id: Уникальный ID (например, "dr_clef", "agent_strelnikov", "d_9341")
    :param personnel_name: Имя или позывной (например, "Доктор Альто Клеф", "D-9341")
    :param role_class: Подкласс персонала (Researcher, Agent, DClass, O5, Personnel)
    :param description: Краткая характеристика сотрудника
    """
    res = scp_graph.entities.register_personnel(ontology, personnel_id, personnel_name, role_class, description=description)
    return res

@mcp.tool()
def create_new_facility(
    facility_id: str,
    facility_name: str,
    location: str,
) -> str:
    """Регистрирует Зону/Участок содержания Фонда.

    :param facility_id: Уникальный ID (например, "site_19", "area_12")
    :param facility_name: Полное название (например, "Зона 19", "Участок 12")
    :param address_or_location: Географическое положение или описание скрытия
    """

    res = scp_graph.entities.register_facility(ontology, facility_id, facility_name, location)
    return res

@mcp.tool()
def create_new_organization(
    org_id: str,
    org_name: str,
) -> str:
    """Регистрирует Связанную Организацию (СОб / GoI).

    :param org_id: Уникальный ID (например, "goc", "serpents_hand", "mc_and_d")
    :param org_name: Название (например, "Глобальная Оккультная Коалиция", "Длань Змея")
    :param description: Краткое описание деятельности/целей
    """

    res = scp_graph.entities.register_organization(ontology, org_id, org_name)
    return res

@mcp.tool()
def create_objects_article(item_number: str):
    """
        Создать статью, связанную с SCP объектом.

        :param item_number: Номер объекта (например, "SCP-173")
    """

    res = scp_graph.article.create_artice(ontology, item_number)
    return res

@mcp.tool()
def create_objects_containment_procedure(item_number: str, text: str):
    """
        Записать условия содержания в статью объекта.

        :param item_number: Номер объекта (например, "SCP-173")
        :param text: Текст особых условий содержания объекта
    """

    res = scp_graph.article.write_containment_procedure(ontology, item_number, text)
    return res

@mcp.tool()
def create_objects_description(item_number: str, text: str):
    """
        Записать описание содержания в статью объекта.

        :param item_number: Номер объекта (например, "SCP-173")
        :param text: Текст особых описания объекта
    """

    res = scp_graph.article.write_description(ontology, item_number, text)
    return res

@mcp.tool()
def create_addendum(item_number: str, type: str, text: str, number: str | None = None, incidentDate: str | None = None, interviewer_id: str | None = None):
    """
        Записать описание содержания в статью объекта.

        :param item_number: Номер объекта (например, "SCP-173")
        :param type: Тип дополнения объекта (Addendum, Interview, Experiment, Incident)
        :param text: Текст дополнения объекта
        :param number: Порядковый номер дополнения КОНКРЕТНОГО типа, используятся для создания URI в онтологии, например (Incident_SCP_1111_1, Incident_SCP_1111_2, Experiment_SCP_1111_1 и т.д.)
        :param incidentDate: Дата инцидента, если тип дополнения Incident
        :param interviewer_id: Id персонажа, который проводит интервью (dr_clef, agent_smith и т.п.), если тип дополнения Interview
    """

    res = scp_graph.article.write_addendum(ontology, item_number, type, text, number, incidentDate, interviewer_id)
    return res

@mcp.tool()
def create_event(title: str, description: str, absolute_date: str, relative_order: int):
    """
        Записать новое значимое событие, которое так или иначе описано или упомянуто в статье.

        :param title: Заголовок, кратко описывающий событие
        :param description: Более подробное описание события для понимания контекста. Необязательный параметр
        :param absolute_date: Дата события во вселенной в формате YYYY-MM-DDThh:mm:ss, указывать только если дата события известна по тексту.
        :param relative_order: Относительный порядок события, в списке остальных событий рассказа. Указывать только если известен из текста.
            Соответственно, отсортированы по порядку должны быть только те события, у которых этот порядок известен.
            Например, если есть 5 событий, а относительный порядок явно понятен только у трех, то каждому из "понятных" событий
            В этом параметре должен быть присвоен номер от 1 до 3.
    """

    res = scp_graph.events.create_event(ontology, title, description, absolute_date, relative_order)
    return res

@mcp.tool()
def connect_object_with_organization(object_id: str, org_id: str):
    """
        Устновить связь SCP Объекта "Связан с" с какой-либо организацией

        :param object_id: Id SCP Объекта в онтологии (Например SCP_173)
        :param org_id: Id организации в онтологии (Например goc)
    """

    res = scp_graph.entity_relations.link_object_org(ontology, object_id, org_id)
    return res

@mcp.tool()
def connect_object_with_facility(object_id: str, facility_id: str):
    """
        Устновить связь SCP Объекта "Размещен в" с Зоной Организации

        :param object_id: Id SCP Объекта в онтологии (Например SCP_173)
        :param facility_id: Id зоны содержания в онтологии (Например zone_43)
    """

    res = scp_graph.entity_relations.link_object_facility(ontology, object_id, facility_id)
    return res

@mcp.tool()
def connect_object_with_object(object_id1: str, object_id2: str):
    """
        Устновить связь SCP Объекта "Связан с" с другим SCP Объектом
        !!ВАЖНО!! Статья может быть ТОЛЬКО у ОДНОГО SCP объекта в онтологии

        :param object_id1: Id Основного SCP Объекта в онтологии (Например SCP_173)
        :param object_id2: Id Связанного SCP Объекта в онтологии (Например SCP_096)
    """

    res = scp_graph.entity_relations.link_object_object(ontology, object_id1, object_id2)
    return res

@mcp.tool()
def connect_object_with_event(object_id: str, event_id: str):
    """
        Устновить связь SCP Объекта "Имеет событие" событием и обратную связь события "является событием объекта" с SCP Объектом

        :param object_id: Id SCP Объекта в онтологии (Например SCP_173)
        :param event_id: Id События в онтологии (Например 312f4gg)
    """

    res = scp_graph.entity_relations.link_object_event(ontology, object_id, event_id)
    return res

@mcp.tool()
def connect_event_with_article_section(section: str, event_id: str, section_id: str):
    """
        Устновить связь события "описано/упомянуто в" с разделом статьи в котором описан или упомянается событие.

        :param section: Тип раздела, в котором описано/упомянается событие ("ContainmentProcedure", "Description", "Addendum")
        :param event_id: Id События в онтологии (Например 312f4gg)
        :param section_id: Id раздела статьи (Например SCP_173)
    """

    res = scp_graph.entity_relations.link_event_section(ontology, section, event_id, section_id)
    return res

@mcp.tool()
def connect_entity_with_event(entity_type: str, entity_id: str, event_id: str):

    """
        Устновить связь События "событие упомянает" с сущностью онтологии и обратную связь сущности "упомянается в событии" с событием

        :param entity_type: Тип сущности ("Person", "Facility", "Organization")
        :param entity_id: Id Сущности в онтологии (Например SCP_173, dr_clef и т.д.)
        :param event_id: Id События в онтологии (Например 312f4gg)
    """
    res = scp_graph.entity_relations.link_entity_event(ontology, entity_type, entity_id, event_id)
    return res

@mcp.tool()
def read_list_all_entities(entity_type: Optional[str] = None) -> str:

    """
    Возвращает список всех зарегистрированных сущностей в базе Фонда.

    :param entity_type: (Необязательно) Точный тип для фильтрации. Возможные значения: "SCPObject", "LivingEntity", "Event", "Personnel", "Facility", "Organization".
    """
    return scp_graph.reading.list_all_entities(ontology, entity_type)

@mcp.tool()
def read_entity_details(entity_id: str) -> str:

    """
    Возвращает конкретные атрибуты сущности (параметры, текст, даты, классы).

    :param entity_id: Внутренний ID сущности (например, "SCP_173", "dr_clef").
    """
    return scp_graph.reading.get_entity_details(ontology, entity_id)

@mcp.tool()
def read_entity_relationships(entity_id: str) -> str:

    """
    Возвращает связи сущности с другими объектами (кто где работает, кто с чем связан).

    :param entity_id: Внутренний ID сущности в онтологии.
    """
    return scp_graph.reading.get_entity_relationships(ontology, entity_id)

@mcp.tool()
def read_timeline(object_id: str) -> str:

    """
    Восстанавливает хронологию событий конкретного SCP объекта, упорядоченную по времени или логике сюжета.

    :param object_id: Внутренний ID объекта (например, "SCP_173").
    """
    return scp_graph.reading.get_timeline_for_object(ontology, object_id)

@mcp.tool()
def read_find_by_name(name_query: str) -> str:

    """
    Помогает найти внутренний ID (entity_id) сущности по фрагменту ее имени, номера или описания.
    Используйте этот инструмент, если не знаете точный ID для других инструментов чтения.

    :param name_query: Фрагмент текста для поиска (например, "173", "Клеф", "Скульптура").
    """
    return scp_graph.reading.find_entity_by_name(ontology, name_query)

if __name__ == "__main__":
    mcp.run()
