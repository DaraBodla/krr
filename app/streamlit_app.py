#!/usr/bin/env python3
"""
Restaurant Knowledge Graph - Streamlit Application (Enhanced)
An end-user application for restaurant recommendations using the Knowledge Graph

Features:
- Restaurant search and filtering
- Cuisine-based recommendations
- Rating analysis and visualization
- ALL 15 SPARQL competency queries
- Knowledge graph class visualization
- Ontology explorer

Author: KRR Project Team - GIKI
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from rdflib import Graph, Namespace, RDF, RDFS, OWL
import os

# Page configuration
st.set_page_config(
    page_title="Restaurant Knowledge Graph",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Define namespaces
RESTO = Namespace("http://www.semanticweb.org/krr/restaurant-ontology#")
SCHEMA = Namespace("http://schema.org/")

@st.cache_resource
def load_knowledge_graph():
    """Load the RDF knowledge graph"""
    g = Graph()
    
    # Try multiple possible paths
    possible_paths = [
        "rdf/dataset.ttl",
        "../rdf/dataset.ttl",
        "KRR_Project/rdf/dataset.ttl",
        os.path.join(os.path.dirname(__file__), "../rdf/dataset.ttl"),
        os.path.join(os.path.dirname(__file__), "rdf/dataset.ttl"),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            g.parse(path, format='turtle')
            return g
    
    st.error("Could not find dataset.ttl. Please ensure the RDF data is available.")
    return None

@st.cache_resource
def load_ontology():
    """Load the ontology for class visualization"""
    g = Graph()
    
    possible_paths = [
        "ontology/tbox.owl",
        "../ontology/tbox.owl",
        "KRR_Project/ontology/tbox.owl",
        os.path.join(os.path.dirname(__file__), "../ontology/tbox.owl"),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            g.parse(path, format='xml')
            return g
    
    return None

def run_sparql(g, query):
    """Execute SPARQL query and return results as list"""
    try:
        results = g.query(query)
        return list(results)
    except Exception as e:
        st.error(f"Query error: {str(e)}")
        return []

# ============== ALL 15 COMPETENCY QUERIES ==============

COMPETENCY_QUERIES = {
    "CQ1: Top Rated Restaurants": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
SELECT ?name (AVG(?rating) AS ?avgRating) (COUNT(?r) AS ?numRatings)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name .
    ?r a resto:RatingEvent ;
       resto:ratesPlace ?restaurant ;
       resto:hasOverallRating ?rating .
}
GROUP BY ?name
HAVING (COUNT(?r) >= 3)
ORDER BY DESC(?avgRating)
LIMIT 15
""",
    
    "CQ2: Restaurants for Low Budget Users": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT DISTINCT ?name (AVG(?rating) AS ?avgRating)
WHERE {
    ?consumer a resto:Consumer ;
              resto:hasBudgetLevel ?budget .
    ?budget rdfs:label ?budgetLabel .
    FILTER(CONTAINS(LCASE(str(?budgetLabel)), "low"))
    
    ?ratingEvent a resto:RatingEvent ;
                 resto:ratedBy ?consumer ;
                 resto:ratesPlace ?restaurant ;
                 resto:hasOverallRating ?rating .
    ?restaurant resto:hasName ?name .
    FILTER(?rating >= 1)
}
GROUP BY ?name
ORDER BY DESC(?avgRating)
LIMIT 15
""",
    
    "CQ3: Cuisines by Service Rating": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?cuisineName (AVG(?serviceRating) AS ?avgServiceRating) (COUNT(?rating) AS ?numRatings)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasCuisine ?cuisine .
    ?cuisine rdfs:label ?cuisineName .
    
    ?rating a resto:RatingEvent ;
            resto:ratesPlace ?restaurant ;
            resto:hasServiceRating ?serviceRating .
}
GROUP BY ?cuisineName
HAVING (COUNT(?rating) >= 5)
ORDER BY DESC(?avgServiceRating)
LIMIT 15
""",
    
    "CQ4: Restaurants with VISA and Parking": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?name ?parkingType
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name ;
                resto:acceptsPayment resto:VISA ;
                resto:hasParking ?parking .
    ?parking rdfs:label ?parkingType .
}
ORDER BY ?name
LIMIT 50
""",
    
    "CQ5: Late Night Restaurants (High Food Rating)": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
SELECT DISTINCT ?name ?closingTime (AVG(?foodRating) AS ?avgFoodRating)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name ;
                resto:hasOpeningHours ?hours .
    ?hours resto:closesAt ?closingTime .
    
    ?rating a resto:RatingEvent ;
            resto:ratesPlace ?restaurant ;
            resto:hasFoodRating ?foodRating .
    
    FILTER(CONTAINS(?closingTime, "23") || CONTAINS(?closingTime, "00") || 
           CONTAINS(?closingTime, "01") || CONTAINS(?closingTime, "02"))
}
GROUP BY ?name ?closingTime
HAVING (AVG(?foodRating) >= 1)
ORDER BY DESC(?avgFoodRating)
LIMIT 15
""",
    
    "CQ6: Users Rating Mexican Cuisine Highest": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?userID (AVG(?rating) AS ?avgRating) (COUNT(?ratingEvent) AS ?numRatings)
WHERE {
    ?consumer a resto:Consumer ;
              resto:userID ?userID .
    
    ?ratingEvent a resto:RatingEvent ;
                 resto:ratedBy ?consumer ;
                 resto:ratesPlace ?restaurant ;
                 resto:hasOverallRating ?rating .
    
    ?restaurant resto:hasCuisine ?cuisine .
    ?cuisine rdfs:label ?cuisineName .
    FILTER(CONTAINS(LCASE(str(?cuisineName)), "mexican"))
}
GROUP BY ?userID
HAVING (COUNT(?ratingEvent) >= 2)
ORDER BY DESC(?avgRating)
LIMIT 15
""",
    
    "CQ7: Cities with Most Highly Rated Restaurants": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?cityName (COUNT(DISTINCT ?restaurant) AS ?numHighRated) (AVG(?ratingValue) AS ?avgRating)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:locatedInCity ?city .
    ?city rdfs:label ?cityName .
    
    ?rating a resto:RatingEvent ;
            resto:ratesPlace ?restaurant ;
            resto:hasOverallRating ?ratingValue .
    
    FILTER(?ratingValue >= 1)
}
GROUP BY ?cityName
ORDER BY DESC(?numHighRated)
""",
    
    "CQ8: Average Rating by Price Range": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?priceLevel (AVG(?rating) AS ?avgRating) (COUNT(?ratingEvent) AS ?totalRatings)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasPriceRange ?price .
    ?price rdfs:label ?priceLevel .
    
    ?ratingEvent a resto:RatingEvent ;
                resto:ratesPlace ?restaurant ;
                resto:hasOverallRating ?rating .
}
GROUP BY ?priceLevel
ORDER BY ?priceLevel
""",
    
    "CQ9: Restaurants with Multiple Cuisines": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?name (COUNT(DISTINCT ?cuisine) AS ?numCuisines) (GROUP_CONCAT(DISTINCT ?cuisineName; separator=", ") AS ?cuisines)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name ;
                resto:hasCuisine ?cuisine .
    ?cuisine rdfs:label ?cuisineName .
}
GROUP BY ?name
HAVING (COUNT(DISTINCT ?cuisine) > 1)
ORDER BY DESC(?numCuisines)
LIMIT 20
""",
    
    "CQ10: Consumers Preferring Cash and Mexican": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?userID
WHERE {
    ?consumer a resto:Consumer ;
              resto:userID ?userID ;
              resto:usesPaymentMethod resto:Cash ;
              resto:prefersCuisine ?cuisine .
    ?cuisine rdfs:label ?cuisineName .
    FILTER(CONTAINS(LCASE(str(?cuisineName)), "mexican"))
}
ORDER BY ?userID
""",
    
    "CQ11: Best Food-to-Service Ratio": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
SELECT ?name (AVG(?foodRating) AS ?avgFood) (AVG(?serviceRating) AS ?avgService) 
       (AVG(?foodRating) + AVG(?serviceRating) AS ?combinedScore)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name .
    ?rating a resto:RatingEvent ;
            resto:ratesPlace ?restaurant ;
            resto:hasFoodRating ?foodRating ;
            resto:hasServiceRating ?serviceRating .
}
GROUP BY ?name
HAVING (COUNT(?rating) >= 3)
ORDER BY DESC(?combinedScore)
LIMIT 15
""",
    
    "CQ12: Most Common Cuisine Types": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?cuisineName (COUNT(DISTINCT ?restaurant) AS ?numRestaurants)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasCuisine ?cuisine .
    ?cuisine rdfs:label ?cuisineName .
}
GROUP BY ?cuisineName
ORDER BY DESC(?numRestaurants)
LIMIT 20
""",
    
    "CQ13: Credit Card Restaurants Without Parking": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
SELECT ?name
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name ;
                resto:acceptsPayment ?payment .
    FILTER(?payment IN (resto:VISA, resto:MasterCardEurocard, resto:AmericanExpress))
    FILTER NOT EXISTS {
        ?restaurant resto:hasParking ?parking .
    }
}
ORDER BY ?name
""",
    
    "CQ14: Consumer Distribution by Budget": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?budgetLevel (COUNT(DISTINCT ?consumer) AS ?numConsumers)
WHERE {
    ?consumer a resto:Consumer ;
              resto:hasBudgetLevel ?budget .
    ?budget rdfs:label ?budgetLevel .
}
GROUP BY ?budgetLevel
ORDER BY DESC(?numConsumers)
""",
    
    "CQ15: Best Restaurants in San Luis Potosi": """
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?name ?cityName (AVG(?rating) AS ?avgRating) (COUNT(?r) AS ?numRatings)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name ;
                resto:locatedInCity ?city .
    ?city rdfs:label ?cityName .
    FILTER(CONTAINS(LCASE(str(?cityName)), "san luis") || CONTAINS(LCASE(str(?cityName)), "s.l.p"))
    
    ?r a resto:RatingEvent ;
       resto:ratesPlace ?restaurant ;
       resto:hasOverallRating ?rating .
}
GROUP BY ?name ?cityName
ORDER BY DESC(?avgRating)
LIMIT 15
"""
}

def get_statistics(g):
    """Get knowledge graph statistics"""
    queries = {
        "Restaurants": "SELECT (COUNT(DISTINCT ?r) AS ?c) WHERE { ?r a resto:RestaurantPlace }",
        "Consumers": "SELECT (COUNT(DISTINCT ?c) AS ?c) WHERE { ?c a resto:Consumer }",
        "Ratings": "SELECT (COUNT(DISTINCT ?r) AS ?c) WHERE { ?r a resto:RatingEvent }",
        "Cuisines": "SELECT (COUNT(DISTINCT ?c) AS ?c) WHERE { ?c a resto:Cuisine }",
    }
    
    prefix = "PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>\n"
    
    stats = {}
    for name, query in queries.items():
        results = run_sparql(g, prefix + query)
        if results:
            stats[name] = int(results[0][0])
    
    stats["Total Triples"] = len(g)
    
    return stats

def get_all_restaurants(g):
    """Get all restaurants with their details"""
    query = """
    PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?restaurant ?name ?city ?price
    WHERE {
        ?restaurant a resto:RestaurantPlace ;
                    resto:hasName ?name .
        OPTIONAL {
            ?restaurant resto:locatedInCity ?c .
            ?c rdfs:label ?city .
        }
        OPTIONAL {
            ?restaurant resto:hasPriceRange ?p .
            ?p rdfs:label ?price .
        }
    }
    ORDER BY ?name
    """
    results = run_sparql(g, query)
    
    data = []
    for row in results:
        data.append({
            "URI": str(row[0]),
            "Name": str(row[1]) if row[1] else "Unknown",
            "City": str(row[2]) if row[2] else "Unknown",
            "Price": str(row[3]) if row[3] else "Unknown"
        })
    
    return pd.DataFrame(data)

def get_cuisines(g):
    """Get all unique cuisines"""
    query = """
    PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT DISTINCT ?cuisineName
    WHERE {
        ?c a resto:Cuisine ;
           rdfs:label ?cuisineName .
    }
    ORDER BY ?cuisineName
    """
    results = run_sparql(g, query)
    return [str(row[0]) for row in results]

def get_restaurants_by_cuisine(g, cuisine):
    """Get restaurants serving a specific cuisine"""
    query = f"""
    PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?name ?city (AVG(?rating) AS ?avgRating) (COUNT(?r) AS ?numRatings)
    WHERE {{
        ?restaurant a resto:RestaurantPlace ;
                    resto:hasName ?name ;
                    resto:hasCuisine ?cuisine .
        ?cuisine rdfs:label ?cuisineLabel .
        FILTER(CONTAINS(LCASE(str(?cuisineLabel)), LCASE("{cuisine}")))
        
        OPTIONAL {{
            ?restaurant resto:locatedInCity ?c .
            ?c rdfs:label ?city .
        }}
        OPTIONAL {{
            ?r a resto:RatingEvent ;
               resto:ratesPlace ?restaurant ;
               resto:hasOverallRating ?rating .
        }}
    }}
    GROUP BY ?name ?city
    ORDER BY DESC(?avgRating)
    """
    results = run_sparql(g, query)
    
    data = []
    for row in results:
        data.append({
            "Restaurant": str(row[0]),
            "City": str(row[1]) if row[1] else "Unknown",
            "Avg Rating": float(row[2]) if row[2] else 0,
            "Num Ratings": int(row[3]) if row[3] else 0
        })
    
    return pd.DataFrame(data)

def get_cuisine_distribution(g):
    """Get cuisine distribution across restaurants"""
    query = """
    PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?cuisineName (COUNT(DISTINCT ?restaurant) AS ?count)
    WHERE {
        ?restaurant a resto:RestaurantPlace ;
                    resto:hasCuisine ?cuisine .
        ?cuisine rdfs:label ?cuisineName .
    }
    GROUP BY ?cuisineName
    ORDER BY DESC(?count)
    LIMIT 15
    """
    results = run_sparql(g, query)
    
    data = []
    for row in results:
        data.append({
            "Cuisine": str(row[0]),
            "Count": int(row[1])
        })
    
    return pd.DataFrame(data)

def get_rating_by_price(g):
    """Get average rating by price range"""
    query = """
    PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?priceLevel (AVG(?rating) AS ?avgRating) (COUNT(?r) AS ?count)
    WHERE {
        ?restaurant a resto:RestaurantPlace ;
                    resto:hasPriceRange ?price .
        ?price rdfs:label ?priceLevel .
        
        ?r a resto:RatingEvent ;
           resto:ratesPlace ?restaurant ;
           resto:hasOverallRating ?rating .
    }
    GROUP BY ?priceLevel
    ORDER BY ?priceLevel
    """
    results = run_sparql(g, query)
    
    data = []
    for row in results:
        data.append({
            "Price Range": str(row[0]),
            "Avg Rating": float(row[1]) if row[1] else 0,
            "Count": int(row[2]) if row[2] else 0
        })
    
    return pd.DataFrame(data)

def create_class_hierarchy_chart():
    """Create a hierarchical visualization of ontology classes"""
    
    # Define class categories with colors
    categories = {
        "Core Domain": ["RestaurantPlace", "Consumer", "RatingEvent", "Cuisine", "PaymentMethod"],
        "Location": ["GeoPoint", "City", "State", "Country"],
        "Restaurant Attr": ["ParkingOption", "OpeningHours", "DressCode", "SmokingPolicy", 
                           "AlcoholService", "Accessibility", "PriceRange", "Ambience", "OtherServices"],
        "Consumer Attr": ["UserProfile", "BudgetLevel", "DrinkLevel", "TransportMode", 
                         "MaritalStatus", "Personality", "Interest", "Activity"],
        "Defined Classes": ["ConvenientRestaurant", "ContactableRestaurant", "NoParkingRestaurant",
                   "HighRatedRestaurant", "FamilyFriendlyRestaurant", "LateNightRestaurant"]
    }
    
    # Create data for sunburst chart
    data = []
    for category, classes in categories.items():
        for cls in classes:
            data.append({
                "Category": category,
                "Class": cls,
                "Value": 1
            })
    
    df = pd.DataFrame(data)
    
    fig = px.sunburst(
        df,
        path=['Category', 'Class'],
        values='Value',
        color='Category',
        title='Ontology Class Hierarchy (32 Classes)'
    )
    fig.update_layout(height=500)
    
    return fig

def create_class_bar_chart():
    """Create a bar chart showing classes by category"""
    categories = {
        "Core Domain": 5,
        "Location": 4,
        "Restaurant Attr": 9,
        "Consumer Attr": 8,
        "Defined Classes": 6
    }
    
    df = pd.DataFrame([
        {"Category": k, "Count": v} for k, v in categories.items()
    ])
    
    fig = px.bar(
        df,
        x='Category',
        y='Count',
        color='Category',
        title='Classes by Category (32 Total)',
        text='Count'
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(showlegend=False, height=400)
    
    return fig

def main():
    """Main Streamlit application"""
    
    # Header
    st.title("🍽️ Restaurant Knowledge Graph")
    st.markdown("*An intelligent restaurant recommendation system powered by semantic technologies*")
    
    # Load knowledge graph
    with st.spinner("Loading Knowledge Graph..."):
        g = load_knowledge_graph()
        onto_g = load_ontology()
    
    if g is None:
        st.stop()
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["🏠 Dashboard", "🔍 Search Restaurants", "🍕 Browse by Cuisine", 
         "⭐ Top Rated", "📊 Analytics", "🧠 Ontology Explorer", "💻 SPARQL Queries"]
    )
    
    # ============== DASHBOARD ==============
    if page == "🏠 Dashboard":
        st.header("Knowledge Graph Dashboard")
        
        # Statistics
        stats = get_statistics(g)
        
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("🏪 Restaurants", stats.get("Restaurants", 0))
        col2.metric("👥 Consumers", stats.get("Consumers", 0))
        col3.metric("⭐ Ratings", stats.get("Ratings", 0))
        col4.metric("🍴 Cuisines", stats.get("Cuisines", 0))
        col5.metric("📊 Triples", f"{stats.get('Total Triples', 0):,}")
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Cuisine Distribution")
            cuisine_df = get_cuisine_distribution(g)
            if not cuisine_df.empty:
                fig = px.pie(cuisine_df, values='Count', names='Cuisine',
                            title='Restaurants by Cuisine Type')
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Rating by Price Range")
            price_df = get_rating_by_price(g)
            if not price_df.empty:
                fig = px.bar(price_df, x='Price Range', y='Avg Rating',
                            title='Average Rating by Price Range',
                            color='Count', color_continuous_scale='Blues')
                st.plotly_chart(fig, use_container_width=True)
    
    # ============== SEARCH ==============
    elif page == "🔍 Search Restaurants":
        st.header("Search Restaurants")
        
        restaurants_df = get_all_restaurants(g)
        
        col1, col2 = st.columns(2)
        
        with col1:
            search_term = st.text_input("Search by name", "")
        
        with col2:
            cities = ["All"] + sorted(restaurants_df["City"].unique().tolist())
            selected_city = st.selectbox("Filter by City", cities)
        
        filtered_df = restaurants_df.copy()
        
        if search_term:
            filtered_df = filtered_df[filtered_df["Name"].str.contains(search_term, case=False, na=False)]
        
        if selected_city != "All":
            filtered_df = filtered_df[filtered_df["City"] == selected_city]
        
        st.markdown(f"**Found {len(filtered_df)} restaurants**")
        st.dataframe(filtered_df, use_container_width=True)
    
    # ============== BROWSE BY CUISINE ==============
    elif page == "🍕 Browse by Cuisine":
        st.header("Browse by Cuisine")
        
        cuisines = get_cuisines(g)
        selected_cuisine = st.selectbox("Select Cuisine Type", cuisines)
        
        if selected_cuisine:
            restaurants_df = get_restaurants_by_cuisine(g, selected_cuisine)
            
            if not restaurants_df.empty:
                st.markdown(f"**Found {len(restaurants_df)} {selected_cuisine} restaurants**")
                
                sort_by = st.selectbox("Sort by", ["Avg Rating", "Num Ratings", "Restaurant"])
                ascending = st.checkbox("Ascending order")
                
                restaurants_df = restaurants_df.sort_values(sort_by, ascending=ascending)
                st.dataframe(restaurants_df, use_container_width=True)
                
                if len(restaurants_df) > 0:
                    fig = px.bar(restaurants_df.head(10), x='Restaurant', y='Avg Rating',
                                title=f'Top 10 {selected_cuisine} Restaurants by Rating',
                                color='Num Ratings', color_continuous_scale='Viridis')
                    fig.update_xaxes(tickangle=45)
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No restaurants found for this cuisine.")
    
    # ============== TOP RATED ==============
    elif page == "⭐ Top Rated":
        st.header("Top Rated Restaurants")
        
        col1, col2 = st.columns(2)
        
        with col1:
            min_ratings = st.slider("Minimum number of ratings", 1, 20, 3)
        
        with col2:
            limit = st.slider("Number of results", 5, 50, 20)
        
        query = f"""
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        SELECT ?name (AVG(?rating) AS ?avgRating) (COUNT(?r) AS ?numRatings)
        WHERE {{
            ?restaurant a resto:RestaurantPlace ;
                        resto:hasName ?name .
            ?r a resto:RatingEvent ;
               resto:ratesPlace ?restaurant ;
               resto:hasOverallRating ?rating .
        }}
        GROUP BY ?name
        HAVING (COUNT(?r) >= {min_ratings})
        ORDER BY DESC(?avgRating)
        LIMIT {limit}
        """
        
        results = run_sparql(g, query)
        
        if results:
            data = []
            for row in results:
                data.append({
                    "Restaurant": str(row[0]),
                    "Avg Rating": float(row[1]) if row[1] else 0,
                    "Num Ratings": int(row[2]) if row[2] else 0
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            fig = px.bar(df, x='Restaurant', y='Avg Rating',
                        title=f'Top {limit} Restaurants (min {min_ratings} ratings)',
                        color='Num Ratings', color_continuous_scale='RdYlGn')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No restaurants found with the specified criteria.")
    
    # ============== ANALYTICS ==============
    elif page == "📊 Analytics":
        st.header("Analytics Dashboard")
        
        # Cuisine distribution
        st.subheader("Cuisine Distribution")
        cuisine_df = get_cuisine_distribution(g)
        
        if not cuisine_df.empty:
            fig = px.bar(cuisine_df, x='Cuisine', y='Count',
                        title='Number of Restaurants by Cuisine',
                        color='Count', color_continuous_scale='Blues')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        # Price vs Rating
        st.subheader("Price Range Analysis")
        price_df = get_rating_by_price(g)
        
        if not price_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.bar(price_df, x='Price Range', y='Avg Rating',
                            title='Average Rating by Price',
                            color='Avg Rating', color_continuous_scale='RdYlGn')
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(price_df, x='Price Range', y='Count',
                            title='Number of Ratings by Price',
                            color='Count', color_continuous_scale='Blues')
                st.plotly_chart(fig, use_container_width=True)
    
    # ============== ONTOLOGY EXPLORER ==============
    elif page == "🧠 Ontology Explorer":
        st.header("Ontology Explorer")
        
        st.markdown("""
        This page visualizes the **T-Box (schema)** of the Restaurant Knowledge Graph ontology.
        The ontology contains **32 classes** organized into 5 categories.
        """)
        
        # Class hierarchy visualization
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Classes by Category")
            fig = create_class_bar_chart()
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Class Hierarchy")
            fig = create_class_hierarchy_chart()
            st.plotly_chart(fig, use_container_width=True)
        
        # Class details
        st.subheader("Class Details")
        
        class_info = {
            "Core Domain Classes (5)": {
                "RestaurantPlace": "Central entity - dining establishments with attributes",
                "Consumer": "Users who rate restaurants with demographics",
                "RatingEvent": "Ternary relationship connecting Consumer to Restaurant",
                "Cuisine": "Types of food served (59 unique types)",
                "PaymentMethod": "Enumeration with 11 payment types (Cash, VISA, etc.)"
            },
            "Location Classes (4)": {
                "GeoPoint": "Geographic coordinates (latitude, longitude)",
                "City": "City where restaurant is located",
                "State": "State/province containing the city",
                "Country": "Country (Mexico in this dataset)"
            },
            "Restaurant Attribute Classes (9)": {
                "ParkingOption": "Types of parking available",
                "OpeningHours": "Operating hours by day",
                "DressCode": "Required dress code",
                "SmokingPolicy": "Smoking allowed or not",
                "AlcoholService": "Alcohol service policy",
                "Accessibility": "Wheelchair accessibility",
                "PriceRange": "Low, Medium, High price levels",
                "Ambience": "Restaurant atmosphere",
                "OtherServices": "Additional services offered"
            },
            "Consumer Attribute Classes (8)": {
                "UserProfile": "Complete user profile",
                "BudgetLevel": "Low, Medium, High budget",
                "DrinkLevel": "Drinking preferences",
                "TransportMode": "How consumer travels",
                "MaritalStatus": "Single, Married, etc.",
                "Personality": "Consumer personality type",
                "Interest": "Consumer interests",
                "Activity": "Consumer activities"
            },
            "Defined Classes for Reasoning (6)": {
                "ConvenientRestaurant": "VISA + Parking (Intersection)",
                "ContactableRestaurant": "Website OR OtherServices (Union)",
                "NoParkingRestaurant": "NOT hasParking (Complement)",
                "HighRatedRestaurant": "Rating >= 2",
                "FamilyFriendlyRestaurant": "Family ambience + No alcohol",
                "LateNightRestaurant": "Closes after 22:00"
            }
        }
        
        for category, classes in class_info.items():
            with st.expander(f"📁 {category}", expanded=True):
                for cls, desc in classes.items():
                    st.markdown(f"**{cls}**: {desc}")
        
        # Properties summary
        st.subheader("Properties Summary")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Object Properties (26)**")
            obj_props = [
                "hasCuisine", "acceptsPayment", "hasParking", "hasOpeningHours",
                "ratedBy", "ratesPlace", "locatedInCity", "locatedInState",
                "locatedInCountry", "hasPriceRange", "hasDressCode", "hasAmbience",
                "prefersCuisine", "usesPaymentMethod", "hasBudgetLevel"
            ]
            for prop in obj_props:
                st.markdown(f"• {prop}")
        
        with col2:
            st.markdown("**Datatype Properties (20)**")
            data_props = [
                "hasName", "hasLatitude", "hasLongitude", "hasOverallRating",
                "hasFoodRating", "hasServiceRating", "hasAddress", "hasWebsite",
                "opensAt", "closesAt", "placeID", "userID"
            ]
            for prop in data_props:
                st.markdown(f"• {prop}")
    
    # ============== SPARQL QUERIES ==============
    elif page == "💻 SPARQL Queries":
        st.header("SPARQL Query Interface")
        
        st.markdown("""
        Execute **all 15 competency questions** or write custom SPARQL queries.
        
        **Available Prefixes:**
        ```
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        ```
        """)
        
        # Query selector
        query_options = ["Custom"] + list(COMPETENCY_QUERIES.keys())
        selected_query = st.selectbox("Load sample query", query_options)
        
        if selected_query != "Custom":
            default_query = COMPETENCY_QUERIES[selected_query]
        else:
            default_query = """PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>

SELECT ?s ?p ?o
WHERE { ?s ?p ?o }
LIMIT 10"""
        
        query = st.text_area("SPARQL Query", default_query, height=250)
        
        col1, col2 = st.columns([1, 4])
        with col1:
            execute_btn = st.button("▶️ Execute Query", type="primary")
        
        if execute_btn:
            with st.spinner("Executing query..."):
                results = run_sparql(g, query)
                
                if results:
                    # Convert to DataFrame
                    data = []
                    for row in results:
                        row_data = []
                        for val in row:
                            if val is None:
                                row_data.append("")
                            elif hasattr(val, 'toPython'):
                                py_val = val.toPython()
                                if isinstance(py_val, float):
                                    row_data.append(f"{py_val:.4f}")
                                else:
                                    row_data.append(str(py_val))
                            else:
                                row_data.append(str(val))
                        data.append(row_data)
                    
                    # Generate column names
                    num_cols = len(results[0]) if results else 0
                    cols = [f"Column_{i+1}" for i in range(num_cols)]
                    
                    df = pd.DataFrame(data, columns=cols)
                    st.success(f"✅ Found {len(results)} results")
                    st.dataframe(df, use_container_width=True)
                    
                    # Visualization for certain queries
                    if len(df.columns) >= 2 and len(df) > 1:
                        try:
                            # Try to create a chart if we have good data
                            st.subheader("Visualization")
                            fig = px.bar(df.head(15), x=df.columns[0], y=df.columns[1],
                                       title="Query Results Visualization")
                            fig.update_xaxes(tickangle=45)
                            st.plotly_chart(fig, use_container_width=True)
                        except:
                            pass
                else:
                    st.warning("No results found.")
        
        # Query descriptions
        st.markdown("---")
        st.subheader("📋 All 15 Competency Questions")
        
        cq_descriptions = {
            "CQ1": "Top rated restaurants (minimum 3 ratings)",
            "CQ2": "Restaurants preferred by low-budget users",
            "CQ3": "Cuisines ranked by service rating",
            "CQ4": "Restaurants accepting VISA with parking",
            "CQ5": "Late-night restaurants with high food ratings",
            "CQ6": "Users who rate Mexican cuisine highest",
            "CQ7": "Cities with most highly-rated restaurants",
            "CQ8": "Average rating by price range",
            "CQ9": "Restaurants serving multiple cuisines",
            "CQ10": "Consumers preferring cash and Mexican cuisine",
            "CQ11": "Best food-to-service rating ratio",
            "CQ12": "Most common cuisine types",
            "CQ13": "Credit card restaurants without parking",
            "CQ14": "Consumer distribution by budget level",
            "CQ15": "Best restaurants in San Luis Potosi"
        }
        
        for cq, desc in cq_descriptions.items():
            st.markdown(f"**{cq}**: {desc}")
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **About**
    
    This application demonstrates a Knowledge Graph-based 
    restaurant recommendation system built using:
    - 🔷 RDF/OWL (32 classes, 46 properties)
    - 🔍 SPARQL (15 competency queries)
    - 🌐 Wikidata linking (52 links)
    - 📊 Streamlit + Plotly
    
    *KRR Project - GIKI Fall 2025*
    """)

if __name__ == "__main__":
    main()