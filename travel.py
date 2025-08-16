import streamlit as st
import openai

st.set_page_config(page_title="Travel Agent Assistant", layout="wide")
st.title("✈️ Travel Agent Assistant (Powered by OpenAI)")

# --- Ask for OpenAI API Key at Runtime ---
openai_api_key = st.text_input("Enter your OpenAI API key", type="password", help="Required to generate travel suggestions.")
if not openai_api_key:
    st.warning("Please enter your OpenAI API key to continue.")
    st.stop()

openai.api_key = openai_api_key

# --- Sidebar Inputs for Trip Details ---
st.sidebar.header("Configure Your Trip")

destination = st.sidebar.text_input("Destination", "Paris")
from_location = st.sidebar.text_input("From", "New York")
dates = st.sidebar.date_input("Dates", [])

# Properly handle date or date range tuple for strftime
if isinstance(dates, tuple) and len(dates) == 2:
    start_date = dates[0].strftime('%Y-%m-%d')
    end_date = dates[1].strftime('%Y-%m-%d')
    date_range = f"{start_date} to {end_date}"
elif isinstance(dates, list) and len(dates) == 1:
    date_range = dates[0].strftime('%Y-%m-%d')
else:
    date_range = 'Not decided'

budget = st.sidebar.number_input("Budget (USD)", min_value=100, value=2000, step=50)
num_travelers = st.sidebar.number_input("Number of Travelers", min_value=1, value=2, step=1)
interests = st.sidebar.multiselect(
    "Your Interests",
    ["Sightseeing", "Adventure", "Culture", "Shopping", "Nature", "Nightlife", "Food"],
    default=["Sightseeing"]
)

features = st.sidebar.multiselect(
    "Select Features for Assistance",
    [
        "Trip Planning",
        "Best Time to Visit",
        "Compare Travel Prices",
        "Find Cheap Routes",
        "Hotel Suggestions",
        "Find Coupons",
        "Reviews",
        "Gift Suggestions",
        "Cab Facilities",
        "Best Off-Season Fare"
    ],
    default=["Trip Planning"]
)

# --- Prompt Construction ---
def build_prompt():
    prompt = f"""
You are a professional travel agent. Help plan and suggest options for the following user query:

Destination: {destination}
From: {from_location}
Dates: {date_range}
Budget: ${budget}
Number of Travelers: {num_travelers}
Interests: {', '.join(interests) if interests else 'General'}

Features to cover: {', '.join(features)}

Instructions:
1. Suggest a trip plan (places to visit, sample itinerary).
2. Provide best time to visit and analyze for off-season, mentioning lowest fares for that period.
3. Compare typical ticket prices and routes, simulating data as required.
4. Suggest optimal travel routes and ways to find cheap tickets (compare across platforms, include coupon suggestion).
5. List hotel categories and recommend a few (simulated prices and advice).
6. Add typical reviews for main attractions and hotels.
7. Recommend returning gift/souvenir options specific to this place.
8. Suggest local cab/transport options with approximate pricing or advice.
9. Structure output with heading and bullet points for clarity.

If an answer requires current, real-time data, indicate that in your reply, but base suggestions on typical averages as known up to August 2025.
"""
    return prompt

# --- OpenAI Call ---
def ask_openai(prompt):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a highly skilled travel consultant offering comprehensive and clear advice."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=900,
            temperature=0.7,
        )
        return response.choices[0]["message"]["content"]
    except Exception as e:
        return f"Error: {e}"

# --- Main App Widgets ---
if st.button("Get Travel Plan & Advice"):
    with st.spinner("Contacting OpenAI and preparing your travel assistant..."):
        travel_advice = ask_openai(build_prompt())
        st.markdown(travel_advice)

st.markdown("👈 Configure your trip with desired options and click **Get Travel Plan & Advice**.")

st.markdown("---")
st.subheader("🗨️ Reviews, Custom Questions, or Feedback?")
user_review = st.text_area("Leave a review, custom query, or ask for more travel details:")
if st.button("Submit Custom Query"):
    if user_review.strip():
        with st.spinner("Generating answer..."):
            review_prompt = f"As a travel agent, answer this user query for their trip to {destination}:\n\n{user_review}"
            reply = ask_openai(review_prompt)
            st.write(reply)
    else:
        st.info("Please enter your review or question before submitting.")

st.caption("Note: For live travel and hotel price comparison, integration with data provider APIs is required.")
