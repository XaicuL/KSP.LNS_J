import math

def dot_product(v1, v2):
    return sum(x * y for x, y in zip(v1, v2))

def magnitude(v):
    return math.sqrt(sum(x**2 for x in v))

def normalize(v):
    mag = magnitude(v)
    if mag == 0:
        return v
    return tuple(x / mag for x in v)

def cross_product(u, v):
    return (
        u[1]*v[2] - u[2]*v[1],
        u[2]*v[0] - u[0]*v[2],
        u[0]*v[1] - u[1]*v[0]
    )

def angle_between(v1, v2):
    """두 벡터 사이의 각도를 라디안으로 반환"""
    v1_u = normalize(v1)
    v2_u = normalize(v2)
    return math.acos(max(-1.0, min(1.0, dot_product(v1_u, v2_u))))
