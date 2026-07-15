from typing import Optional
from rdflib import Literal, RDF, URIRef, XSD
from scp_graph.common import clean_id, SCP, FILE_PATH, Graph


def register_scp_object(
    g: Graph,
    item_number: str,
    scp_name: str,
    object_class: str,
    subclass_type: str,
    **kwargs,
) -> str:
    """Регистрирует новый SCP-объект в онтологии.

    :param item_number: Номер (например, "SCP-173")
    :param scp_name: Прозвище (например, "Скульптура")
    :param object_class: Класс содержания (Safe, Euclid, Keter, Thaumiel, Neutralized, Explained)
    :param subclass_type: Подкласс (LivingEntity, Artifact, Location, MemeHazard, Phenomenon, Other)
    :param kwargs: Физические параметры (intelligence, canSpeak, heightCm, weightKg, activationMethod)
    """
    if (URIRef(f"http://example.org/scp-ontology#{item_number}"), None, None) in g:
        return "Сущность уже существует, пропускаю создание."
    valid_classes = {"Safe", "Euclid", "Keter", "Thaumiel", "Neutralized", "Explained"}
    if object_class not in valid_classes:
        return f"Ошибка: Невалидный класс содержания '{object_class}'."

    valid_subclasses = {"LivingEntity", "Artifact", "Location", "MemeHazard", "Phenomenon", "Other"}
    if subclass_type not in valid_subclasses:
        return f"Ошибка: Класс '{subclass_type}' не существует в онтологии."

    safe_id = clean_id(item_number)
    obj_uri = URIRef(SCP[f"Object_{safe_id}"])

    if (obj_uri, RDF.type, None) in g:
        return f"Ошибка: Объект {item_number} уже зарегистрирован."

    g.add((obj_uri, RDF.type, SCP[subclass_type]))
    g.add((obj_uri, SCP.itemNumber, Literal(item_number, datatype=XSD.string)))
    g.add((obj_uri, SCP.scpName, Literal(scp_name, datatype=XSD.string)))
    g.add((obj_uri, SCP.objectClass, Literal(object_class, datatype=XSD.string)))

    if subclass_type == "LivingEntity":
        if "intelligence" in kwargs:
            g.add((obj_uri, SCP.intelligence, Literal(bool(kwargs["intelligence"]), datatype=XSD.boolean)))
        if "canSpeak" in kwargs:
            g.add((obj_uri, SCP.canSpeak, Literal(bool(kwargs["canSpeak"]), datatype=XSD.boolean)))
        if "heightCm" in kwargs:
            g.add((obj_uri, SCP.heightCm, Literal(float(kwargs["heightCm"]), datatype=XSD.float)))
        if "weightKg" in kwargs:
            g.add((obj_uri, SCP.weightKg, Literal(float(kwargs["weightKg"]), datatype=XSD.float)))

    elif subclass_type == "Artifact" and "activationMethod" in kwargs:
        g.add((obj_uri, SCP.activationMethod, Literal(str(kwargs["activationMethod"]), datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Объект {item_number} ({scp_name}) успешно зарегистрирован."


def register_personnel(
    g: Graph,
    personnel_id: str,
    personnel_name: str,
    role_class: str,
    description: Optional[str] = None
):
    """Регистрирует сотрудника Фонда.

    :param personnel_id: Уникальный ID (например, "dr_clef", "agent_strelnikov", "d_9341")
    :param personnel_name: Имя или позывной (например, "Доктор Альто Клеф", "D-9341")
    :param role_class: Подкласс персонала (Researcher, Agent, DClass, O5, Personnel)
    :param description: Краткая характеристика сотрудника
    """
    valid_roles = {"Researcher", "Agent", "DClass", "O5", "Personnel"}
    if role_class not in valid_roles:
        return f"Ошибка: Невалидный класс персонала '{role_class}'. Допустимые: {valid_roles}"

    safe_id = clean_id(personnel_id)
    person_uri = URIRef(SCP[f"Person_{safe_id}"])

    if (person_uri, RDF.type, None) in g:
        return f"Ошибка: Сотрудник с ID '{personnel_id}' уже существует."

    g.add((person_uri, RDF.type, SCP[role_class]))
    g.add((person_uri, SCP.personnelDescription, Literal(f"{personnel_name} {description or ""}", datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Сотрудник '{personnel_name}' ({role_class}) успешно создан с ID: Person_{safe_id}."


def register_facility(
    g: Graph,
    facility_id: str,
    facility_name: str,
    address_or_location: Optional[str] = None
):
    """Регистрирует Зону/Участок содержания Фонда.

    :param facility_id: Уникальный ID (например, "site_19", "area_12")
    :param facility_name: Полное название (например, "Зона 19", "Участок 12")
    :param address_or_location: Географическое положение или описание скрытия
    """
    safe_id = clean_id(facility_id)
    facility_uri = URIRef(SCP[f"Facility_{safe_id}"])

    if (facility_uri, RDF.type, None) in g:
        return f"Ошибка: Зона/Объект с ID '{facility_id}' уже существует."

    g.add((facility_uri, RDF.type, SCP.Facility))

    # Записываем текстовое имя/описание
    if address_or_location:
        desc = f"{facility_name} ({address_or_location})"
    else:
        desc = facility_name

    g.add((facility_uri, SCP.personnelDescription, Literal(desc, datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Зона содержания '{facility_name}' зарегистрирована (ID: Facility_{safe_id})."


def register_organization(
    g: Graph,
    org_id: str,
    org_name: str,
):
    """Регистрирует Связанную Организацию (СОб / GoI).

    :param org_id: Уникальный ID (например, "goc", "serpents_hand", "mc_and_d")
    :param org_name: Название (например, "Глобальная Оккультная Коалиция", "Длань Змея")
    :param description: Краткое описание деятельности/целей
    """
    safe_id = clean_id(org_id)
    org_uri = URIRef(SCP[f"Org_{safe_id}"])

    if (org_uri, RDF.type, None) in g:
        return f"Ошибка: Организация с ID '{org_id}' уже существует."

    g.add((org_uri, RDF.type, SCP.Organization))

    g.add((org_uri, SCP.personnelDescription, Literal(org_name, datatype=XSD.string)))

    g.serialize(destination=FILE_PATH, format="turtle")
    return f"Организация '{org_name}' успешно зарегистрирована (ID: Org_{safe_id})."



def update_scp_attributes(g: Graph, item_number: str, attributes: dict):
    """Редактирует или перезаписывает существующие атрибуты SCP объекта."""
    safe_id = clean_id(item_number)
    obj_uri = URIRef(SCP[f"Object_{safe_id}"])

    if (obj_uri, RDF.type, None) not in g:
        return f"Ошибка: Объект {item_number} не найден для редактирования."

    type_mapping = {
        "scpName": XSD.string,
        "objectClass": XSD.string,
        "intelligence": XSD.boolean,
        "canSpeak": XSD.boolean,
        "heightCm": XSD.float,
        "weightKg": XSD.float,
        "activationMethod": XSD.string,
    }

    updated_count = 0
    for key, value in attributes.items():
        if key not in type_mapping:
            continue

        predicate = SCP[key]
        target_datatype = type_mapping[key]

        try:
            if target_datatype == XSD.boolean:
                processed_value = bool(value)
            elif target_datatype == XSD.float:
                processed_value = float(value)
            else:
                processed_value = str(value)
        except (ValueError, TypeError):
            return f"Ошибка: Не удалось привести значение '{value}' к типу {target_datatype}"

        g.remove((obj_uri, predicate, None))
        g.add((obj_uri, predicate, Literal(processed_value, datatype=target_datatype)))
        updated_count += 1

    if updated_count > 0:
        g.serialize(destination=FILE_PATH, format="turtle")
        return f"Успешно обновлено свойств для {item_number}: {updated_count}."
    return "Изменений не внесено (не найдено подходящих атрибутов)."
