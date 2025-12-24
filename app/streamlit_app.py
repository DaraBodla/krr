#!/usr/bin/env python3
"""
Restaurant Knowledge Graph - Streamlit Application
An end-user application for restaurant recommendations using the Knowledge Graph

Features:
- Restaurant search and filtering
- Cuisine-based recommendations
- Rating analysis and visualization
- SPARQL query interface
- Knowledge graph exploration

Author: KRR Project Team - GIKI
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from rdflib import Graph, Namespace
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
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")
RDF = Namespace("http://www.w3.org/1999/02/22-rdf-syntax-ns#")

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

def run_sparql(g, query):
    """Execute SPARQL query and return results as list"""
    try:
        results = g.query(query)
        return list(results)
    except Exception as e:
        st.error(f"Query error: {str(e)}")
        return []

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

def get_top_rated_restaurants(g, min_ratings=3, limit=20):
    """Get top rated restaurants"""
    query = f"""
    PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?name ?city (AVG(?rating) AS ?avgRating) (COUNT(?r) AS ?numRatings)
    WHERE {{
        ?restaurant a resto:RestaurantPlace ;
                    resto:hasName ?name .
        
        OPTIONAL {{
            ?restaurant resto:locatedInCity ?c .
            ?c rdfs:label ?city .
        }}
        
        ?r a resto:RatingEvent ;
           resto:ratesPlace ?restaurant ;
           resto:hasOverallRating ?rating .
    }}
    GROUP BY ?name ?city
    HAVING (COUNT(?r) >= {min_ratings})
    ORDER BY DESC(?avgRating)
    LIMIT {limit}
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

def main():
    """Main Streamlit application"""
    
    # Header
    st.title("🍽️ Restaurant Knowledge Graph")
    st.markdown("*An intelligent restaurant recommendation system powered by semantic technologies*")
    
    # Load knowledge graph
    with st.spinner("Loading Knowledge Graph..."):
        g = load_knowledge_graph()
    
    if g is None:
        st.stop()
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["🏠 Dashboard", "🔍 Search Restaurants", "🍕 Browse by Cuisine", 
         "⭐ Top Rated", "📊 Analytics", "💻 SPARQL Query"]
    )
    
    # Dashboard Page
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
    
    # Search Page
    elif page == "🔍 Search Restaurants":
        st.header("Search Restaurants")
        
        # Get all restaurants
        restaurants_df = get_all_restaurants(g)
        
        # Filters
        col1, col2 = st.columns(2)
        
        with col1:
            search_term = st.text_input("Search by name", "")
        
        with col2:
            cities = ["All"] + sorted(restaurants_df["City"].unique().tolist())
            selected_city = st.selectbox("Filter by City", cities)
        
        # Apply filters
        filtered_df = restaurants_df.copy()
        
        if search_term:
            filtered_df = filtered_df[filtered_df["Name"].str.contains(search_term, case=False, na=False)]
        
        if selected_city != "All":
            filtered_df = filtered_df[filtered_df["City"] == selected_city]
        
        st.markdown(f"**Found {len(filtered_df)} restaurants**")
        st.dataframe(filtered_df, use_container_width=True)
    
    # Browse by Cuisine Page
    elif page == "🍕 Browse by Cuisine":
        st.header("Browse by Cuisine")
        
        cuisines = get_cuisines(g)
        
        selected_cuisine = st.selectbox("Select Cuisine Type", cuisines)
        
        if selected_cuisine:
            restaurants_df = get_restaurants_by_cuisine(g, selected_cuisine)
            
            if not restaurants_df.empty:
                st.markdown(f"**Found {len(restaurants_df)} {selected_cuisine} restaurants**")
                
                # Sort options
                sort_by = st.selectbox("Sort by", ["Avg Rating", "Num Ratings", "Restaurant"])
                ascending = st.checkbox("Ascending order")
                
                restaurants_df = restaurants_df.sort_values(sort_by, ascending=ascending)
                
                st.dataframe(restaurants_df, use_container_width=True)
                
                # Chart
                if len(restaurants_df) > 0:
                    fig = px.bar(restaurants_df.head(10), x='Restaurant', y='Avg Rating',
                                title=f'Top 10 {selected_cuisine} Restaurants by Rating',
                                color='Num Ratings', color_continuous_scale='Viridis')
                    fig.update_xaxes(tickangle=45)
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No restaurants found for this cuisine.")
    
    # Top Rated Page
    elif page == "⭐ Top Rated":
        st.header("Top Rated Restaurants")
        
        col1, col2 = st.columns(2)
        
        with col1:
            min_ratings = st.slider("Minimum number of ratings", 1, 20, 3)
        
        with col2:
            limit = st.slider("Number of results", 5, 50, 20)
        
        top_df = get_top_rated_restaurants(g, min_ratings, limit)
        
        if not top_df.empty:
            st.dataframe(top_df, use_container_width=True)
            
            # Chart
            fig = px.bar(top_df, x='Restaurant', y='Avg Rating',
                        title=f'Top {limit} Restaurants (min {min_ratings} ratings)',
                        color='Num Ratings', color_continuous_scale='RdYlGn')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No restaurants found with the specified criteria.")
    
    # Analytics Page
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
    
    # SPARQL Query Page
    elif page == "💻 SPARQL Query":
        st.header("SPARQL Query Interface")
        
        st.markdown("""
        Write custom SPARQL queries to explore the knowledge graph.
        
        **Available Prefixes:**
        ```
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        ```
        """)
        
        # Sample queries
        sample_queries = {
            "Count Restaurants": """PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
SELECT (COUNT(?r) AS ?count)
WHERE { ?r a resto:RestaurantPlace }""",
            
            "Top 10 Restaurants": """PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?name (AVG(?rating) AS ?avgRating)
WHERE {
    ?restaurant a resto:RestaurantPlace ;
                resto:hasName ?name .
    ?r resto:ratesPlace ?restaurant ;
       resto:hasOverallRating ?rating .
}
GROUP BY ?name
ORDER BY DESC(?avgRating)
LIMIT 10""",
            
            "Cuisines Count": """PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?cuisine (COUNT(?r) AS ?count)
WHERE {
    ?r resto:hasCuisine ?c .
    ?c rdfs:label ?cuisine .
}
GROUP BY ?cuisine
ORDER BY DESC(?count)"""
        }
        
        selected_sample = st.selectbox("Load sample query", ["Custom"] + list(sample_queries.keys()))
        
        if selected_sample != "Custom":
            default_query = sample_queries[selected_sample]
        else:
            default_query = """PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>

SELECT ?s ?p ?o
WHERE { ?s ?p ?o }
LIMIT 10"""
        
        query = st.text_area("SPARQL Query", default_query, height=200)
        
        if st.button("Execute Query", type="primary"):
            with st.spinner("Executing query..."):
                results = run_sparql(g, query)
                
                if results:
                    # Convert to DataFrame
                    data = []
                    for row in results:
                        data.append([str(val) if val else "" for val in row])
                    
                    # Get column names from query
                    cols = [f"Col_{i}" for i in range(len(results[0]))]
                    
                    df = pd.DataFrame(data, columns=cols)
                    st.success(f"Found {len(results)} results")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.warning("No results found.")
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **About**
    
    This application demonstrates a Knowledge Graph-based 
    restaurant recommendation system built using:
    - RDF/OWL for data representation
    - SPARQL for querying
    - Streamlit for the user interface
    
    *KRR Project - GIKI*
    """)

if __name__ == "__main__":
    main()
