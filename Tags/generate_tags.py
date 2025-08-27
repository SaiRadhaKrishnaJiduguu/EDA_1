import pandas as pd
import re
from collections import Counter

def analyze_repair_text(file_path):
    try:
        # Read the data
        df = pd.read_excel(file_path)

        # Define categories for tagging
        categories = {
            'Components': {
                'STEERING_WHEEL': ['wheel', 'steering'],
                'HEATING_SYSTEM': ['heated', 'heat', 'warm'],
                'CONTROLS': ['button', 'switch', 'control'],
                'AIRBAG': ['air bag', 'airbag'],
                'TRIM': ['trim', 'cover', 'leather']
            },

            'Issues': {
                'FUNCTIONALITY': ['not working', 'doesnt work', 'malfunction'],
                'PHYSICAL_DAMAGE': ['coming apart', 'loose', 'broken', 'damaged'],
                'COSMETIC': ['peeling', 'bubbling', 'stitching', 'fraying'],
                'ELECTRICAL': ['circuit', 'power', 'electrical', 'module'],
                'HEATING_ISSUE': ['not heating', 'wont heat', 'cold']
            },

            'Conditions': {
                'COMPLETE_FAILURE': ['completely', 'totally', 'not working at all'],
                'INTERMITTENT': ['sometimes', 'intermittent', 'occasionally'],
                'PROGRESSIVE': ['getting worse', 'started', 'beginning to'],
                'IMMEDIATE': ['suddenly', 'abruptly', 'stopped working']
            }
        }

        # Initialize counters
        results = {
            'Components': Counter(),
            'Issues': Counter(),
            'Conditions': Counter()
        }

        # Analyze both verbatim fields
        for index, row in df.iterrows():
            customer_text = str(row['CUSTOMER_VERBATIM']).lower()
            correction_text = str(row['CORRECTION_VERBATIM']).lower()
            combined_text = f"{customer_text} {correction_text}"

            # Count occurrences of each category
            for category, subcategories in categories.items():
                for tag, keywords in subcategories.items():
                    if any(keyword in combined_text for keyword in keywords):
                        results[category][tag] += 1

        return results
    except Exception as e:
        print(f"Error in analysis: {str(e)}")




def create_summary_txt(results):
    """Create a business-focused summary"""
    try:
        with open('generated_tags_summary.txt', 'w') as f:
            f.write("Tags are extracted from the free text fields (CUSTOMER_VERBATIM and CORRECTION_VERBATIM).\n")
            f.write("=" * 50 + "\n\n")
            f.write("STEERING WHEEL REPAIRS - ANALYSIS SUMMARY\n")
            f.write("=" * 50 + "\n\n")

            # 1. Overall Statistics
            f.write("1. OVERALL STATISTICS\n")
            f.write("-" * 20 + "\n")
            total_repairs = sum(results['Components'].values())
            f.write(f"Total Repairs Analyzed: {total_repairs}\n\n")

            # 2. Key Component Analysis
            f.write("2. COMPONENT BREAKDOWN\n")
            f.write("-" * 20 + "\n")
            f.write("Primary Issues by Component:\n")
            for component, count in results['Components'].most_common():
                percentage = (count / total_repairs) * 100
                f.write(f"* {component}: {count} cases ({percentage:.1f}%)\n")
            f.write("\n")

            # 3. Issue Pattern Analysis
            f.write("3. ISSUE PATTERNS\n")
            f.write("-" * 20 + "\n")
            f.write("Major Types of Problems:\n")
            for issue, count in results['Issues'].most_common():
                percentage = (count / total_repairs) * 100
                f.write(f"* {issue}: {count} cases ({percentage:.1f}%)\n")
            f.write("\n")

            # 4. Failure Conditions
            f.write("4. FAILURE CONDITIONS\n")
            f.write("-" * 20 + "\n")
            f.write("How Issues Manifest:\n")
            for condition, count in results['Conditions'].most_common():
                percentage = (count / total_repairs) * 100
                f.write(f"* {condition}: {count} cases ({percentage:.1f}%)\n")
            f.write("\n")

            # 5. Key Findings
            f.write("5. KEY FINDINGS\n")
            f.write("-" * 20 + "\n")
            # Most problematic component
            top_component = results['Components'].most_common(1)[0]
            f.write(f"* Primary Component Issue: {top_component[0]} ({top_component[1]} cases)\n")
            # Most common issue
            top_issue = results['Issues'].most_common(1)[0]
            f.write(f"* Most Common Problem Type: {top_issue[0]} ({top_issue[1]} cases)\n")
            f.write("\n")

            # 6. Recommendations
            f.write("6. RECOMMENDATIONS\n")
            f.write("-" * 20 + "\n")
            f.write("Based on the analysis:\n")
            # Component-based recommendation
            f.write(f"* Focus on {top_component[0].lower()} quality and durability\n")
            # Issue-based recommendation
            f.write(f"* Address {top_issue[0].lower()} issues as priority\n")
            # General recommendation
            f.write("* Implement enhanced quality control measures\n")
            f.write("* Review material specifications and assembly procedures\n")

        print(f"Summary has been generated: generated_tags_summary.txt")
    except Exception as e:
        print(f"Error in analysis: {str(e)}")


def main():
    try:
        results = analyze_repair_text('Cleaned_data.xlsx')
        create_summary_txt(results)
    except Exception as e:
        print(f"Error during analysis: {str(e)}")


if __name__ == "__main__":
    main()