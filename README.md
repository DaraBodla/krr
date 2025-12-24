# Restaurant Knowledge Graph - KRR Project

## Project Overview

This project creates a **Knowledge Graph** for restaurant recommendations using the UCI Restaurant Data with Consumer Ratings dataset. The knowledge graph enables semantic querying, reasoning, and interlinking with external knowledge bases like Wikidata.

**Domain**: Restaurant Recommendation Systems  
**Dataset Source**: UCI Machine Learning Repository / Kaggle  
**Institution**: GIKI (Ghulam Ishaq Khan Institute)  
**Course**: Knowledge Representation and Reasoning - Fall 2025  
**Instructor**: Dr. Khurram Jadoon

## Dataset Statistics

| Entity | Count |
|--------|-------|
| Restaurants | 130 |
| Consumers | 138 |
| Ratings | 1,161 |
| Cuisines | 59 unique types |
| Opening Hours Records | 2,339 |
| **Total RDF Triples** | **27,210** |

## Project Structure

```
KRR_Project/
├── data/
│   └── raw/                     # Original CSV files from dataset
│
├── ontology/
│   ├── tbox.owl                 # T-Box: Ontology schema (no individuals)
│   ├── abox.owl                 # A-Box: Ontology + all individuals
│   └── manual_10_individuals.owl # 12 hand-annotated individuals
│
├── mapping/
│   ├── mapping_spec.md          # Mapping rules documentation
│   └── build_rdf.py             # CSV to RDF conversion script
│
├── rdf/
│   ├── dataset.ttl              # Generated RDF triples (Turtle)
│   └── links.ttl                # owl:sameAs links to Wikidata/DBpedia
│
├── sparql/
│   ├── competency_queries.sparql    # 15 competency questions
│   └── federated_queries.sparql     # 7 federated queries (Wikidata)
│
├── scripts/
│   ├── reasoning.py             # Python script for OWL reasoning
│   └── sparql_queries.py        # Python script for SPARQL queries
│
├── app/
│   └── streamlit_app.py         # Streamlit end-user application
│
├── publish/
│   └── endpoint_setup.md        # GraphDB/Virtuoso setup guide
│
├── report/
│   └── KRR_Project_Report.docx  # Final project report
│
├── demo/
│   └── demo_script.md           # Viva presentation script
│
├── requirements.txt             # Python dependencies
├── HOW_TO_USE.md               # Detailed usage guide
└── README.md                    # This file
```

## Ontology Highlights

### Classes (32 total)
- **Core**: RestaurantPlace, Consumer, RatingEvent, Cuisine, PaymentMethod
- **Enumeration**: PaymentMethod ≡ {Cash, VISA, MasterCard, ...}
- **Intersection**: ConvenientRestaurant ≡ RestaurantPlace ⊓ acceptsVISA ⊓ hasParking
- **Union**: ContactableRestaurant ≡ HasWebsite ⊔ HasOtherServices
- **Complement**: NoParkingRestaurant ≡ RestaurantPlace ⊓ ¬hasParking

### Properties
- **Object Properties**: 26 (hasCuisine, ratesPlace, acceptsPayment, etc.)
- **Functional**: hasGeoPoint (exactly one location per restaurant)
- **Inverse Functional**: hasPlaceIdentifier (unique identifier)
- **Datatype Properties**: 20 (hasName, hasLatitude, hasOverallRating, etc.)

### Vocabulary Reuse
- Schema.org: Restaurant, Place, Person, City
- WGS84 Geo: lat, long, Point
- SKOS: Concept, prefLabel
- OWL: sameAs
- Dublin Core: title, description

## Competency Questions

1. Which restaurants have the highest average overall rating?
2. Which restaurants are preferred by users with low budget?
3. Which cuisines receive the highest service rating?
4. Which restaurants accept VISA and have parking?
5. Which restaurants are open late and rated highly for food?
6. Which users rate Mexican cuisine restaurants highest?
7. Which cities have the highest concentration of highly rated restaurants?
8. What is the average rating by price range?
9. Which restaurants serve multiple cuisine types?
10. Which consumers prefer cash and Mexican cuisine?
11. Which restaurants have the best food-to-service ratio?
12. What are the most common cuisine types?
13. Which restaurants accept credit cards but have no parking?
14. What is the distribution of consumers by budget level?
15. Which restaurants in San Luis Potosi have the best ratings?

## Wikidata Links

52 owl:sameAs links created to:
- Countries (Mexico)
- States (Morelos, San Luis Potosi, Tamaulipas)
- Cities (Cuernavaca, San Luis Potosi, Jiutepec, Victoria)
- Cuisines (Mexican, Italian, Japanese, etc.)
- Restaurant Chains (McDonald's, KFC, Sanborns)

## How to Run

### Prerequisites
- Python 3.8+
- Protégé 5.x (for ontology editing)
- GraphDB Free (for SPARQL endpoint)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate RDF from CSV (if needed)
```bash
cd mapping/
python build_rdf.py --data-dir ../data/raw --output ../rdf/dataset.ttl
```

### 3. Run SPARQL Queries via Python
```bash
cd scripts/
python sparql_queries.py
```

### 4. Run Reasoning via Python
```bash
cd scripts/
python reasoning.py ../ontology/tbox.owl
```

### 5. Launch Streamlit Application
```bash
cd app/
streamlit run streamlit_app.py
```
Then open http://localhost:8501 in your browser.

### 6. Load into GraphDB (for SPARQL endpoint)
1. Create repository named `restaurant-kg`
2. Import files in order:
   - ontology/tbox.owl
   - rdf/dataset.ttl
   - rdf/links.ttl

### 7. Open in Protégé (for reasoning)
- Open `ontology/tbox.owl` or `ontology/abox.owl`
- Start HermiT reasoner
- Check for inferred class memberships

## Technologies Used

- **Ontology Language**: OWL 2
- **Serialization**: RDF/XML, Turtle
- **RDF Library**: RDFLib (Python)
- **Reasoning**: OWLReady2, HermiT
- **Triple Store**: GraphDB Free
- **Editor**: Protégé 5.x
- **External KB**: Wikidata, DBpedia
- **Web Application**: Streamlit
- **Visualization**: Plotly

## Evaluation Rubric Compliance

| # | Criteria | Status |
|---|----------|--------|
| 1 | Introduction to the Domain | ✓ Complete |
| 2 | Motivation and Target Application | ✓ Complete |
| 3 | Conceptual Model | ✓ Complete |
| 4 | Ontology Design (32 classes, 46 properties) | ✓ Complete |
| 5 | Ontology Visualization in Protege | ✓ Ready |
| 6 | Graph Generation and Validation in Protege | ✓ Complete |
| 7 | Graph Generation using Python | ✓ Complete |
| 8 | Graph Visualization using GraphDB | ✓ Ready |
| 9 | Reasoning Scenarios (Protege) | ✓ Complete |
| 10 | Reasoning in Code (Python) | ✓ Complete |
| 11 | SPARQL Endpoint (GraphDB) | ✓ Ready |
| 12 | SPARQL Queries via GraphDB | ✓ Complete |
| 13 | SPARQL Queries via Code | ✓ Complete |
| 14 | End User Application (Streamlit) | ✓ BONUS Complete |

## Team

KRR Project Team - GIKI

## License

This project uses the UCI Restaurant Dataset which is publicly available for research purposes.
