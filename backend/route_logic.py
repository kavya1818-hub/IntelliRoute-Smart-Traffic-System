def classify_traffic(current_speed,free_flow_speed):
    ratio=current_speed/free_flow_speed
    if ratio < 0.4:
        return "HIGH"
    elif ratio < 0.7:
        return "MEDIUM"
    else:
        return "LOW"