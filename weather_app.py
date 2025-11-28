import streamlit as st
import requests
from datetime import datetime, timedelta
import pytz
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Weather Prediction App",
    page_icon="🌤️",
    layout="wide"
)

# API Configuration
API_KEY = '7d24673ad96426afa6540b5fa300afc6'
BASE_URL = 'https://api.openweathermap.org/data/2.5/'

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)


def get_current_weather(city):
    """Fetch current weather data from OpenWeatherMap API"""
    try:
        url = f"{BASE_URL}weather?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return {
            'city': data['name'],
            'current_temperature': round(data['main']['temp'], 1),
            'feels_like': round(data['main']['feels_like'], 1),
            'temp_min': round(data['main']['temp_min'], 1),
            'temp_max': round(data['main']['temp_max'], 1),
            'humidity': round(data['main']['humidity']),
            'description': data['weather'][0]['description'],
            'country': data['sys']['country'],
            'wind_speed': data['wind']['speed'],
            'wind_deg': data['wind']['deg'],
            'pressure': data['main']['pressure'],
            'icon': data['weather'][0]['icon']
        }
    except Exception as e:
        st.error(f"Error fetching weather data: {str(e)}")
        return None


def get_forecast(city):
    """Fetch 5-day forecast data"""
    try:
        url = f"{BASE_URL}forecast?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        forecasts = []
        for item in data['list'][:8]:  # Next 24 hours (8 x 3-hour intervals)
            forecasts.append({
                'time': datetime.fromtimestamp(item['dt']).strftime('%H:%M'),
                'temp': round(item['main']['temp'], 1),
                'humidity': round(item['main']['humidity']),
                'description': item['weather'][0]['description'],
                'rain_prob': item.get('pop', 0) * 100  # Probability of precipitation
            })
        return forecasts
    except Exception as e:
        st.error(f"Error fetching forecast data: {str(e)}")
        return None


def deg_to_compass(deg):
    """Convert wind direction from degrees to compass direction"""
    deg = deg % 360
    compass_points = [
        "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"
    ]
    index = int((deg + 11.25) / 22.5)
    return compass_points[index % 16]


def create_temp_chart(forecasts):
    """Create temperature forecast chart"""
    times = [f['time'] for f in forecasts]
    temps = [f['temp'] for f in forecasts]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times,
        y=temps,
        mode='lines+markers',
        name='Temperature',
        line=dict(color='#FF6B6B', width=3),
        marker=dict(size=10),
        fill='tozeroy',
        fillcolor='rgba(255, 107, 107, 0.2)'
    ))

    fig.update_layout(
        title='Temperature Forecast (Next 24 Hours)',
        xaxis_title='Time',
        yaxis_title='Temperature (°C)',
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=400
    )

    return fig


def create_humidity_chart(forecasts):
    """Create humidity forecast chart"""
    times = [f['time'] for f in forecasts]
    humidity = [f['humidity'] for f in forecasts]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times,
        y=humidity,
        mode='lines+markers',
        name='Humidity',
        line=dict(color='#4ECDC4', width=3),
        marker=dict(size=10),
        fill='tozeroy',
        fillcolor='rgba(78, 205, 196, 0.2)'
    ))

    fig.update_layout(
        title='Humidity Forecast (Next 24 Hours)',
        xaxis_title='Time',
        yaxis_title='Humidity (%)',
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=400
    )

    return fig


# Main App
def main():
    st.title("🌤️ Weather Forecast App")
    st.markdown("### Real-Time Weather Data & Predictions")

    # Sidebar
    with st.sidebar:
        st.header("📍 Location")
        city = st.text_input("Enter City Name", value="Kolkata", help="Enter any city name worldwide")

        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.info("This app provides real-time weather data and 24-hour forecasts using OpenWeatherMap API.")

    # Auto-fetch on page load or city change
    if city:
        with st.spinner(f"Fetching weather data for {city}..."):
            current_weather = get_current_weather(city)
            forecast_data = get_forecast(city)

            if current_weather is None:
                st.error("❌ Could not fetch weather data. Please check the city name and try again.")
                return

            if forecast_data is None:
                st.warning("⚠️ Could not fetch forecast data.")
                forecast_data = []

        # Display results
        st.success(f"✅ Weather data for **{current_weather['city']}, {current_weather['country']}**")

        # Current Weather Section
        st.header("📍 Current Weather Conditions")

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric("🌡️ Temperature", f"{current_weather['current_temperature']}°C")

        with col2:
            st.metric("🤚 Feels Like", f"{current_weather['feels_like']}°C")

        with col3:
            st.metric("💧 Humidity", f"{current_weather['humidity']}%")

        with col4:
            st.metric("🌬️ Wind Speed", f"{current_weather['wind_speed']} m/s")

        with col5:
            st.metric("🧭 Pressure", f"{current_weather['pressure']} hPa")

        # Additional info
        col1, col2, col3 = st.columns(3)

        with col1:
            st.info(f"**Description:** {current_weather['description'].title()}")

        with col2:
            wind_direction = deg_to_compass(current_weather['wind_deg'])
            st.info(f"**Wind Direction:** {wind_direction} ({current_weather['wind_deg']}°)")

        with col3:
            st.info(f"**Min/Max:** {current_weather['temp_min']}°C / {current_weather['temp_max']}°C")

        # Rain probability from forecast
        if forecast_data and len(forecast_data) > 0:
            avg_rain_prob = sum(f['rain_prob'] for f in forecast_data) / len(forecast_data)

            st.markdown("---")
            st.header("🌧️ Rain Prediction")

            if avg_rain_prob > 50:
                st.warning(f"🌧️ **High chance of rain:** {avg_rain_prob:.1f}% probability in the next 24 hours")
            elif avg_rain_prob > 20:
                st.info(f"🌦️ **Possible rain:** {avg_rain_prob:.1f}% probability in the next 24 hours")
            else:
                st.success(f"☀️ **Low chance of rain:** {avg_rain_prob:.1f}% probability in the next 24 hours")

        # Forecast Charts
        if forecast_data:
            st.markdown("---")
            st.header("📊 24-Hour Forecast")

            # Temperature Chart
            st.plotly_chart(create_temp_chart(forecast_data), use_container_width=True)

            # Humidity Chart
            st.plotly_chart(create_humidity_chart(forecast_data), use_container_width=True)

            # Detailed Forecast Table
            st.markdown("---")
            st.header("📋 Detailed Hourly Forecast")

            # Create dataframe for display
            import pandas as pd
            forecast_df = pd.DataFrame({
                'Time': [f['time'] for f in forecast_data],
                'Temperature (°C)': [f['temp'] for f in forecast_data],
                'Humidity (%)': [f['humidity'] for f in forecast_data],
                'Rain Probability (%)': [round(f['rain_prob'], 1) for f in forecast_data],
                'Description': [f['description'].title() for f in forecast_data]
            })

            st.dataframe(forecast_df, use_container_width=True, hide_index=True)

        # Update time
        st.markdown("---")
        timezone = pytz.timezone('Asia/Kolkata')
        now = datetime.now(timezone)
        st.caption(f"Last updated: {now.strftime('%d-%m-%Y %H:%M:%S')} IST")

    else:
        # Welcome screen
        st.info("👈 Enter a city name in the sidebar to get started!")

        # Display features
        st.header("✨ Features")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            ### 🌡️ Current Weather
            - Real-time temperature
            - Feels like temperature
            - Humidity levels
            - Wind speed & direction
            - Atmospheric pressure
            """)

        with col2:
            st.markdown("""
            ### 🔮 Predictions
            - Rain probability
            - 24-hour forecast
            - Temperature trends
            - Humidity trends
            - Weather descriptions
            """)

        with col3:
            st.markdown("""
            ### 📊 Visualizations
            - Interactive charts
            - Hourly forecasts
            - Detailed tables
            - Real-time updates
            """)


if __name__ == "__main__":
    main()