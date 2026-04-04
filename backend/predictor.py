# predictor.py

# predictor.py
def classify_aqi(aqi):
    """Classify AQI and return status and action"""
    if aqi <= 50:
        return "Good", "No precautions needed"
    elif aqi <= 100:
        return "Moderate", "Sensitive people reduce outdoor activity"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "Limit outdoor activity"
    elif aqi <= 200:
        return "Unhealthy", "Reduce outdoor exposure"
    elif aqi <= 300:
        return "Very Unhealthy", "Avoid outdoor exposure"
    else:
        return "Hazardous", "Stay indoors"