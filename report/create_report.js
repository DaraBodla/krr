const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, 
        Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType, 
        PageNumber, LevelFormat, ShadingType } = require('docx');
const fs = require('fs');

// Border style for tables
const tableBorder = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const cellBorders = { top: tableBorder, bottom: tableBorder, left: tableBorder, right: tableBorder };

// Create the document
const doc = new Document({
    styles: {
        default: { document: { run: { font: "Arial", size: 24 } } },
        paragraphStyles: [
            { id: "Title", name: "Title", basedOn: "Normal",
              run: { size: 56, bold: true, color: "000000", font: "Arial" },
              paragraph: { spacing: { before: 240, after: 120 }, alignment: AlignmentType.CENTER } },
            { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
              run: { size: 32, bold: true, color: "1a5276", font: "Arial" },
              paragraph: { spacing: { before: 400, after: 200 }, outlineLevel: 0 } },
            { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
              run: { size: 28, bold: true, color: "2874a6", font: "Arial" },
              paragraph: { spacing: { before: 300, after: 150 }, outlineLevel: 1 } },
            { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
              run: { size: 24, bold: true, color: "333333", font: "Arial" },
              paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 2 } },
        ]
    },
    numbering: {
        config: [
            { reference: "bullet-list",
              levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
                style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
            { reference: "numbered-list",
              levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
                style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
            { reference: "requirements-list",
              levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
                style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }
        ]
    },
    sections: [{
        properties: {
            page: { margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } }
        },
        headers: {
            default: new Header({ children: [
                new Paragraph({ alignment: AlignmentType.RIGHT, children: [
                    new TextRun({ text: "KRR Project Report - Restaurant Knowledge Graph", italics: true, size: 20 })
                ]})
            ]})
        },
        footers: {
            default: new Footer({ children: [
                new Paragraph({ alignment: AlignmentType.CENTER, children: [
                    new TextRun({ text: "Page ", size: 20 }),
                    new TextRun({ children: [PageNumber.CURRENT], size: 20 }),
                    new TextRun({ text: " of ", size: 20 }),
                    new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 20 })
                ]})
            ]})
        },
        children: [
            // Title Page
            new Paragraph({ spacing: { before: 2000 }, children: [] }),
            new Paragraph({ heading: HeadingLevel.TITLE, children: [
                new TextRun("Restaurant Knowledge Graph")
            ]}),
            new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200 }, children: [
                new TextRun({ text: "Knowledge Representation and Reasoning", size: 32 })
            ]}),
            new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 100 }, children: [
                new TextRun({ text: "Course Project - Fall 2025", size: 28 })
            ]}),
            new Paragraph({ spacing: { before: 1500 }, children: [] }),
            new Paragraph({ alignment: AlignmentType.CENTER, children: [
                new TextRun({ text: "Submitted to:", size: 24 })
            ]}),
            new Paragraph({ alignment: AlignmentType.CENTER, children: [
                new TextRun({ text: "Dr. Khurram Jadoon", bold: true, size: 28 })
            ]}),
            new Paragraph({ spacing: { before: 500 }, children: [] }),
            new Paragraph({ alignment: AlignmentType.CENTER, children: [
                new TextRun({ text: "GIKI - Ghulam Ishaq Khan Institute", size: 24 })
            ]}),
            new Paragraph({ alignment: AlignmentType.CENTER, children: [
                new TextRun({ text: "December 2025", size: 24 })
            ]}),
            
            // Section 1: Introduction
            new Paragraph({ pageBreakBefore: true, heading: HeadingLevel.HEADING_1, children: [
                new TextRun("1. Introduction to the Domain")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("This project develops a Knowledge Graph for restaurant recommendation systems using semantic web technologies. The domain of restaurant recommendations is particularly well-suited for knowledge representation due to the rich interconnections between entities such as restaurants, consumers, cuisines, ratings, and geographic locations.")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Restaurant recommendation systems are ubiquitous in modern applications, from Yelp to Google Maps. However, traditional systems rely on simple keyword matching and collaborative filtering. By converting restaurant data into a knowledge graph with formal ontological representation, we enable sophisticated querying, reasoning, and integration with external knowledge bases like Wikidata.")
            ]}),
            
            // Section 2: Motivation
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("2. Motivation and Target Application Use Case")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("2.1 Why This Dataset?")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The UCI Restaurant & Consumer Data was selected for several compelling reasons:")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Rich multi-dimensional data: The dataset contains 130 restaurants with 21 attributes, 138 consumers with 19 attributes, and 1,161 ratings with 3 rating dimensions (overall, food, service).")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Real-world complexity: Multiple related CSV files (9 total) that must be integrated, representing real-world data integration challenges.")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Not yet published as Linked Data: Our search confirmed this dataset has not been converted to RDF/OWL format, making it a novel contribution.")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Interlinking potential: Mexican cities, cuisines, and restaurant chains can be linked to Wikidata and DBpedia.")
            ]}),
            
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("2.2 Target Application")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The primary application is an intelligent restaurant recommendation system that can:")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Answer complex queries like \"Find highly-rated Mexican restaurants that accept credit cards and have parking\"")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Perform reasoning to classify restaurants automatically (e.g., ConvenientRestaurant, FamilyFriendlyRestaurant)")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Integrate with Wikidata to enrich restaurant and location information")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Provide a user-friendly Streamlit interface for end-users")
            ]}),
            
            // Section 3: Dataset Description
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("3. Dataset Description")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The dataset originates from the UCI Machine Learning Repository and contains consumer preferences and ratings for restaurants in Mexico (primarily San Luis Potosí, Cuernavaca, and Victoria).")
            ]}),
            
            // Dataset Statistics Table
            new Table({
                columnWidths: [4680, 4680],
                rows: [
                    new TableRow({
                        tableHeader: true,
                        children: [
                            new TableCell({ borders: cellBorders, shading: { fill: "1a5276", type: ShadingType.CLEAR },
                                children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
                                    new TextRun({ text: "Dataset File", bold: true, color: "FFFFFF" })
                                ]})] }),
                            new TableCell({ borders: cellBorders, shading: { fill: "1a5276", type: ShadingType.CLEAR },
                                children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
                                    new TextRun({ text: "Description", bold: true, color: "FFFFFF" })
                                ]})] })
                        ]
                    }),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("geoplaces2.csv")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("130 restaurants with 21 attributes")] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("rating_final.csv")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("1,161 ratings (overall, food, service)")] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("userprofile.csv")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("138 consumers with preferences")] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("chefmozcuisine.csv")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("916 restaurant-cuisine mappings")] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("chefmozaccepts.csv")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("1,314 payment method acceptances")] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("chefmozhours4.csv")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("2,339 opening hours records")] })] })
                    ]})
                ]
            }),
            
            // Section 4: Competency Questions
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("4. Competency Questions")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The following competency questions guided the ontology design and are validated through SPARQL queries:")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which restaurants have the highest average overall rating?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which restaurants are preferred by users with low budget?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which cuisines receive the highest service rating?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which restaurants accept VISA and have parking?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which restaurants are open late and rated highly for food?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which users rate Mexican cuisine restaurants highest?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which cities have the highest concentration of highly rated restaurants?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("What is the average rating by price range?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which restaurants serve multiple cuisine types?")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Which consumers prefer cash payment and Mexican cuisine?")
            ]}),
            
            // Section 5: Conceptual Model
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("5. Conceptual Model")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The conceptual model represents the T-Box schema of our knowledge base. The core entities and their relationships are:")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("5.1 Core Classes")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "RestaurantPlace", bold: true }),
                new TextRun(": Central entity representing dining establishments with attributes like name, location, price range, and services.")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Consumer", bold: true }),
                new TextRun(": Users who rate restaurants, with demographics and preferences.")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "RatingEvent", bold: true }),
                new TextRun(": The act of a consumer rating a restaurant (ternary relationship).")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Cuisine", bold: true }),
                new TextRun(": Types of food served (Mexican, Italian, Japanese, etc.).")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "PaymentMethod", bold: true }),
                new TextRun(": Enumeration class with 11 payment types.")
            ]}),
            
            // Section 6: Ontology Design
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("6. Ontology Design")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("6.1 Classes (32 total)")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The ontology contains 32 classes, exceeding the minimum requirement of 20. Key class types include:")
            ]}),
            
            // Requirements Table
            new Table({
                columnWidths: [3120, 3120, 3120],
                rows: [
                    new TableRow({
                        tableHeader: true,
                        children: [
                            new TableCell({ borders: cellBorders, shading: { fill: "1a5276", type: ShadingType.CLEAR },
                                children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
                                    new TextRun({ text: "Requirement", bold: true, color: "FFFFFF" })
                                ]})] }),
                            new TableCell({ borders: cellBorders, shading: { fill: "1a5276", type: ShadingType.CLEAR },
                                children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
                                    new TextRun({ text: "Implementation", bold: true, color: "FFFFFF" })
                                ]})] }),
                            new TableCell({ borders: cellBorders, shading: { fill: "1a5276", type: ShadingType.CLEAR },
                                children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
                                    new TextRun({ text: "Status", bold: true, color: "FFFFFF" })
                                ]})] })
                        ]
                    }),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("20+ classes")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("32 classes defined")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("Enumeration class")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("PaymentMethod (11 values)")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("Cardinality restriction")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("RatingEvent: exactly 1 Consumer")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("Union class")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("ContactableRestaurant")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("Intersection class")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("ConvenientRestaurant")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("Complement class")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("NoParkingRestaurant")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("7+ object properties")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("26 object properties")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]}),
                    new TableRow({ children: [
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("7+ datatype properties")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun("20 datatype properties")] })] }),
                        new TableCell({ borders: cellBorders, children: [new Paragraph({ children: [new TextRun({ text: "✓ Met", color: "27ae60" })] })] })
                    ]})
                ]
            }),
            
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("6.2 Vocabulary Reuse")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The ontology reuses established vocabularies:")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Schema.org", bold: true }),
                new TextRun(": Restaurant, Place, Person, City classes")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "WGS84 Geo", bold: true }),
                new TextRun(": geo:lat, geo:long for coordinates")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "SKOS", bold: true }),
                new TextRun(": skos:Concept, skos:prefLabel for cuisines")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Dublin Core", bold: true }),
                new TextRun(": dc:title, dc:description for metadata")
            ]}),
            
            // Section 7: RDF Conversion
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("7. RDF/OWL Conversion")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The dataset was converted to RDF using a custom Python script (build_rdf.py) with the RDFLib library. The conversion process:")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Loads each CSV file and maps columns to ontology properties")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Creates URIs following a consistent pattern: {base}/resource/{EntityType}/{identifier}")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Handles missing values and normalizes strings for URI creation")
            ]}),
            new Paragraph({ numbering: { reference: "numbered-list", level: 0 }, children: [
                new TextRun("Outputs Turtle format for human readability")
            ]}),
            new Paragraph({ spacing: { before: 200, after: 200 }, children: [
                new TextRun({ text: "Result: 27,210 triples generated", bold: true })
            ]}),
            
            // Section 8: Linked Data Publishing
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("8. Linked Data Publishing & Interlinking")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("8.1 Wikidata Links")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("52 owl:sameAs links were created to connect local entities with Wikidata:")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Country: Mexico (wd:Q96)")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("States: Morelos, San Luis Potosí, Tamaulipas")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Cities: Cuernavaca, San Luis Potosí, Jiutepec, Victoria")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Cuisines: Mexican, Italian, Japanese, Chinese, etc. (35 links)")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Restaurant chains: McDonald's, KFC, Sanborns, etc.")
            ]}),
            
            // Section 9: SPARQL Validation
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("9. SPARQL Query Validation")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("All competency questions were validated through SPARQL queries. Queries were executed both via GraphDB and programmatically using Python/RDFLib.")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("9.1 Sample Query Results")
            ]}),
            new Paragraph({ spacing: { after: 100 }, children: [
                new TextRun({ text: "CQ1: Top Rated Restaurants", bold: true })
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Results: emilianos (2.0), Restaurant Las Mananitas (2.0), Michiko Restaurant Japones (2.0)")
            ]}),
            new Paragraph({ spacing: { after: 100 }, children: [
                new TextRun({ text: "CQ4: VISA + Parking", bold: true })
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Results: 37 restaurants found that accept VISA and have parking options")
            ]}),
            
            // Section 10: Reasoning
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("10. Reasoning Scenarios")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("The ontology supports OWL reasoning through defined classes:")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("10.1 ConvenientRestaurant (Intersection)")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Definition: RestaurantPlace ⊓ (acceptsPayment some VISA) ⊓ (hasParking some ParkingOption)")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("When the HermiT reasoner runs, restaurants that accept VISA and have parking are automatically classified as ConvenientRestaurant.")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("10.2 NoParkingRestaurant (Complement)")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Definition: RestaurantPlace ⊓ ¬(hasParking some ParkingOption)")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Restaurants without any parking options are inferred to be NoParkingRestaurant instances.")
            ]}),
            
            // Section 11: Application
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("11. End-User Application (Bonus)")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("A Streamlit web application was developed as the user-facing interface for the knowledge graph. Features include:")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Dashboard", bold: true }),
                new TextRun(": Statistics and visualizations of the knowledge graph")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Restaurant Search", bold: true }),
                new TextRun(": Filter by name, city, and other attributes")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Browse by Cuisine", bold: true }),
                new TextRun(": Explore restaurants by cuisine type with ratings")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Top Rated", bold: true }),
                new TextRun(": View highest-rated restaurants with customizable filters")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Analytics", bold: true }),
                new TextRun(": Interactive charts for cuisine distribution and price analysis")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "SPARQL Interface", bold: true }),
                new TextRun(": Direct query execution for advanced users")
            ]}),
            
            // Section 12: Reflection
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("12. Reflection and Learning Outcomes")
            ]}),
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("12.1 Added Value of Linked Data")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("Converting CSV data to RDF/OWL provided significant advantages:")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Semantic Querying", bold: true }),
                new TextRun(": SPARQL enables complex queries that would require multiple SQL joins")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Automatic Classification", bold: true }),
                new TextRun(": OWL reasoning automatically categorizes restaurants based on defined rules")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Data Integration", bold: true }),
                new TextRun(": owl:sameAs links enable enrichment from Wikidata without data duplication")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun({ text: "Interoperability", bold: true }),
                new TextRun(": Standard vocabularies ensure the data can be combined with other datasets")
            ]}),
            
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("12.2 Limitations")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Dataset is from 2012; restaurants may have closed or changed")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Geographic data limited to three Mexican cities")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Manual Wikidata linking required due to name variations")
            ]}),
            
            new Paragraph({ heading: HeadingLevel.HEADING_2, children: [
                new TextRun("12.3 Future Work")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Implement SHACL validation for data quality constraints")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Add SWRL rules for more sophisticated recommendation logic")
            ]}),
            new Paragraph({ numbering: { reference: "bullet-list", level: 0 }, children: [
                new TextRun("Deploy to a public SPARQL endpoint for wider access")
            ]}),
            
            // Conclusion
            new Paragraph({ heading: HeadingLevel.HEADING_1, children: [
                new TextRun("13. Conclusion")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("This project successfully demonstrated the conversion of a relational restaurant dataset into a semantic knowledge graph. The resulting system supports sophisticated querying through SPARQL, automatic classification through OWL reasoning, and integration with the global Linked Data cloud through Wikidata. The Streamlit application provides an accessible interface for end-users to explore and benefit from the knowledge graph.")
            ]}),
            new Paragraph({ spacing: { after: 200 }, children: [
                new TextRun("All project requirements have been met, including 32 classes, defined classes using all required OWL constructs (enumeration, union, intersection, complement, cardinality), 26 object properties, 20 datatype properties, 52 external links, and comprehensive SPARQL query validation.")
            ]}),
        ]
    }]
});

// Save the document
Packer.toBuffer(doc).then(buffer => {
    fs.writeFileSync("/home/claude/KRR_Project/report/KRR_Project_Report.docx", buffer);
    console.log("Report created successfully!");
});
