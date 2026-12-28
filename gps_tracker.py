import math
import random


def calculate_distance(pos1, pos2):
    """Calculate Euclidean distance (in metres) between two 2D coordinates."""
    x1, y1 = pos1
    x2, y2 = pos2
    distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    return round(distance, 2)


def add_gps_noise(pos, sigma=0.5):
    """Simulate realistic RTK-GNSS positioning noise (in metres)."""
    noisy_x = round(pos[0] + random.gauss(0, sigma), 2)
    noisy_y = round(pos[1] + random.gauss(0, sigma), 2)
    return [noisy_x, noisy_y]
