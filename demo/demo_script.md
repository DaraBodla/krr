# Demo Script - Restaurant Knowledge Graph
## KRR Project Viva Presentation (5-8 minutes)

---

## Part 1: Introduction (1 minute)

### Slide: Project Overview
"Our project creates a Knowledge Graph for Restaurant Recommendations using the UCI Restaurant Dataset from Mexico."

**Key Points:**
- Domain: Restaurant recommendation systems
- Dataset: 130 restaurants, 138 consumers, 1,161 ratings
- Technologies: OWL2, RDFLib, GraphDB, SPARQL

### Show: Dataset Files
```
Navigate to: data/raw/
Show files: geoplaces2.csv, rating_final.csv, userprofile.csv
```

---

## Part 2: Ontology Design (2 minutes)

### Open Protégé with tbox.owl

**Demonstrate Classes (32 total):**
1. Core classes: RestaurantPlace, Consumer, RatingEvent, Cuisine
2. **Enumeration**: PaymentMethod (show owl:oneOf)
3. **Intersection**: ConvenientRestaurant (VISA + Parking)
4. **Union**: ContactableRestaurant (Website OR OtherServices)
5. **Complement**: NoParkingRestaurant

**Demonstrate Properties:**
1. Object Properties (26): hasCuisine, ratesPlace, acceptsPayment
2. **Functional**: hasGeoPoint (exactly one location)
3. **Inverse Functional**: hasPlaceIdentifier
4. Datatype Properties (20): hasName, hasLatitude, hasOverallRating

**Script:**
"Our ontology has 32 classes including defined classes using OWL constructs:
- PaymentMethod is an enumeration of 11 payment types
- ConvenientRestaurant uses intersection: accepts VISA AND has parking
- NoParkingRestaurant uses complement: NOT having parking"

---

## Part 3: Reasoning Demo (1.5 minutes)

### In Protégé: Run HermiT Reasoner

1. Click **Reasoner → Start HermiT**
2. Show: "Ontology is consistent" ✓

### Show Inferred Types:
Navigate to: `Restaurant/Manual_ConvenientBistro`

**Before Reasoning:**
- Type: RestaurantPlace

**After Reasoning:**
- Type: RestaurantPlace
- Type: ConvenientRestaurant (INFERRED!) ✓

**Script:**
"When we run the HermiT reasoner, it automatically classifies Manual_ConvenientBistro 
as a ConvenientRestaurant because it accepts VISA and has parking - matching our 
intersection class definition."

---

## Part 4: Data Conversion & Statistics (1 minute)

### Show: RDF Generation Script
```bash
cd mapping/
python build_rdf.py
```

### Display Statistics:
```
Total Triples: 27,210
- Restaurants: 130
- Consumers: 138  
- Ratings: 1,161
- Cuisines: 59
- Opening Hours: 2,339
```

**Script:**
"Our Python script using RDFLib converted all CSV files to RDF, generating over 
27,000 triples following our ontology schema."

---

## Part 5: SPARQL Queries (1.5 minutes)

### Open GraphDB SPARQL Interface

### Query 1: Top Rated Restaurants
```sparql
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>

SELECT ?name (AVG(?rating) AS ?avgRating) (COUNT(*) AS ?numRatings)
WHERE {
    ?r a resto:RatingEvent ;
       resto:ratesPlace ?restaurant ;
       resto:hasOverallRating ?rating .
    ?restaurant resto:hasName ?name .
}
GROUP BY ?name
HAVING (COUNT(*) >= 3)
ORDER BY DESC(?avgRating)
LIMIT 5
```

**Show Results:** Top 5 restaurants with ratings

### Query 2: Cuisine Analysis
```sparql
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>

SELECT ?cuisine (COUNT(DISTINCT ?r) AS ?numRestaurants)
WHERE {
    ?r resto:hasCuisine ?c .
    ?c rdfs:label ?cuisine .
}
GROUP BY ?cuisine
ORDER BY DESC(?numRestaurants)
LIMIT 10
```

**Show Results:** Mexican cuisine dominates

---

## Part 6: Wikidata Integration (1 minute)

### Show: links.ttl file
```turtle
res:Country/Mexico owl:sameAs wd:Q96 .
res:City/Cuernavaca owl:sameAs wd:Q187866 .
res:Cuisine/Mexican owl:sameAs wd:Q207858 .
```

### Federated Query Demo:
```sparql
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>

SELECT ?localCity ?wikidataLabel ?population
WHERE {
    ?localCity a resto:City ;
               owl:sameAs ?wdCity .
    
    SERVICE <https://query.wikidata.org/sparql> {
        ?wdCity rdfs:label ?wikidataLabel ;
                wdt:P1082 ?population .
        FILTER(LANG(?wikidataLabel) = "en")
    }
}
```

**Script:**
"We created 52 owl:sameAs links to Wikidata for cities, states, cuisines, and 
restaurant chains. This federated query enriches our local city data with 
population information from Wikidata."

---

## Part 7: Visualization (30 seconds)

### Show GraphDB Visualization
1. Navigate to **Explore → Visual graph**
2. Start from: `Restaurant/135085`
3. Expand connections: hasCuisine, locatedInCity, ratings

**Show:** Consumer → RatingEvent → Restaurant → Cuisine graph

---

## Part 8: Reflection & Conclusion (30 seconds)

### Key Achievements:
1. **Semantic Integration**: CSV data now queryable with SPARQL
2. **Reasoning**: Automatic classification via OWL constructs
3. **Interlinking**: Connected to global knowledge (Wikidata)
4. **Competency**: All 15 questions answerable

### Limitations:
- Dataset from 2012 (restaurants may have closed)
- Limited geographic precision for linking
- No real-time updates

### Impact:
"Linked Data enables cross-referencing with external sources that CSV alone 
cannot provide. A recommendation system could now combine local ratings with 
global cuisine information from Wikidata."

---

## Q&A Preparation

**Likely Questions:**

Q: Why use OWL2-RL?
A: Supports reasoning with defined classes while remaining decidable and efficient.

Q: How do you ensure link quality?
A: Manual verification for key entities; automated matching for cuisines using labels.

Q: What would you do differently?
A: Add SHACL validation, implement a recommendation algorithm, use more sophisticated 
entity linking (e.g., with disambiguation).

---

## Demo Checklist

- [ ] Protégé open with tbox.owl
- [ ] GraphDB running with data loaded
- [ ] SPARQL queries ready to paste
- [ ] links.ttl file open
- [ ] Visualization prepared
- [ ] Screenshots for backup (in case of technical issues)
