# GraphDB Endpoint Setup Guide

## Overview
This guide explains how to set up the Restaurant Knowledge Graph in GraphDB Free edition for SPARQL querying and federated queries.

## Prerequisites
- GraphDB Free (Download from: https://graphdb.ontotext.com/)
- Java 11+ installed
- At least 2GB RAM available

## Installation Steps

### 1. Install GraphDB
```bash
# Download GraphDB Free from Ontotext website
# Extract and run:
./graphdb
```

### 2. Create Repository

1. Open GraphDB Workbench: http://localhost:7200
2. Go to **Setup → Repositories → Create new repository**
3. Configure:
   - **Repository ID**: `restaurant-kg`
   - **Repository title**: Restaurant Knowledge Graph
   - **Ruleset**: OWL2-RL (for reasoning)
   - **Base URL**: `http://www.semanticweb.org/krr/restaurant-ontology/`
   - **Enable OWL reasoning**: Yes

### 3. Import Data

#### Import Order (Important!):
1. First: `ontology/tbox.owl` (T-Box schema)
2. Second: `rdf/dataset.ttl` (A-Box data)
3. Third: `rdf/links.ttl` (owl:sameAs links)
4. Optional: `ontology/manual_10_individuals.owl` (Manual examples)

#### Import Steps:
1. Go to **Import → RDF**
2. Click **Upload RDF files**
3. Select files in order above
4. Set **Base IRI**: `http://www.semanticweb.org/krr/restaurant-ontology/`
5. Click **Import**

### 4. Verify Import

Go to **Explore → Graphs overview** to see:
- Total triples: ~27,500+
- Named graphs imported

### 5. Run Test Query

Go to **SPARQL** tab and run:
```sparql
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT (COUNT(?r) AS ?totalRestaurants)
WHERE {
    ?r a resto:RestaurantPlace .
}
```

Expected result: ~130+ restaurants

## Enable Federation for Wikidata

### 1. Configure Federation
1. Go to **Setup → Repositories**
2. Edit `restaurant-kg` repository
3. Enable **FedX Federation**
4. Add remote endpoint:
   - **Name**: Wikidata
   - **URL**: `https://query.wikidata.org/sparql`

### 2. Test Federated Query
```sparql
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>

SELECT ?country ?countryLabel
WHERE {
    SERVICE <https://query.wikidata.org/sparql> {
        wd:Q96 rdfs:label ?countryLabel .
        FILTER(LANG(?countryLabel) = "en")
    }
}
LIMIT 1
```

## SPARQL Endpoint URLs

After setup, your endpoints will be:
- **Web UI**: http://localhost:7200
- **SPARQL Endpoint**: http://localhost:7200/repositories/restaurant-kg
- **SPARQL Update**: http://localhost:7200/repositories/restaurant-kg/statements

## Screenshots to Capture

For your report, capture screenshots of:
1. Repository creation dialog
2. Data import success screen
3. Graphs overview showing triple count
4. SPARQL query results
5. Federation configuration (if enabled)
6. Reasoner inference results

## Reasoning Verification

After import, verify reasoning by checking inferred types:

```sparql
PREFIX resto: <http://www.semanticweb.org/krr/restaurant-ontology#>

# Check ConvenientRestaurant inference
SELECT ?restaurant ?name
WHERE {
    ?restaurant a resto:ConvenientRestaurant ;
                resto:hasName ?name .
}
LIMIT 10
```

## Alternative: Virtuoso Setup

If using Virtuoso instead of GraphDB:

1. Install Virtuoso Open Source
2. Start: `virtuoso-t +foreground`
3. Access Conductor: http://localhost:8890/conductor
4. Create graph: `http://www.semanticweb.org/krr/restaurant-ontology/`
5. Upload TTL files via Conductor or iSQL

## Troubleshooting

### Out of Memory
- Increase heap: `export JAVA_OPTS="-Xmx4g"`
- Restart GraphDB

### Import Fails
- Check file encoding (UTF-8)
- Validate TTL syntax: `rapper -i turtle dataset.ttl`

### Federation Timeout
- Increase timeout in repository settings
- Limit result size in queries

## Statistics Summary

| Metric | Value |
|--------|-------|
| Total Triples | ~27,210 |
| Restaurants | 130 |
| Consumers | 138 |
| Ratings | 1,161 |
| Cuisines | 59 |
| owl:sameAs Links | ~52 |
