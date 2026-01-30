from langchain.tools import tool
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
from datetime import datetime
import pytz

@tool
def calculator_tool(expression: str) -> str:
    """Use this tool to perform mathematical calculations and arithmetic operations
    This tool can hanlde basic math like addition, subtration, multiplication, division, exponents, and more

    Args:
        expression: A mathematical expression as a string (e.g., "25 * 47", 100 / 4)

    Returns:
        The result of the calculation as a string
    """
    try:
        result = eval(expression)
        return str(result)
    except ZeroDivisionError:
        return "Error: cannot divide by Zero"
    except Exception as e:
        return f"Error Calculating '{expression}': {str(e)}"


@tool
def time_tool(location: str) -> str:
    """CRITICAL: ALWAYS use this tool when the user asks about time, date, or current time in any location.
    DO NOT answer time questions from memory - the information will be outdated.

    This tool provides the REAL-TIME current date and time for any place in the world.

    Use this tool for questions like:
    - "What time is it in [location]?"
    - "What's the current time in [location]?"
    - "What's the date and time in [location]?"
    - "Tell me the time in [location]"

    Args:
        location: The name of a city, country, or place (e.g., "Paris", "New York", "Tokyo", "Brazil")

    Returns:
        The current date and time in that location with timezone information
    """
    try:
        # STEP 1: Create a geocoder instance
        geolocator = Nominatim(user_agent="ai_agent_time_tool")

        # STEP 2: Geocode the location (convert place name to coordinates)
        location_data = geolocator.geocode(location)

        # STEP 3: Check if the location was found
        if location_data is None:
            return f"Sorry, I couldn't find the location '{location}'. Please try a different name or be more specific."

        # STEP 4: Extract latitude and longitude from the location data
        latitude = location_data.latitude
        longitude = location_data.longitude

        # STEP 5: Create a TimezoneFinder instance. This library maps coordinates to timezone names
        tf = TimezoneFinder()

        # STEP 6: Find the timezone name using the coordinates
        timezone_name = tf.timezone_at(lng=longitude, lat=latitude)

        # STEP 7: Check if timezone was found
        if timezone_name is None:
            return f"Could not determine timezone for {location}"

        # STEP 8: Get a timezone object from pytz. This converts the timezone name string into a timezone object
        timezone = pytz.timezone(timezone_name)

        # STEP 9: Get the current time in that specific timezone
        current_time = datetime.now(timezone)

        # STEP 10: Format the time into a human-readable string
        formatted_time = current_time.strftime(
            "%A, %B %d, %Y at %I:%M:%S %p %Z")

        # STEP 11: Return a nicely formatted response
        return f"The current Time in {location_data.address} is: {formatted_time} (Timeezone: {timezone_name})"

    except Exception as e:
        return f"Error getting time for '{location}': {str(e)}"
