#!/usr/bin/env python3
"""
Restaurant Knowledge Graph - SPARQL Query Script
Demonstrates running SPARQL queries programmatically using RDFLib

This script answers all competency questions via code.

Author: KRR Project Team - GIKI
"""

import os
import sys
from rdflib import Graph, Namespace
from rdflib.plugins.sparql import prepareQuery

# Define namespaces
RESTO = Namespace("http://www.semanticweb.org/krr/restaurant-ontology#")
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")
XSD = Namespace("http://www.w3.org/2001/XMLSchema#")

class RestaurantKnowledgeGraph:
    """Class to manage the Restaurant Knowledge Graph and run SPARQL queries"""
    
    def __init__(self, ttl_path):
        """Initialize the knowledge graph from TTL file"""
        print(f"Loading knowledge graph from: {ttl_path}")
        self.graph = Graph()
        self.graph.parse(ttl_path, format='turtle')
        
        # Bind namespaces
        self.graph.bind("resto", RESTO)
        self.graph.bind("rdfs", RDFS)
        
        print(f"Loaded {len(self.graph)} triples")
    
    def query(self, sparql_query):
        """Execute a SPARQL query and return results"""
        results = self.graph.query(sparql_query)
        return list(results)
    
    def cq1_top_rated_restaurants(self, min_ratings=3, limit=10):
        """CQ1: Which restaurants have the highest average overall rating?"""
        query = """
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        SELECT ?name (AVG(?rating) AS ?avgRating) (COUNT(?ratingEvent) AS ?numRatings)
        WHERE {
            ?ratingEvent a resto:RatingEvent ;
                         resto:ratesPlace ?restaurant ;
                         resto:hasOverallRating ?rating .
            ?restaurant resto:hasName ?name .
        }
        GROUP BY ?name
        HAVING (COUNT(?ratingEvent) >= %d)
        ORDER BY DESC(?avgRating)
        LIMIT %d
        """ % (min_ratings, limit)
        
        return self.query(query)
    
    def cq2_restaurants_for_low_budget(self, limit=10):
        """CQ2: Which restaurants are preferred by users with low budget?"""
        query = """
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
        LIMIT %d
        """ % limit
        
        return self.query(query)
    
    def cq3_cuisines_by_service_rating(self, min_ratings=5, limit=15):
        """CQ3: Which cuisines receive the highest service rating?"""
        query = """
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
        HAVING (COUNT(?rating) >= %d)
        ORDER BY DESC(?avgServiceRating)
        LIMIT %d
        """ % (min_ratings, limit)
        
        return self.query(query)
    
    def cq4_visa_and_parking(self):
        """CQ4: Which restaurants accept VISA and have parking?"""
        query = """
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
        """
        
        return self.query(query)
    
    def cq5_late_night_high_food_rating(self):
        """CQ5: Which restaurants are open late and rated highly for food?"""
        query = """
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        SELECT DISTINCT ?name ?closingTime (AVG(?foodRating) AS ?avgFoodRating)
        WHERE {
            ?restaurant a resto:RestaurantPlace ;
                        resto:hasName ?name ;
                        resto:hasOpeningHours ?hours .
            ?hours resto:closesAt ?closingTime .
            
            ?rating a resto:RatingEvent ;
                    resto:ratesPlace ?restaurant ;
                    resto:hasFoodRating ?foodRating .
            
            FILTER(CONTAINS(?closingTime, "23") || CONTAINS(?closingTime, "00") || CONTAINS(?closingTime, "01") || CONTAINS(?closingTime, "02"))
        }
        GROUP BY ?name ?closingTime
        HAVING (AVG(?foodRating) >= 1)
        ORDER BY DESC(?avgFoodRating)
        LIMIT 10
        """
        
        return self.query(query)
    
    def cq6_users_rating_mexican_highest(self, limit=10):
        """CQ6: Which users rate Mexican cuisine restaurants highest?"""
        query = """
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
        LIMIT %d
        """ % limit
        
        return self.query(query)
    
    def cq7_cities_with_highly_rated(self):
        """CQ7: Which cities have the highest concentration of highly rated restaurants?"""
        query = """
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        SELECT ?cityName (COUNT(DISTINCT ?restaurant) AS ?numHighRated)
        WHERE {
            ?restaurant a resto:RestaurantPlace ;
                        resto:locatedInCity ?city .
            ?city rdfs:label ?cityName .
            
            ?rating a resto:RatingEvent ;
                    resto:ratesPlace ?restaurant ;
                    resto:hasOverallRating ?ratingValue .
            
            FILTER(?ratingValue >= 2)
        }
        GROUP BY ?cityName
        ORDER BY DESC(?numHighRated)
        """
        
        return self.query(query)
    
    def cq8_average_by_price_range(self):
        """CQ8: What is the average rating by price range?"""
        query = """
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
        """
        
        return self.query(query)
    
    def cq9_multiple_cuisines(self, limit=15):
        """CQ9: Which restaurants serve multiple cuisine types?"""
        query = """
        PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        SELECT ?name (COUNT(DISTINCT ?cuisine) AS ?numCuisines)
        WHERE {
            ?restaurant a resto:RestaurantPlace ;
                        resto:hasName ?name ;
                        resto:hasCuisine ?cuisine .
        }
        GROUP BY ?name
        HAVING (COUNT(DISTINCT ?cuisine) > 1)
        ORDER BY DESC(?numCuisines)
        LIMIT %d
        """ % limit
        
        return self.query(query)
    
    def cq10_cuisine_distribution(self, limit=20):
        """CQ10: What are the most common cuisine types?"""
        query = """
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
        LIMIT %d
        """ % limit
        
        return self.query(query)
    
    def get_statistics(self):
        """Get basic statistics about the knowledge graph"""
        stats = {}
        
        # Count entities
        queries = {
            "restaurants": "SELECT (COUNT(DISTINCT ?r) AS ?c) WHERE { ?r a resto:RestaurantPlace }",
            "consumers": "SELECT (COUNT(DISTINCT ?c) AS ?c) WHERE { ?c a resto:Consumer }",
            "ratings": "SELECT (COUNT(DISTINCT ?r) AS ?c) WHERE { ?r a resto:RatingEvent }",
            "cuisines": "SELECT (COUNT(DISTINCT ?c) AS ?c) WHERE { ?c a resto:Cuisine }",
        }
        
        prefix = "PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>\n"
        
        for name, query in queries.items():
            results = self.query(prefix + query)
            if results:
                stats[name] = int(results[0][0])
        
        stats["total_triples"] = len(self.graph)
        
        return stats


def print_results(title, results, columns=None):
    """Pretty print query results"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    
    if not results:
        print("No results found.")
        return
    
    print(f"Found {len(results)} results:\n")
    
    for i, row in enumerate(results[:15], 1):
        formatted = []
        for val in row:
            if hasattr(val, 'toPython'):
                val = val.toPython()
            if isinstance(val, float):
                formatted.append(f"{val:.2f}")
            else:
                formatted.append(str(val))
        print(f"  {i}. {' | '.join(formatted)}")
    
    if len(results) > 15:
        print(f"  ... and {len(results) - 15} more")


def main():
    """Main function to run all competency queries"""
    print("="*60)
    print("RESTAURANT KNOWLEDGE GRAPH - SPARQL QUERIES VIA CODE")
    print("="*60)
    
    # Determine data path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_path = os.path.join(script_dir, "../rdf/dataset.ttl")
    
    if len(sys.argv) > 1:
        data_path = sys.argv[1]
    else:
        data_path = default_path
    
    if not os.path.exists(data_path):
        print(f"Error: Data file not found: {data_path}")
        print("Usage: python sparql_queries.py [path_to_dataset.ttl]")
        sys.exit(1)
    
    # Initialize knowledge graph
    kg = RestaurantKnowledgeGraph(data_path)
    
    # Print statistics
    stats = kg.get_statistics()
    print("\n" + "="*60)
    print("KNOWLEDGE GRAPH STATISTICS")
    print("="*60)
    for key, value in stats.items():
        print(f"  {key.replace('_', ' ').title()}: {value}")
    
    # Run all competency queries
    print_results("CQ1: Top Rated Restaurants (min 3 ratings)", 
                  kg.cq1_top_rated_restaurants())
    
    print_results("CQ2: Restaurants Preferred by Low Budget Users",
                  kg.cq2_restaurants_for_low_budget())
    
    print_results("CQ3: Cuisines by Service Rating",
                  kg.cq3_cuisines_by_service_rating())
    
    print_results("CQ4: Restaurants with VISA and Parking",
                  kg.cq4_visa_and_parking())
    
    print_results("CQ5: Late Night Restaurants with High Food Rating",
                  kg.cq5_late_night_high_food_rating())
    
    print_results("CQ6: Users Who Rate Mexican Cuisine Highest",
                  kg.cq6_users_rating_mexican_highest())
    
    print_results("CQ7: Cities with Most Highly Rated Restaurants",
                  kg.cq7_cities_with_highly_rated())
    
    print_results("CQ8: Average Rating by Price Range",
                  kg.cq8_average_by_price_range())
    
    print_results("CQ9: Restaurants with Multiple Cuisines",
                  kg.cq9_multiple_cuisines())
    
    print_results("CQ10: Most Common Cuisine Types",
                  kg.cq10_cuisine_distribution())
    
    print("\n" + "="*60)
    print("ALL QUERIES COMPLETED SUCCESSFULLY")
    print("="*60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
