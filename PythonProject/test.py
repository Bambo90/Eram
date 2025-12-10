from map_objects import find_all_objects_with_tolerance, generate_entities_from_boxes
boxes = find_all_objects_with_tolerance("assets/images/ERAM_Map_V2.png")
entities = generate_entities_from_boxes(boxes)
for key, ents in entities.items():
    print(f"{key}: {len(ents)} Entities")
    for ent in ents:
        print(ent)
