from epic_5_green_score_cost import lambda_handler

if __name__ == "__main__":
    event = {"building_id": 32208, "plant_name": "Coast Fanflower"}
    print(lambda_handler(event, None))