# Mapping Specification: CSV to RDF

## Overview
This document describes the mapping rules used to convert the UCI Restaurant Dataset CSV files to RDF triples following the Restaurant Ontology schema.

## URI Scheme

### Base URI
```
http://www.semanticweb.org/krr/restaurant-ontology/resource/
```

### Entity URIs
| Entity Type | URI Pattern | Example |
|-------------|-------------|---------|
| Restaurant | `{base}/Restaurant/{placeID}` | `Restaurant/135085` |
| Consumer | `{base}/Consumer/{userID}` | `Consumer/U1077` |
| Rating | `{base}/Rating/{userID}_{placeID}` | `Rating/U1077_135085` |
| Cuisine | `{base}/Cuisine/{cuisineName}` | `Cuisine/Mexican` |
| City | `{base}/City/{cityName}` | `City/San_Luis_Potosi` |
| State | `{base}/State/{stateName}` | `State/Morelos` |
| Country | `{base}/Country/{countryName}` | `Country/Mexico` |
| GeoPoint | `{base}/GeoPoint/{placeID}` | `GeoPoint/135085` |
| OpeningHours | `{base}/OpeningHours/{placeID}_{index}` | `OpeningHours/135085_0` |
| ParkingOption | `{base}/ParkingOption/{type}` | `ParkingOption/public` |

## CSV to RDF Mappings

### 1. geoplaces2.csv → RestaurantPlace
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| placeID | resto:placeID | String literal |
| name | resto:hasName, rdfs:label | |
| latitude | resto:hasLatitude (via GeoPoint) | decimal |
| longitude | resto:hasLongitude (via GeoPoint) | decimal |
| address | resto:hasAddress | |
| city | resto:locatedInCity | Links to City individual |
| state | resto:locatedInState | Links to State individual |
| country | resto:locatedInCountry | Links to Country individual |
| zip | resto:hasZipCode | |
| url | resto:hasWebsite | anyURI |
| alcohol | resto:hasAlcoholService | Links to AlcoholService |
| smoking_area | resto:hasSmokingPolicy | Links to SmokingPolicy |
| dress_code | resto:hasDressCode | Links to DressCode |
| accessibility | resto:hasAccessibility | Links to Accessibility |
| price | resto:hasPriceRange | Links to PriceRange |
| Rambience | resto:hasAmbience | Links to Ambience |
| franchise | resto:isFranchise | boolean (t/f) |
| area | resto:hasArea | open/closed |
| other_services | resto:hasOtherServices | Links to OtherServices |

### 2. chefmozcuisine.csv → hasCuisine relation
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| placeID | Subject: Restaurant/{placeID} | |
| Rcuisine | resto:hasCuisine | Links to Cuisine individual |

### 3. chefmozaccepts.csv → acceptsPayment relation
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| placeID | Subject: Restaurant/{placeID} | |
| Rpayment | resto:acceptsPayment | Links to PaymentMethod individual |

**Payment Method Mapping:**
- cash → resto:Cash
- VISA/Visa → resto:VISA  
- MasterCard-Eurocard → resto:MasterCardEurocard
- American_Express → resto:AmericanExpress
- bank_debit_cards → resto:BankDebitCards
- Discover → resto:Discover
- Diners_Club → resto:DinersClub
- Carte_Blanche → resto:CarteBlanche
- checks → resto:Checks
- gift_certificates → resto:GiftCertificates
- Japan_Credit_Bureau → resto:JapanCreditBureau

### 4. chefmozparking.csv → hasParking relation
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| placeID | Subject: Restaurant/{placeID} | |
| parking_lot | resto:hasParking | Links to ParkingOption; 'none' = no triple |

### 5. chefmozhours4.csv → hasOpeningHours relation
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| placeID | Subject: Restaurant/{placeID} | |
| hours | resto:opensAt, resto:closesAt | Parsed from "HH:MM-HH:MM;" |
| days | resto:onDays | Days of week |

### 6. userprofile.csv → Consumer
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| userID | resto:userID, rdfs:label | |
| latitude, longitude | resto:hasGeoPoint | Links to GeoPoint |
| smoker | resto:isSmoker | boolean |
| drink_level | resto:hasDrinkLevel | Links to DrinkLevel |
| dress_preference | resto:hasDressCode | Links to DressCode |
| transport | resto:hasTransportMode | Links to TransportMode |
| birth_year | resto:hasBirthYear | integer |
| weight | resto:hasWeight | decimal |
| height | resto:hasHeight | decimal |
| budget | resto:hasBudgetLevel | Links to BudgetLevel |

### 7. usercuisine.csv → prefersCuisine relation
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| userID | Subject: Consumer/{userID} | |
| Rcuisine | resto:prefersCuisine | Links to Cuisine |

### 8. userpayment.csv → usesPaymentMethod relation
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| userID | Subject: Consumer/{userID} | |
| Upayment | resto:usesPaymentMethod | Links to PaymentMethod |

### 9. rating_final.csv → RatingEvent
| CSV Column | RDF Property | Notes |
|------------|--------------|-------|
| userID | resto:ratedBy | Links to Consumer |
| placeID | resto:ratesPlace | Links to Restaurant |
| rating | resto:hasOverallRating | integer (0-2) |
| food_rating | resto:hasFoodRating | integer (0-2) |
| service_rating | resto:hasServiceRating | integer (0-2) |

## Vocabulary Reuse

The ontology reuses these standard vocabularies:
- **Schema.org**: schema:Restaurant, schema:Place, schema:Person, schema:City
- **WGS84 Geo**: geo:lat, geo:long, geo:Point
- **SKOS**: skos:Concept, skos:prefLabel
- **OWL**: owl:sameAs (for interlinking)
- **Dublin Core**: dc:title, dc:description, dc:creator

## String Normalization

All strings used in URIs are normalized:
1. Strip leading/trailing whitespace
2. Remove special characters (except alphanumeric, spaces, hyphens)
3. Replace spaces with underscores
4. Skip empty or '?' values

## Statistics

After conversion:
- **Total Triples**: 27,210
- **Restaurants**: 130
- **Consumers**: 138
- **Ratings**: 1,161
- **Cuisines**: 59 unique types
- **Opening Hours Records**: 2,339
