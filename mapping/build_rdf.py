#!/usr/bin/env python3
"""
Restaurant Knowledge Graph - CSV to RDF Conversion Script
Converts the UCI Restaurant Dataset to RDF triples using RDFLib.

Author: KRR Project Team - GIKI
"""

import csv
import os
import re
from rdflib import Graph, Namespace, Literal, URIRef, BNode
from rdflib.namespace import RDF, RDFS, OWL, XSD, SKOS

# Define namespaces
RESTO = Namespace("http://www.semanticweb.org/krr/restaurant-ontology#")
SCHEMA = Namespace("http://schema.org/")
GEO = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
DC = Namespace("http://purl.org/dc/elements/1.1/")
WD = Namespace("http://www.wikidata.org/entity/")

# Base URI for resources
BASE_URI = "http://www.semanticweb.org/krr/restaurant-ontology/resource/"

def normalize_string(s):
    """Normalize strings for URI creation - remove special chars, replace spaces with underscores"""
    if not s or s == '?' or s.strip() == '':
        return None
    s = re.sub(r'[^\w\s-]', '', str(s).strip())
    s = re.sub(r'\s+', '_', s)
    return s

def create_uri(entity_type, identifier):
    """Create a proper URI for an entity"""
    normalized = normalize_string(str(identifier))
    if normalized:
        return URIRef(f"{BASE_URI}{entity_type}/{normalized}")
    return None

def load_csv(filepath):
    """Load a CSV file and return list of dictionaries"""
    if not os.path.exists(filepath):
        print(f"Warning: File not found: {filepath}")
        return []
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.DictReader(f)
        return list(reader)

def add_restaurants(g, data_dir):
    """Add restaurant individuals from geoplaces2.csv"""
    print("Processing restaurants (geoplaces2.csv)...")
    places = load_csv(os.path.join(data_dir, 'geoplaces2.csv'))
    
    created_cities = set()
    created_states = set()
    created_countries = set()
    
    for place in places:
        place_id = place.get('placeID')
        if not place_id:
            continue
        
        restaurant_uri = create_uri("Restaurant", place_id)
        
        # Type assertion
        g.add((restaurant_uri, RDF.type, RESTO.RestaurantPlace))
        
        # Basic properties
        name = place.get('name')
        if name and name != '?':
            g.add((restaurant_uri, RESTO.hasName, Literal(name, datatype=XSD.string)))
            g.add((restaurant_uri, RDFS.label, Literal(name, lang='en')))
        
        g.add((restaurant_uri, RESTO.placeID, Literal(place_id, datatype=XSD.string)))
        
        # Address
        address = place.get('address')
        if address and address != '?':
            g.add((restaurant_uri, RESTO.hasAddress, Literal(address, datatype=XSD.string)))
        
        # Geographic coordinates
        lat = place.get('latitude')
        lon = place.get('longitude')
        if lat and lon:
            try:
                geopoint_uri = create_uri("GeoPoint", place_id)
                g.add((geopoint_uri, RDF.type, RESTO.GeoPoint))
                g.add((geopoint_uri, RESTO.hasLatitude, Literal(float(lat), datatype=XSD.decimal)))
                g.add((geopoint_uri, RESTO.hasLongitude, Literal(float(lon), datatype=XSD.decimal)))
                g.add((geopoint_uri, GEO.lat, Literal(float(lat), datatype=XSD.decimal)))
                g.add((geopoint_uri, GEO.long, Literal(float(lon), datatype=XSD.decimal)))
                g.add((restaurant_uri, RESTO.hasGeoPoint, geopoint_uri))
            except ValueError:
                pass
        
        # City
        city = place.get('city')
        if city and city != '?' and city.strip():
            city_normalized = normalize_string(city)
            if city_normalized and city_normalized not in created_cities:
                city_uri = create_uri("City", city_normalized)
                g.add((city_uri, RDF.type, RESTO.City))
                g.add((city_uri, RDFS.label, Literal(city.strip(), lang='en')))
                created_cities.add(city_normalized)
            if city_normalized:
                g.add((restaurant_uri, RESTO.locatedInCity, create_uri("City", city_normalized)))
        
        # State
        state = place.get('state')
        if state and state != '?' and state.strip():
            state_normalized = normalize_string(state)
            if state_normalized and state_normalized not in created_states:
                state_uri = create_uri("State", state_normalized)
                g.add((state_uri, RDF.type, RESTO.State))
                g.add((state_uri, RDFS.label, Literal(state.strip(), lang='en')))
                created_states.add(state_normalized)
            if state_normalized:
                g.add((restaurant_uri, RESTO.locatedInState, create_uri("State", state_normalized)))
        
        # Country
        country = place.get('country')
        if country and country != '?' and country.strip():
            country_normalized = normalize_string(country)
            if country_normalized and country_normalized not in created_countries:
                country_uri = create_uri("Country", country_normalized)
                g.add((country_uri, RDF.type, RESTO.Country))
                g.add((country_uri, RDFS.label, Literal(country.strip(), lang='en')))
                created_countries.add(country_normalized)
            if country_normalized:
                g.add((restaurant_uri, RESTO.locatedInCountry, create_uri("Country", country_normalized)))
        
        # ZIP code
        zipcode = place.get('zip')
        if zipcode and zipcode != '?':
            g.add((restaurant_uri, RESTO.hasZipCode, Literal(zipcode, datatype=XSD.string)))
        
        # URL
        url = place.get('url')
        if url and url != '?' and url != 'no':
            if not url.startswith('http'):
                url = 'http://' + url
            g.add((restaurant_uri, RESTO.hasWebsite, Literal(url, datatype=XSD.anyURI)))
        
        # Alcohol service
        alcohol = place.get('alcohol')
        if alcohol and alcohol != '?':
            alcohol_uri = create_uri("AlcoholService", alcohol.replace('-', '').replace('_', ''))
            g.add((alcohol_uri, RDF.type, RESTO.AlcoholService))
            g.add((alcohol_uri, RDFS.label, Literal(alcohol.replace('_', ' '), lang='en')))
            g.add((restaurant_uri, RESTO.hasAlcoholService, alcohol_uri))
        
        # Smoking policy
        smoking = place.get('smoking_area')
        if smoking and smoking != '?':
            smoking_uri = create_uri("SmokingPolicy", smoking.replace(' ', '_'))
            g.add((smoking_uri, RDF.type, RESTO.SmokingPolicy))
            g.add((smoking_uri, RDFS.label, Literal(smoking.replace('_', ' '), lang='en')))
            g.add((restaurant_uri, RESTO.hasSmokingPolicy, smoking_uri))
        
        # Dress code
        dress = place.get('dress_code')
        if dress and dress != '?':
            dress_uri = create_uri("DressCode", dress)
            g.add((dress_uri, RDF.type, RESTO.DressCode))
            g.add((dress_uri, RDFS.label, Literal(dress, lang='en')))
            g.add((restaurant_uri, RESTO.hasDressCode, dress_uri))
        
        # Accessibility
        accessibility = place.get('accessibility')
        if accessibility and accessibility != '?':
            access_uri = create_uri("Accessibility", accessibility.replace('_', ''))
            g.add((access_uri, RDF.type, RESTO.Accessibility))
            g.add((access_uri, RDFS.label, Literal(accessibility.replace('_', ' '), lang='en')))
            g.add((restaurant_uri, RESTO.hasAccessibility, access_uri))
        
        # Price range
        price = place.get('price')
        if price and price != '?':
            price_uri = create_uri("PriceRange", price)
            g.add((price_uri, RDF.type, RESTO.PriceRange))
            g.add((price_uri, RDFS.label, Literal(price, lang='en')))
            g.add((restaurant_uri, RESTO.hasPriceRange, price_uri))
        
        # Ambience
        ambience = place.get('Rambience')
        if ambience and ambience != '?':
            ambience_uri = create_uri("Ambience", ambience)
            g.add((ambience_uri, RDF.type, RESTO.Ambience))
            g.add((ambience_uri, RDFS.label, Literal(ambience, lang='en')))
            g.add((restaurant_uri, RESTO.hasAmbience, ambience_uri))
        
        # Franchise
        franchise = place.get('franchise')
        if franchise:
            is_franchise = franchise.lower() == 't'
            g.add((restaurant_uri, RESTO.isFranchise, Literal(is_franchise, datatype=XSD.boolean)))
        
        # Area
        area = place.get('area')
        if area and area != '?':
            g.add((restaurant_uri, RESTO.hasArea, Literal(area, datatype=XSD.string)))
        
        # Other services
        services = place.get('other_services')
        if services and services != '?' and services != 'none':
            service_uri = create_uri("OtherServices", services)
            g.add((service_uri, RDF.type, RESTO.OtherServices))
            g.add((service_uri, RDFS.label, Literal(services, lang='en')))
            g.add((restaurant_uri, RESTO.hasOtherServices, service_uri))
    
    print(f"  Added {len(places)} restaurants")
    return len(places)

def add_cuisines(g, data_dir):
    """Add cuisine data from chefmozcuisine.csv"""
    print("Processing cuisines (chefmozcuisine.csv)...")
    cuisines_data = load_csv(os.path.join(data_dir, 'chefmozcuisine.csv'))
    
    created_cuisines = set()
    
    for row in cuisines_data:
        place_id = row.get('placeID')
        cuisine = row.get('Rcuisine')
        
        if not place_id or not cuisine:
            continue
        
        restaurant_uri = create_uri("Restaurant", place_id)
        cuisine_normalized = normalize_string(cuisine)
        
        if cuisine_normalized:
            cuisine_uri = create_uri("Cuisine", cuisine_normalized)
            
            if cuisine_normalized not in created_cuisines:
                g.add((cuisine_uri, RDF.type, RESTO.Cuisine))
                g.add((cuisine_uri, RDFS.label, Literal(cuisine.replace('_', ' ').replace('-', ' '), lang='en')))
                g.add((cuisine_uri, SKOS.prefLabel, Literal(cuisine.replace('_', ' ').replace('-', ' '), lang='en')))
                created_cuisines.add(cuisine_normalized)
            
            g.add((restaurant_uri, RESTO.hasCuisine, cuisine_uri))
    
    print(f"  Added {len(created_cuisines)} unique cuisines, {len(cuisines_data)} cuisine links")
    return len(cuisines_data)

def add_payments(g, data_dir):
    """Add payment methods from chefmozaccepts.csv"""
    print("Processing payment methods (chefmozaccepts.csv)...")
    payments_data = load_csv(os.path.join(data_dir, 'chefmozaccepts.csv'))
    
    payment_mapping = {
        'cash': RESTO.Cash,
        'visa': RESTO.VISA,
        'mastercard-eurocard': RESTO.MasterCardEurocard,
        'american_express': RESTO.AmericanExpress,
        'bank_debit_cards': RESTO.BankDebitCards,
        'discover': RESTO.Discover,
        'diners_club': RESTO.DinersClub,
        'carte_blanche': RESTO.CarteBlanche,
        'checks': RESTO.Checks,
        'gift_certificates': RESTO.GiftCertificates,
        'japan_credit_bureau': RESTO.JapanCreditBureau
    }
    
    for row in payments_data:
        place_id = row.get('placeID')
        payment = row.get('Rpayment')
        
        if not place_id or not payment:
            continue
        
        restaurant_uri = create_uri("Restaurant", place_id)
        payment_key = payment.lower().strip()
        
        if payment_key in payment_mapping:
            g.add((restaurant_uri, RESTO.acceptsPayment, payment_mapping[payment_key]))
        else:
            payment_uri = create_uri("PaymentMethod", normalize_string(payment))
            g.add((payment_uri, RDF.type, RESTO.PaymentMethod))
            g.add((payment_uri, RDFS.label, Literal(payment, lang='en')))
            g.add((restaurant_uri, RESTO.acceptsPayment, payment_uri))
    
    print(f"  Added {len(payments_data)} payment method links")
    return len(payments_data)

def add_parking(g, data_dir):
    """Add parking options from chefmozparking.csv"""
    print("Processing parking options (chefmozparking.csv)...")
    parking_data = load_csv(os.path.join(data_dir, 'chefmozparking.csv'))
    
    created_parking = set()
    
    for row in parking_data:
        place_id = row.get('placeID')
        parking = row.get('parking_lot')
        
        if not place_id or not parking or parking == 'none':
            continue
        
        restaurant_uri = create_uri("Restaurant", place_id)
        parking_normalized = normalize_string(parking)
        
        if parking_normalized:
            parking_uri = create_uri("ParkingOption", parking_normalized)
            
            if parking_normalized not in created_parking:
                g.add((parking_uri, RDF.type, RESTO.ParkingOption))
                g.add((parking_uri, RDFS.label, Literal(parking.replace('_', ' '), lang='en')))
                created_parking.add(parking_normalized)
            
            g.add((restaurant_uri, RESTO.hasParking, parking_uri))
    
    print(f"  Added {len(created_parking)} parking options")
    return len(parking_data)

def add_opening_hours(g, data_dir):
    """Add opening hours from chefmozhours4.csv"""
    print("Processing opening hours (chefmozhours4.csv)...")
    hours_data = load_csv(os.path.join(data_dir, 'chefmozhours4.csv'))
    
    hours_count = 0
    for i, row in enumerate(hours_data):
        place_id = row.get('placeID')
        hours = row.get('hours')
        days = row.get('days')
        
        if not place_id or not hours or not days:
            continue
        
        restaurant_uri = create_uri("Restaurant", place_id)
        hours_uri = create_uri("OpeningHours", f"{place_id}_{i}")
        
        g.add((hours_uri, RDF.type, RESTO.OpeningHours))
        
        hours_clean = hours.strip().rstrip(';')
        if '-' in hours_clean:
            parts = hours_clean.split('-')
            if len(parts) == 2:
                g.add((hours_uri, RESTO.opensAt, Literal(parts[0].strip())))
                g.add((hours_uri, RESTO.closesAt, Literal(parts[1].strip())))
        
        days_clean = days.strip().rstrip(';')
        g.add((hours_uri, RESTO.onDays, Literal(days_clean, datatype=XSD.string)))
        
        g.add((restaurant_uri, RESTO.hasOpeningHours, hours_uri))
        hours_count += 1
    
    print(f"  Added {hours_count} opening hours records")
    return hours_count

def add_consumers(g, data_dir):
    """Add consumer data from userprofile.csv"""
    print("Processing consumers (userprofile.csv)...")
    users = load_csv(os.path.join(data_dir, 'userprofile.csv'))
    
    for user in users:
        user_id = user.get('userID')
        if not user_id:
            continue
        
        consumer_uri = create_uri("Consumer", user_id)
        
        g.add((consumer_uri, RDF.type, RESTO.Consumer))
        g.add((consumer_uri, RESTO.userID, Literal(user_id, datatype=XSD.string)))
        g.add((consumer_uri, RDFS.label, Literal(f"Consumer {user_id}", lang='en')))
        
        lat = user.get('latitude')
        lon = user.get('longitude')
        if lat and lon:
            try:
                geopoint_uri = create_uri("GeoPoint", f"user_{user_id}")
                g.add((geopoint_uri, RDF.type, RESTO.GeoPoint))
                g.add((geopoint_uri, RESTO.hasLatitude, Literal(float(lat), datatype=XSD.decimal)))
                g.add((geopoint_uri, RESTO.hasLongitude, Literal(float(lon), datatype=XSD.decimal)))
                g.add((consumer_uri, RESTO.hasGeoPoint, geopoint_uri))
            except ValueError:
                pass
        
        smoker = user.get('smoker')
        if smoker and smoker != '?':
            is_smoker = smoker.lower() == 'true'
            g.add((consumer_uri, RESTO.isSmoker, Literal(is_smoker, datatype=XSD.boolean)))
        
        drink = user.get('drink_level')
        if drink and drink != '?':
            drink_uri = create_uri("DrinkLevel", normalize_string(drink))
            g.add((drink_uri, RDF.type, RESTO.DrinkLevel))
            g.add((drink_uri, RDFS.label, Literal(drink, lang='en')))
            g.add((consumer_uri, RESTO.hasDrinkLevel, drink_uri))
        
        dress = user.get('dress_preference')
        if dress and dress != '?':
            dress_uri = create_uri("DressCode", normalize_string(dress))
            g.add((dress_uri, RDF.type, RESTO.DressCode))
            g.add((dress_uri, RDFS.label, Literal(dress, lang='en')))
            g.add((consumer_uri, RESTO.hasDressCode, dress_uri))
        
        transport = user.get('transport')
        if transport and transport != '?':
            transport_uri = create_uri("TransportMode", normalize_string(transport))
            g.add((transport_uri, RDF.type, RESTO.TransportMode))
            g.add((transport_uri, RDFS.label, Literal(transport, lang='en')))
            g.add((consumer_uri, RESTO.hasTransportMode, transport_uri))
        
        birth_year = user.get('birth_year')
        if birth_year and birth_year != '?':
            try:
                g.add((consumer_uri, RESTO.hasBirthYear, Literal(int(birth_year), datatype=XSD.integer)))
            except ValueError:
                pass
        
        weight = user.get('weight')
        if weight and weight != '?':
            try:
                g.add((consumer_uri, RESTO.hasWeight, Literal(float(weight), datatype=XSD.decimal)))
            except ValueError:
                pass
        
        height = user.get('height')
        if height and height != '?':
            try:
                g.add((consumer_uri, RESTO.hasHeight, Literal(float(height), datatype=XSD.decimal)))
            except ValueError:
                pass
        
        budget = user.get('budget')
        if budget and budget != '?':
            budget_uri = create_uri("BudgetLevel", budget)
            g.add((budget_uri, RDF.type, RESTO.BudgetLevel))
            g.add((budget_uri, RDFS.label, Literal(budget, lang='en')))
            g.add((consumer_uri, RESTO.hasBudgetLevel, budget_uri))
    
    print(f"  Added {len(users)} consumers")
    return len(users)

def add_user_cuisines(g, data_dir):
    """Add user cuisine preferences from usercuisine.csv"""
    print("Processing user cuisine preferences (usercuisine.csv)...")
    prefs = load_csv(os.path.join(data_dir, 'usercuisine.csv'))
    
    for pref in prefs:
        user_id = pref.get('userID')
        cuisine = pref.get('Rcuisine')
        
        if not user_id or not cuisine:
            continue
        
        consumer_uri = create_uri("Consumer", user_id)
        cuisine_uri = create_uri("Cuisine", normalize_string(cuisine))
        
        g.add((consumer_uri, RESTO.prefersCuisine, cuisine_uri))
    
    print(f"  Added {len(prefs)} user cuisine preferences")
    return len(prefs)

def add_user_payments(g, data_dir):
    """Add user payment methods from userpayment.csv"""
    print("Processing user payment methods (userpayment.csv)...")
    payments = load_csv(os.path.join(data_dir, 'userpayment.csv'))
    
    payment_mapping = {
        'cash': RESTO.Cash,
        'visa': RESTO.VISA,
        'mastercard-eurocard': RESTO.MasterCardEurocard,
        'american_express': RESTO.AmericanExpress,
        'bank_debit_cards': RESTO.BankDebitCards
    }
    
    for payment in payments:
        user_id = payment.get('userID')
        payment_method = payment.get('Upayment')
        
        if not user_id or not payment_method:
            continue
        
        consumer_uri = create_uri("Consumer", user_id)
        payment_key = payment_method.lower().strip()
        
        if payment_key in payment_mapping:
            g.add((consumer_uri, RESTO.usesPaymentMethod, payment_mapping[payment_key]))
    
    print(f"  Added {len(payments)} user payment preferences")
    return len(payments)

def add_ratings(g, data_dir):
    """Add rating data from rating_final.csv"""
    print("Processing ratings (rating_final.csv)...")
    ratings = load_csv(os.path.join(data_dir, 'rating_final.csv'))
    
    for i, rating in enumerate(ratings):
        user_id = rating.get('userID')
        place_id = rating.get('placeID')
        overall = rating.get('rating')
        food = rating.get('food_rating')
        service = rating.get('service_rating')
        
        if not user_id or not place_id:
            continue
        
        rating_uri = create_uri("Rating", f"{user_id}_{place_id}")
        consumer_uri = create_uri("Consumer", user_id)
        restaurant_uri = create_uri("Restaurant", place_id)
        
        g.add((rating_uri, RDF.type, RESTO.RatingEvent))
        g.add((rating_uri, RESTO.ratedBy, consumer_uri))
        g.add((rating_uri, RESTO.ratesPlace, restaurant_uri))
        
        if overall is not None and overall != '':
            try:
                g.add((rating_uri, RESTO.hasOverallRating, Literal(int(overall), datatype=XSD.integer)))
            except ValueError:
                pass
        
        if food is not None and food != '':
            try:
                g.add((rating_uri, RESTO.hasFoodRating, Literal(int(food), datatype=XSD.integer)))
            except ValueError:
                pass
        
        if service is not None and service != '':
            try:
                g.add((rating_uri, RESTO.hasServiceRating, Literal(int(service), datatype=XSD.integer)))
            except ValueError:
                pass
    
    print(f"  Added {len(ratings)} ratings")
    return len(ratings)


def create_knowledge_graph(data_dir, output_file, ontology_file=None):
    """Main function to create the complete knowledge graph"""
    print("=" * 60)
    print("Restaurant Knowledge Graph Builder")
    print("=" * 60)
    
    g = Graph()
    
    g.bind("resto", RESTO)
    g.bind("schema", SCHEMA)
    g.bind("geo", GEO)
    g.bind("skos", SKOS)
    g.bind("owl", OWL)
    g.bind("dc", DC)
    g.bind("wd", WD)
    
    if ontology_file and os.path.exists(ontology_file):
        print(f"\nLoading ontology from: {ontology_file}")
        g.parse(ontology_file, format='xml')
        print(f"  Loaded {len(g)} triples from ontology")
    
    print(f"\nProcessing data from: {data_dir}")
    print("-" * 60)
    
    stats = {}
    
    stats['restaurants'] = add_restaurants(g, data_dir)
    stats['cuisines'] = add_cuisines(g, data_dir)
    stats['payments'] = add_payments(g, data_dir)
    stats['parking'] = add_parking(g, data_dir)
    stats['hours'] = add_opening_hours(g, data_dir)
    stats['consumers'] = add_consumers(g, data_dir)
    stats['user_cuisines'] = add_user_cuisines(g, data_dir)
    stats['user_payments'] = add_user_payments(g, data_dir)
    stats['ratings'] = add_ratings(g, data_dir)
    
    print("\n" + "=" * 60)
    print("CONVERSION COMPLETE")
    print("=" * 60)
    print(f"\nTotal triples: {len(g)}")
    print("\nBreakdown:")
    for key, value in stats.items():
        print(f"  {key}: {value} records")
    
    print(f"\nSaving to: {output_file}")
    g.serialize(destination=output_file, format='turtle')
    print("Done!")
    
    return g, stats


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Convert Restaurant CSV data to RDF')
    parser.add_argument('--data-dir', default='../data/raw', help='Directory containing CSV files')
    parser.add_argument('--output', default='../rdf/dataset.ttl', help='Output TTL file path')
    parser.add_argument('--ontology', default='../ontology/tbox.owl', help='Ontology file to include')
    
    args = parser.parse_args()
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(script_dir, args.data_dir)
    output_file = os.path.join(script_dir, args.output)
    ontology_file = os.path.join(script_dir, args.ontology)
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    create_knowledge_graph(data_dir, output_file, ontology_file)


if __name__ == '__main__':
    main()
