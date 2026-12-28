def calculate_meal_result(philosopher_id, meal_index):
    """
    Perform a deterministic calculation for one meal.
    The same inputs always produce the same output.
    """

    result = 0

    for i in range(1, 5001):
        result = (
            result + ((i * (philosopher_id + 1)
                       + meal_index * 17) % 97)
        ) % 1000003

    return result