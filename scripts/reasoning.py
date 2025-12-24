#!/usr/bin/env python3
"""
Restaurant Knowledge Graph - Reasoning Script
Uses OWLReady2 for OWL reasoning

This script demonstrates:
1. Loading the ontology
2. Running the reasoner (if Java available)
3. Querying inferred facts
4. Consistency checking

Author: KRR Project Team - GIKI

NOTE: HermiT reasoner requires Java. Install Java from:
      https://www.oracle.com/java/technologies/downloads/
      Or use: winget install Oracle.JDK.17
"""

import os
import sys
import subprocess

try:
    from owlready2 import *
except ImportError:
    print("Installing owlready2...")
    os.system("pip install owlready2")
    from owlready2 import *


def check_java():
    """Check if Java is installed"""
    try:
        result = subprocess.run(['java', '-version'], 
                              capture_output=True, 
                              text=True,
                              shell=True)
        return result.returncode == 0
    except:
        return False


def load_ontology(ontology_path):
    """Load the ontology file"""
    print(f"Loading ontology from: {ontology_path}")
    onto = get_ontology(f"file://{os.path.abspath(ontology_path)}").load()
    print(f"  Ontology IRI: {onto.base_iri}")
    return onto


def run_reasoner(onto):
    """Run HermiT reasoner and check consistency"""
    print("\n" + "="*60)
    print("RUNNING HERMIT REASONER")
    print("="*60)
    
    if not check_java():
        print("\n⚠️  WARNING: Java is NOT installed!")
        print("   HermiT reasoner requires Java to run.")
        print("\n   To install Java:")
        print("   - Windows: winget install Oracle.JDK.17")
        print("   - Or download from: https://www.oracle.com/java/technologies/downloads/")
        print("\n   After installing Java, restart your terminal and run this script again.")
        print("\n   Skipping reasoner execution...")
        return None
    
    try:
        with onto:
            sync_reasoner_hermit(infer_property_values=True)
        print("✓ Reasoning completed successfully")
        print("✓ Ontology is CONSISTENT")
        return True
    except OwlReadyInconsistentOntologyError:
        print("✗ Ontology is INCONSISTENT!")
        return False
    except Exception as e:
        print(f"⚠️  Reasoner error: {e}")
        print("   Make sure Java is properly installed and in PATH")
        return None


def list_classes(onto):
    """List all classes in the ontology"""
    print("\n" + "="*60)
    print("CLASSES IN ONTOLOGY")
    print("="*60)
    
    classes = list(onto.classes())
    print(f"Total classes: {len(classes)}")
    print("\nClass list:")
    for i, cls in enumerate(classes, 1):
        print(f"  {i}. {cls.name}")
    return classes


def list_properties(onto):
    """List all properties in the ontology"""
    print("\n" + "="*60)
    print("PROPERTIES IN ONTOLOGY")
    print("="*60)
    
    obj_props = list(onto.object_properties())
    data_props = list(onto.data_properties())
    
    print(f"\nObject Properties ({len(obj_props)}):")
    for prop in obj_props:
        domain = [d.name for d in prop.domain] if prop.domain else ["Any"]
        range_ = [r.name for r in prop.range] if prop.range else ["Any"]
        print(f"  - {prop.name}: {domain} → {range_}")
    
    print(f"\nDatatype Properties ({len(data_props)}):")
    for prop in data_props:
        print(f"  - {prop.name}")
    
    return obj_props, data_props


def query_individuals(onto, class_name):
    """Query individuals of a specific class"""
    print(f"\n" + "="*60)
    print(f"INDIVIDUALS OF CLASS: {class_name}")
    print("="*60)
    
    cls = onto.search_one(iri=f"*{class_name}")
    if cls is None:
        print(f"Class '{class_name}' not found")
        return []
    
    individuals = list(cls.instances())
    print(f"Found {len(individuals)} individuals")
    
    for i, ind in enumerate(individuals[:10], 1):
        print(f"  {i}. {ind.name}")
    
    if len(individuals) > 10:
        print(f"  ... and {len(individuals) - 10} more")
    
    return individuals


def demonstrate_defined_classes(onto):
    """Demonstrate defined classes (works without reasoner too)"""
    print("\n" + "="*60)
    print("DEFINED CLASSES IN ONTOLOGY")
    print("="*60)
    
    defined_classes = [
        ("ConvenientRestaurant", "Intersection: RestaurantPlace ⊓ acceptsVISA ⊓ hasParking"),
        ("ContactableRestaurant", "Union: HasWebsite ⊔ HasOtherServices"),
        ("NoParkingRestaurant", "Complement: RestaurantPlace ⊓ ¬hasParking"),
        ("HighRatedRestaurant", "Has rating >= 2"),
        ("FamilyFriendlyRestaurant", "Family ambience, no alcohol"),
        ("LateNightRestaurant", "Closes after 22:00"),
    ]
    
    for cls_name, definition in defined_classes:
        cls = onto.search_one(iri=f"*{cls_name}")
        if cls:
            instances = list(cls.instances())
            print(f"\n{cls_name}:")
            print(f"  Definition: {definition}")
            print(f"  Direct instances: {len(instances)}")
            if instances:
                for inst in instances[:3]:
                    print(f"    - {inst.name}")


def analyze_class_restrictions(onto):
    """Analyze class restrictions and axioms"""
    print("\n" + "="*60)
    print("CLASS RESTRICTIONS ANALYSIS")
    print("="*60)
    
    for cls in onto.classes():
        # Check for equivalent classes (defined classes)
        if cls.equivalent_to:
            print(f"\n{cls.name} (Defined Class):")
            for eq in cls.equivalent_to:
                print(f"  ≡ {eq}")
        
        # Check for subclass restrictions
        restrictions = [sc for sc in cls.is_a if not isinstance(sc, ThingClass)]
        if restrictions:
            if not cls.equivalent_to:
                print(f"\n{cls.name} (Restrictions):")
            for r in restrictions:
                print(f"  ⊑ {r}")


def check_enumeration_class(onto):
    """Check enumeration classes"""
    print("\n" + "="*60)
    print("ENUMERATION CLASSES")
    print("="*60)
    
    payment = onto.search_one(iri="*PaymentMethod")
    if payment:
        print(f"\nPaymentMethod enumeration:")
        instances = list(payment.instances())
        print(f"  Values ({len(instances)}):")
        for inst in instances:
            print(f"    - {inst.name}")


def generate_statistics(onto):
    """Generate ontology statistics"""
    print("\n" + "="*60)
    print("ONTOLOGY STATISTICS")
    print("="*60)
    
    stats = {
        "Classes": len(list(onto.classes())),
        "Object Properties": len(list(onto.object_properties())),
        "Datatype Properties": len(list(onto.data_properties())),
        "Individuals": len(list(onto.individuals())),
        "Annotation Properties": len(list(onto.annotation_properties())),
    }
    
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    return stats


def main():
    """Main function"""
    print("="*60)
    print("RESTAURANT KNOWLEDGE GRAPH - REASONING SCRIPT")
    print("="*60)
    
    # Determine ontology path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_path = os.path.join(script_dir, "..", "ontology", "tbox.owl")
    
    if len(sys.argv) > 1:
        ontology_path = sys.argv[1]
    else:
        ontology_path = default_path
    
    # Normalize path for Windows
    ontology_path = os.path.normpath(ontology_path)
    
    if not os.path.exists(ontology_path):
        print(f"Error: Ontology file not found: {ontology_path}")
        print("Usage: python reasoning.py [path_to_ontology.owl]")
        sys.exit(1)
    
    # Load ontology
    onto = load_ontology(ontology_path)
    
    # Generate statistics
    stats = generate_statistics(onto)
    
    # List classes and properties
    classes = list_classes(onto)
    obj_props, data_props = list_properties(onto)
    
    # Check Java and run reasoner
    print("\n" + "="*60)
    print("JAVA CHECK")
    print("="*60)
    java_available = check_java()
    print(f"  Java installed: {'Yes ✓' if java_available else 'No ✗'}")
    
    # Run reasoner if Java available
    is_consistent = run_reasoner(onto)
    
    # These work without reasoner
    check_enumeration_class(onto)
    demonstrate_defined_classes(onto)
    
    # Query some individuals
    query_individuals(onto, "RestaurantPlace")
    query_individuals(onto, "PaymentMethod")
    
    print("\n" + "="*60)
    print("SCRIPT COMPLETE")
    print("="*60)
    
    if not java_available:
        print("\n📝 NOTE: To enable full reasoning capabilities:")
        print("   1. Install Java JDK 11 or higher")
        print("   2. Add Java to your PATH")
        print("   3. Run this script again")
        print("\n   Alternatively, use Protégé for reasoning:")
        print("   1. Open ontology/tbox.owl in Protégé")
        print("   2. Reasoner → HermiT → Start Reasoner")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
